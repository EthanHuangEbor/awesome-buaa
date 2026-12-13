"""Load the hand-reviewed maintenance board, independently of the Star order."""
import csv
import re
from datetime import date
from urllib.parse import quote

from catalog import ROOT

GITHUB = 'https://github.com/'
HOME = GITHUB + 'EthanHuangEbor/awesome-buaa'
PAGES = 'https://ethanhuangebor.github.io/awesome-buaa/'
FORM = HOME + '/issues/new?template=recruitment.yml'
TRACKS = {'update': '持续更新', 'archive': '持续归档'}
STATUS = {'招募': '原项目招募', '贡献': '欢迎贡献', '建议': '本站建议', '历史': '历史招募，待确认'}
FIELDS = ['repo', 'track', 'status', 'title', 'period', 'task', 'reviewed', 'source']
PIN = re.compile(r'[0-9a-f]{40}/[\w.-]+\.md\?plain=1#L([1-9]\d*)-L([1-9]\d*)')


def load_board(repos, path=ROOT / 'data/recruitment.tsv'):
    seen, items = set(), []
    with path.open(encoding='utf-8', newline='') as stream:
        rows = csv.reader(stream, delimiter='\t', quoting=csv.QUOTE_NONE)
        if next(rows, None) != FIELDS:
            raise ValueError('招募清单表头有误')
        for line, row in enumerate(rows, 2):
            repo, track, status, title, period, task, reviewed, source = row
            if repo not in repos or repo in seen:
                raise ValueError(f'招募项目未收录或重复出现 {repo}')
            seen.add(repo)
            pin = PIN.fullmatch(source)
            if (track not in TRACKS or status not in STATUS
                    or any(not s.strip() or re.search(r'[|<>\[\]]', s) for s in (title, period, task))
                    or date.fromisoformat(reviewed).isoformat() != reviewed
                    or not pin or int(pin[1]) > int(pin[2])):
                raise ValueError(f'招募清单第 {line} 行无效')
            metadata = repos[repo]
            if metadata.get('unavailable') or metadata['archived']:
                continue
            name = metadata['name']
            join = (FORM + '&title=' + quote('[参与] ' + name, safe='')
                    + '&repository=' + quote(GITHUB + name, safe=''))
            items.append(dict(name=name, track=TRACKS[track], status=STATUS[status],
                              title=title, period=period, task=task, reviewed=reviewed,
                              source=GITHUB + name + '/blob/' + quote(source, safe='/?=#-'),
                              join=join, pushed=metadata['pushed']))
    # Keep the editor's order within each group. Historical calls go last.
    return sorted(items, key=lambda item: list(STATUS.values()).index(item['status']))


def board_summary(items):
    return '、'.join(f'{sum(i["track"] == track for i in items)} 个{track}项目'
                    for track in TRACKS.values())


def board_lines(items):
    lines = [
        '<!-- 由 scripts/build.py 生成。请编辑 data/recruitment.tsv。 -->',
        '# 维护招募栏', '',
        f'[在线筛选]({PAGES}#recruit) · [发起、更正或撤下招募]({FORM}) · [返回首页](README.md)', '',
        '想先做一件小事？可以去[赛博纪念馆](COMMUNITY.md#museum)补故事，'
        '去[修复接力](COMMUNITY.md#repair)复查旧问题，或参加[分类校对](COMMUNITY.md#classify)。', '',
        board_summary(items) + '。持续更新侧重核对现状，持续归档侧重按学期、年份或版本保留资料。', '',
        '- **原项目招募** 的说明中有招募或加入方式。**欢迎贡献** 的项目接受投稿、纠错或代码贡献。',
        '- **本站建议** 来自编辑整理，原作者未在所引原文中招募。**历史招募** 请先确认是否仍有效。',
        '- 周期和第一步由本站建议。核对日期指人工阅读原文的时间。请在参与前确认原项目的最新要求。',
        '- 可按原项目说明直接贡献，或点「我想参与」在 Awesome BUAA 公开留言找同伴。加入项目需由原作者确认。请只分享有权公开的材料，勿提交个人信息。', '',
    ]
    for track in TRACKS.values():
        group = [i for i in items if i['track'] == track]
        lines.extend([f'## {track} · {len(group)}', '',
                      '| 项目 | 来源与核对日期 | 建议周期 | 可以先做什么 | 参与 |',
                      '| --- | --- | --- | --- | --- |'])
        for i in group:
            lines.append(f'| [{i["title"]}]({GITHUB}{i["name"]})<br>{i["name"]} | '
                         f'[{i["status"]}]({i["source"]})<br>{i["reviewed"]} | '
                         f'{i["period"]} | {i["task"]} | [我想参与]({i["join"]}) |')
        lines.append('')
    lines.append('[招募栏维护说明](CONTRIBUTING.md) · [编辑清单](data/recruitment.tsv)')
    return lines
