"""Curated stories, repair leads, classification tasks and cross-category tags."""
import csv
import re
from datetime import date
from urllib.parse import quote

from catalog import CATEGORIES, ROOT
from recruitment import GITHUB, HOME, PAGES

FACETS = {'campus': '校区', 'platform': '平台', 'audience': '人群', 'topic': '主题'}
SECTIONS = {
    'museum': {
        'label': '赛博纪念馆', 'action': '补充故事',
        'intro': '记录一代代北航人做过的小工具。年份取自最近一次推送，不代表上线或停服时间。',
        'prompt': '它解决了什么问题？欢迎补充公开资料、使用经历和后继项目，注明时间与出处。',
    },
    'repair': {
        'label': '修复接力', 'action': '提交复现或修补方案',
        'intro': '从一个旧问题或适配缺口开始。先验证今天的表现，未复现也值得记录。',
        'prompt': '请附版本、最小步骤和预期与实际结果。只用测试数据，先查原项目许可再分享补丁。',
    },
    'classify': {
        'label': '分类校对', 'action': '建议修改标签',
        'intro': '每个仓库保留一个主分类，还可以按校区、平台、人群和主题交叉查找。',
        'prompt': '挑一个你熟悉的项目，说明现有描述、建议改法和依据。未标注的范围还有待确认。',
    },
}
STATES = {
    'museum': {'征集回忆', '已核对'},
    'repair': {'待复现', '待适配', '已复现', '未复现', '已有方案', '已修复'},
    'classify': {'待校对', '已校对'},
}
FORM = HOME + '/issues/new?template=community.yml'
QUEUE = HOME + '/issues?q=' + quote('is:issue is:open in:title 共建')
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
    title = '[共建] ' + SECTIONS[section]['label']
    if name:
        title += ' · ' + name
    return FORM + '&title=' + quote(title, safe='') + (
        '&repository=' + quote(GITHUB + name, safe='') if name else '')


def load_community(projects, repos, tags, path=ROOT / 'data/community.tsv'):
    seen, items = set(), []
    for repo, section, status, title, note, task, source, checked in read_table(path, FIELDS):
        if (repo not in projects or (repo, section) in seen
                or status not in STATES.get(section, set())
                or any(not s.strip() or re.search(r'[|<>\[\]]', s) for s in (title, note, task))
                or date.fromisoformat(checked).isoformat() != checked):
            raise ValueError(f'共建条目无效或重复 {repo} {section}')
        seen.add((repo, section))
        metadata = repos[repo]
        name = metadata.get('name', repo)
        url = evidence(name, source)
        if metadata.get('unavailable'):
            continue
        items.append(dict(name=name, section=section, status=status, title=title, note=note,
                          task=task, source=url, checked=checked, pushed=metadata['pushed'],
                          archived=metadata['archived'], category=CATEGORIES[projects[repo][0]],
                          tags=tags.get(repo, {}), submit=proposal(section, name)))
    # A dated story can coexist with an invitation to adapt the same repository.
    items.sort(key=lambda i: (list(SECTIONS).index(i['section']),
                              (i['pushed'] or '9999') if i['section'] == 'museum' else ''))
    return {'sections': {key: dict(section, submit=proposal(key)) for key, section in SECTIONS.items()},
            'queue': QUEUE, 'items': items}


def community_lines(community):
    lines = [
        '<!-- 由 scripts/build.py 生成。请编辑 data/community.tsv 或 data/tags.tsv。 -->',
        '# 一起共建 Awesome BUAA', '',
        f'[返回首页](README.md) · [查看待核对的提议]({QUEUE}) · [贡献与审核流程](CONTRIBUTING.md) · [长期维护招募](RECRUIT.md)', '',
        '这里收集本站的共建任务。你可以记录一件往事、复查一个问题，或只改一条标签。建议会先在本仓库公开讨论，维护者核对后再合入。', '',
        '任务来自公开资料，原项目未必仍在维护。请勿上传账号、私人对话、真实成绩或未经授权的文件。', '',
    ]
    for key, section in community['sections'].items():
        group = [i for i in community['items'] if i['section'] == key]
        lines.extend([f'<a id="{key}"></a>', '', f'## {section["label"]} · {len(group)}', '',
                      section['intro'] + section['prompt'], '',
                      f'[在线浏览]({PAGES}#{key}) · [推荐其他项目]({section["submit"]})', ''])
        if key == 'classify':
            lines.extend([f'[在全部仓库中按标签筛选和校对]({PAGES}#filters)', ''])
        for i in group:
            tags = ' · '.join('、'.join(values) for values in i['tags'].values())
            archived = ' · GitHub 已归档' if i['archived'] else ''
            lines.extend([f'### [{i["title"]}]({GITHUB}{i["name"]})', '',
                          f'{i["name"]} · {i["status"]}{archived} · 最近推送 {i["pushed"] or "未知"}', '',
                          i['note'], ''])
            if key == 'classify':
                lines.extend([f'当前分类　{i["category"]} · {tags or "待补标签"}', ''])
            lines.extend(['**可以先做**　' + i['task'], '',
                          f'[查看原文]({i["source"]})（{i["checked"]} 核对） · '
                          f'[{section["action"]}]({i["submit"]})', ''])
    return lines
