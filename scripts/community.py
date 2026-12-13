"""Curated stories, repair leads, classification tasks and cross-category tags."""
import csv
import re
from datetime import date
from urllib.parse import quote

from catalog import CATEGORIES, REPO, ROOT
from recruitment import GITHUB, HOME, PAGES

FACETS = {'campus': '校区', 'platform': '平台', 'audience': '人群', 'topic': '主题'}
SECTIONS = {
    'classify': {
        'label': '分类校对', 'action': '建议修改分类',
        'intro': '维护 Awesome BUAA 的主分类和标签，核对每个项目的实际用途和适用范围。',
        'prompt': '对照原文，指出需要改动的分类、标签或简介，并给出依据。',
    },
    'repair': {
        'label': '兄弟救一下', 'action': '提交迁移方案',
        'intro': '这些老项目解决的问题今天仍有人遇到。换数据、移植功能，或修好一处旧依赖，就有机会让它们重新派上用场。',
        'prompt': '说明还值得保留什么、准备怎么改，以及怎样验证复活成功。',
    },
    'museum': {
        'label': '兄弟走好', 'action': '补充史料或纠正判断',
        'intro': '原服务关闭、系统换代，或旧工具已经并入后继项目。这里按退场原因回顾它们当年解决的问题，向作者和贡献者致谢。',
        'prompt': '收录原用途已经结束、仅作纪念的旧项目。欢迎补充当年的故事和后继项目。',
    },
}
HALL = {'服务关闭': '停服的校园服务', '系统换代': '换代前的校内系统', '已有后继': '并入新项目的独立工具'}
STATES = {
    'museum': set(HALL),
    'repair': {'待复现', '待适配', '已复现', '待迁移', '已有方案'},
    'classify': {'待校对', '已校对'},
}
PROJECT_FORM = HOME + '/issues/new?template=project.yml'
DISCOVERY = HOME + '/actions/workflows/discover.yml'
FORM = HOME + '/issues/new?template=community.yml'
QUEUE = HOME + '/issues?q=' + quote('is:issue is:open')
FIELDS = ['repo', 'section', 'status', 'title', 'note', 'task', 'source', 'checked']
# Evidence is always a public issue/PR or a specific revision in the cited repository.
PIN = re.compile(r'[0-9a-f]{40}/(?:[\w.-]+/)*[\w.-]+\.(?:md|rst|txt|py|js|html|json|tex|ts|yml)'
                 r'\?plain=1#L([1-9]\d*)-L([1-9]\d*)')


def read_table(path, fields):
    with path.open(encoding='utf-8', newline='') as stream:
        rows = csv.reader(stream, delimiter='\t', quoting=csv.QUOTE_NONE)
        if next(rows, None) != fields:
            raise ValueError(f'{path.name} 表头有误')
        for line, row in enumerate(rows, 2):
            if len(row) != len(fields):
                raise ValueError(f'{path.name} 第 {line} 行列数有误')
            yield row


def load_tags(repos, path=ROOT / 'data/tags.tsv'):
    tags = {}
    for repo, *values in read_table(path, ['repo', *FACETS]):
        if repo not in repos or repo in tags or not any(values):
            raise ValueError(f'未收录、重复或空标签行 {repo}')
        record = {}
        for facet, value in zip(FACETS, values):
            if not value:
                continue
            labels = value.split('、')
            if (len(set(labels)) != len(labels)
                    or any(not re.fullmatch(r'[\w.+#-]{1,18}', label) for label in labels)):
                raise ValueError(f'{repo} 的{FACETS[facet]}标签无效')
            record[facet] = labels
        tags[repo] = record
    return tags


def apply_tags(rows, repos, tags):
    current = {repos[key]['name']: values for key, values in tags.items()
               if not repos[key].get('unavailable')}
    for row in rows:
        row['tags'] = current.get(row['name'], {})


def evidence(name, source):
    if re.fullmatch(r'(issues|pull)/[1-9]\d*(?:#issuecomment-\d+)?', source):
        return GITHUB + name + '/' + source
    pin = PIN.fullmatch(source)
    if not pin or int(pin[1]) > int(pin[2]) or set(source.split('/')) & {'.', '..'}:
        raise ValueError(f'{name} 的来源需固定到具体版本或问题')
    return GITHUB + name + '/blob/' + quote(source, safe='/?=#-')


def proposal(section, name=''):
    title = '[项目维护] ' + SECTIONS[section]['label']
    if name:
        title += ' · ' + name
    return FORM + '&title=' + quote(title, safe='') + (
        '&repository=' + quote(GITHUB + name, safe='') if name else '')


def load_community(projects, repos, tags, path=ROOT / 'data/community.tsv'):
    seen, items, destinations = set(), [], set()
    for repo, section, status, title, note, task, source, checked in read_table(path, FIELDS):
        if (repo not in projects or (repo, section) in seen
                or status not in STATES.get(section, set())
                or any(not s.strip() or re.search(r'[|<>\[\]]', s) for s in (title, note, task))
                or date.fromisoformat(checked).isoformat() != checked):
            raise ValueError(f'共建条目无效或重复 {repo} {section}')
        seen.add((repo, section))
        if section in ('repair', 'museum'):
            if repo in destinations:
                raise ValueError(f'老项目去向冲突 {repo}')
            destinations.add(repo)
        metadata = repos[repo]
        name = metadata.get('name', repo)
        url = evidence(name, source)
        if metadata.get('unavailable'):
            continue
        items.append(dict(name=name, section=section, status=status, title=title, note=note,
                          task=task, source=url, checked=checked, pushed=metadata['pushed'],
                          archived=metadata['archived'], category=CATEGORIES[projects[repo][0]],
                          tags=tags.get(repo, {}), submit=proposal(section, name)))
    # Keep each retirement reason together in the memorial hall.
    items.sort(key=lambda i: (list(SECTIONS).index(i['section']),
                              list(HALL).index(i['status']) if i['section'] == 'museum' else 0,
                              (i['pushed'] or '9999') if i['section'] == 'museum' else ''))
    return {'sections': {key: dict(section, submit=proposal(key)) for key, section in SECTIONS.items()},
            'queue': QUEUE, 'items': items, 'hall': HALL, 'recommend': PROJECT_FORM,
            'reports': DISCOVERY, 'assess': FORM}


def load_candidates(repos, path=ROOT / 'data/candidates.tsv'):
    known = {k.lower() for k in repos} | {r['name'].lower() for r in repos.values() if r.get('name')}
    known.add(HOME.removeprefix(GITHUB).lower())
    fields = ['repo', 'category', 'description', 'check', 'source', 'checked']
    candidates = []
    for name, key, description, check, source, checked in read_table(path, fields):
        if (not REPO.fullmatch(name) or name.split('/')[1] in ('.', '..') or name.lower() in known
                or key not in CATEGORIES or date.fromisoformat(checked).isoformat() != checked
                or any(not x.strip() or re.search(r'[|<>\[\]]', x) for x in (description, check))):
            raise ValueError(f'无效、重复或已在榜的候选仓库 {name}')
        known.add(name.lower())
        form = (PROJECT_FORM + '&title=' + quote('[项目维护] 收录评审 · ' + name, safe='')
                + '&repository=' + quote(GITHUB + name, safe=''))
        candidates.append(dict(name=name, category=CATEGORIES[key], description=description,
                               check=check, source=evidence(name, source), checked=checked, submit=form))
    return candidates


def apply_lanes(rows, community, board):
    decisions = {i['name']: i['section'] for i in community['items']
                 if i['section'] in ('repair', 'museum')}
    for row in rows:
        if row['name'] in decisions:
            row['lane'] = decisions[row['name']]
    if any(decisions.get(b['name']) == 'museum' for b in board):
        raise ValueError('仅作纪念的项目不能同时招募日常维护者')


def community_lines(community):
    lines = [
        '<!-- 由 scripts/build.py 生成。请编辑 data/ 下的 TSV 清单。 -->',
        '# 项目维护 · Awesome BUAA', '',
        f'[仓库榜单](RANKING.md) · [子项目维护](RECRUIT.md) · [在线项目维护]({PAGES}#maintain)', '',
        '这里维护 Awesome BUAA 目录本身。收录新项目、改分类、判断老项目去向，都需要回看原始资料。'
        '维护者核对后再合入，提交线索不会自动改变榜单。', '',
        f'[提交新项目]({PROJECT_FORM}) · [待审核的提议]({QUEUE}) · [审核流程](CONTRIBUTING.md)', '',
        '## 持续收录新仓库', '',
        f'每周一北京时间 07:47 [检索公开仓库]({DISCOVERY})，在 Actions 运行摘要中生成查重后的线索。'
        '下面是从公开资料初筛出的候选，暂不参与 Star 排名。', '',
        '| 候选仓库 | 建议主分类 | 简介与待核事项 | 依据 |', '| --- | --- | --- | --- |',
    ]
    for i in community['candidates']:
        lines.append(f'| [{i["name"]}]({GITHUB}{i["name"]}) | {i["category"]} | '
                     f'{i["description"]}<br>{i["check"]} | [原文]({i["source"]}) · '
                     f'[提交意见]({i["submit"]}) |')
    lines.extend(['', '## 维护榜单分类', '',
                  f'[校对全部仓库]({PAGES}#filters) · [提交老项目的分流建议]({FORM})', '',
                  '保留原始 Star 名次，另行标注老项目去向。仍能通过迁移恢复用途的进入[兄弟救一下](#repair)。'
                  '原用途结束且值得留存的归入[兄弟走好 · 赛博纪念堂](#museum)。'
                  '证据不足时保留原分类。仅凭年限、低 Star 或 GitHub 归档状态无法判定去向。', ''])
    for key, section in community['sections'].items():
        group = [i for i in community['items'] if i['section'] == key]
        label = section['label'] + (' · 赛博纪念堂' if key == 'museum' else '')
        lines.extend([f'<a id="{key}"></a>', '', f'## {label} · {len(group)}', '',
                      section['intro'], '',
                      f'[在线浏览]({PAGES}#{key}) · [提交提议]({section["submit"]})', ''])
        previous = None
        for i in group:
            if key == 'museum' and i['status'] != previous:
                previous = i['status']
                lines.extend([f'### {HALL[previous]}', ''])
            tags = ' · '.join('、'.join(values) for values in i['tags'].values())
            archived = ' · GitHub 已归档' if i['archived'] else ''
            heading = '####' if key == 'museum' else '###'
            lines.extend([f'{heading} [{i["title"]}]({GITHUB}{i["name"]})', '',
                          f'{i["name"]} · {i["status"]}{archived} · 最近推送 {i["pushed"] or "未知"}', '',
                          i['note'], ''])
            if key == 'classify':
                lines.extend([f'当前分类　{i["category"]} · {tags or "待补标签"}', ''])
            prompt = '征集史料' if key == 'museum' else '可以先做'
            lines.extend([f'**{prompt}**　' + i['task'], '',
                          f'[查看原文]({i["source"]})（{i["checked"]} 核对） · '
                          f'[{section["action"]}]({i["submit"]})', ''])
    return lines
