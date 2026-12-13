"""Print a read-only shortlist for review. Never change the catalog or open issues."""
import csv
import json
import re
import subprocess
import time
from datetime import datetime, timedelta

from catalog import REPO, ROOT, ZONE, load_projects

SEARCH = """query ($q: String!) {
  search(type: REPOSITORY, query: $q, first: 100) {
    nodes { ... on Repository {
      id nameWithOwner visibility isEmpty isArchived isFork
      createdAt pushedAt description
    } }
  }
}"""
# Only these editorial labels are printed. A repository description is untrusted.
SIGNALS = {
    '校园生活': r'食堂|菜品|选餐|宿舍|寝室|水电费|电费|校园卡|校车|班车|校园地图|导览|跑腿|二手|canteen|dorm|shuttle|campus.?map',
    '校园服务': r'校园网|校园服务|校园助手|智慧北航|北航助手|图书馆|体育馆|场馆|云盘|学生服务|campus|library.?seat|wifi',
    '课表与教务': r'课表|教务|课程表|空教室|自习|培养方案|选课|绩点|学分|课程日历|timetable|schedule|calendar|gpa',
    '新生与社群': r'新生|迎新|入学|生存指南|学生会|社团|校友|树洞|志愿者|冯如杯|freshman|survival.?guide|alumni',
    '学习与发展': r'课程资料|课程笔记|资料库|复习|考研|保研|推免|复试|课程攻略|实验教程|经验分享|course.?sharing|course.?notes',
    '论文与模板': r'论文模板|开题报告|毕业设计|答辩模板|毕设模板|thesis|beamer|typst|latex.?template',
}
SCHOOL = re.compile(r'北航|北京航空航天大学|buaa|beihang', re.I)
EXCLUDE = re.compile(
    r'地推|传单|优惠券|促销|代写|广告投放|论文.{0,50}(?:题录|索引页)|个人论文|'
    r'钓鱼|窃取|撞库|破解|盗号|刷课|抢课|代签|代打卡|伪造|绕过|爆破|挖矿|'
    r'phish|brute.?force|credential|stealer|keylogger|malware|exploit|'
    r'论文复现|预训练|数据集|模型训练|科研主页|arxiv|dataset|benchmark|paper implementation',
    re.I)
LIMIT = 12


def tracked(root=ROOT):
    names = {name.lower() for name in load_projects(root / 'data/projects.tsv')}
    names.add('ethanhuangebor/awesome-buaa')
    repos = json.loads((root / 'data/stars.json').read_text(encoding='utf-8'))['repos']
    # GraphQL id is the global node ID, stable across renames and owner transfers.
    ids = {row['id'] for row in repos.values() if row.get('id')}
    for old, row in repos.items():
        names.update([old.lower(), row.get('name', old).lower()])
    path = root / 'data/candidates.tsv'
    if path.is_file():
        with path.open(encoding='utf-8', newline='') as stream:
            rows = csv.reader(stream, delimiter='\t', quoting=csv.QUOTE_NONE)
            if next(rows, [])[:1] != ['repo']:
                raise ValueError('候选清单第一列必须是 repo')
            names.update(row[0].lower() for row in rows if row)
    return names, ids


def queries(today):
    # Revisit the last week separately so older, frequently updated repos cannot
    # occupy all available slots for the two broadest search terms.
    for field, days, words in [('created', 8, ['BUAA', '北航']),
                               ('pushed', 30, ['BUAA', '北航', 'Beihang', '北京航空航天大学'])]:
        for word in words:
            after = today - timedelta(days=days)
            yield f'{word} in:name,description,topics is:public archived:false fork:false {field}:>={after} sort:updated-desc'


def search(query):
    try:
        result = subprocess.run(['gh', 'api', 'graphql', '-f', 'query=' + SEARCH, '-f', 'q=' + query],
                                check=True, capture_output=True, text=True, timeout=45)
        payload = json.loads(result.stdout)
        rows = payload['data']['search']['nodes']
        if payload.get('errors') or not isinstance(rows, list):
            raise ValueError
        return rows
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError):
        # Never echo raw API output, process stderr, external descriptions or tokens.
        raise RuntimeError('GitHub 候选检索失败，请检查 gh 登录状态、网络和搜索额度。') from None


def local_date(timestamp):
    return datetime.fromisoformat(timestamp.replace('Z', '+00:00')).astimezone(ZONE).date()


def shortlist(rows, known, today):
    names, ids = map(set, known)
    picks = []
    for row in rows:
        if not row or row.get('visibility') != 'PUBLIC' or any(
                row.get(flag) is not False for flag in ('isEmpty', 'isArchived', 'isFork')):
            continue
        name, uid = row.get('nameWithOwner'), row.get('id')
        if (not name or not REPO.fullmatch(name) or name.split('/')[1] in {'.', '..'}
                or name.lower() in names or not uid or uid in ids or not row.get('pushedAt')):
            continue
        text = name.split('/')[1] + ' ' + (row.get('description') or '')
        # Search may match a topic, account, or unrelated words. Require a
        # school reference in the actual name/description as well as a use case.
        if not SCHOOL.search(text) or EXCLUDE.search(text):
            continue
        labels = [label for label, pattern in SIGNALS.items() if re.search(pattern, text, re.I)]
        if not labels:
            continue
        names.add(name.lower())
        ids.add(uid)
        created, pushed = local_date(row['createdAt']), local_date(row['pushedAt'])
        fresh = (today - created).days <= 8
        picks.append((name, created, pushed, labels, fresh))
    picks.sort(key=lambda p: (-p[4], -len(p[3]), -p[2].toordinal(), p[0].lower()))
    return picks[:LIMIT]


def report(picks, today):
    lines = [f'## 新仓库线索 · {today}（北京时间）', '',
             '搜索近 8 天新建及近 30 天有推送的公开仓库。每个查询最多取 100 条，'
             '按新建时间段、命中主题数和最近推送选出最多 12 条。', '',
             '请核实北航关联、实际用途与重复收录情况。以下仅供审核，未加入榜单。', '']
    if not picks:
        return '\n'.join(lines + ['本轮未发现符合筛选条件的新线索。'])
    lines += ['| 候选仓库 | 线索 | 创建日期 | 最近推送 |', '| --- | --- | --- | --- |']
    for name, created, pushed, labels, _ in picks:
        lines.append(f'| [{name}](https://github.com/{name}) | {"、".join(labels)} | {created} | {pushed} |')
    return '\n'.join(lines)


def main():
    today = datetime.now(ZONE).date()
    known = tracked()
    rows = []
    for i, query in enumerate(queries(today)):
        if i:
            time.sleep(2)
        rows.extend(search(query))
    print(report(shortlist(rows, known, today), today))


if __name__ == '__main__':
    main()
