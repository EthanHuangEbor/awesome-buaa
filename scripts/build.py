"""Render the README, rankings and the standalone search page served on GitHub Pages."""
import argparse
import json
from collections import Counter
from pathlib import Path

from catalog import CATEGORIES, ROOT, SNAPSHOT, load_projects, ranked, refresh, serialize
from community import FACETS, QUEUE, SECTIONS, apply_tags, community_lines, load_community, load_tags
from recruitment import FORM, GITHUB, HOME, PAGES, TRACKS, STATUS, board_lines, board_summary, load_board

NOTICE = '<!-- 由 scripts/build.py 生成。请编辑 data/ 下的 TSV 清单。 -->'
SHORTCUTS = [
    ('新生入学', 'BUAA-Wjay/BUAANew'),
    ('三校区地图', 'JiaYang-BUAA/beihang-campus-guide'),
    ('食堂选餐', 'ZhuangHT-1201/buaa-today-food'),
    ('宿舍电量', 'fyzzzz05/buaa-electricity-monitor'),
    ('空教室', 'css770/buaa-study-planner'),
    ('导出课表', 'roife/BUAAIcsGen'),
    ('培养方案', 'awesome-buaa-cs/buaa-curriculum'),
    ('课程资料', 'TheBloodthirster/BUAA_Course_Sharing'),
    ('查校园网流量', 'QZQ666/buaa-traffic-assistant'),
]


def repo_link(row):
    name = row['name']
    tag = (' 〔归档〕' if row['archived'] else '') + (' 〔Fork〕' if row['fork'] else '')
    return f'[{name}]({GITHUB}{name}){tag}'


def category_link(key):
    return f'[{CATEGORIES[key]}](CATEGORIES.md#{key})'


def navigation(rows):
    counts = Counter(r['category'] for r in rows)
    cells = [f'{category_link(k)} · {counts[k]}' for k in CATEGORIES]
    return ['| 校园生活 | 教务与网络 | 学习与发展 |', '| --- | --- | --- |'] + [
        '| ' + ' | '.join(cells[i::6]) + ' |' for i in range(6)
    ]


def table(rows, full=False, show_tags=False):
    parts = ['总榜', 'Stars', '仓库', '用途']
    if full:
        parts.append('分类')
    parts.append('最近推送')
    lines = ['| ' + ' | '.join(parts) + ' |',
             '| ---: | ---: |' + ' --- |' * (len(parts) - 2)]
    for r in rows:
        use = r['description']
        if show_tags and r['tags']:
            use += '<br>' + ' · '.join(tag for values in r['tags'].values() for tag in values)
        cols = [str(r['rank']), f"{r['stars']:,}", repo_link(r), use]
        if full:
            cols.append(category_link(r['category']))
        cols.append(r['pushed'] or '—')
        lines.append('| ' + ' | '.join(cols) + ' |')
    return lines


def text(lines):
    return '\n'.join(lines).rstrip() + '\n'


def render(projects, snapshot):
    rows = ranked(projects, snapshot)
    repos, date = snapshot['repos'], snapshot['date']
    tags = load_tags(repos)
    apply_tags(rows, repos, tags)
    community = load_community(projects, repos, tags)
    counts = Counter(i['section'] for i in community['items'])
    covered = sum(bool(r['tags']) for r in rows)
    board = load_board(repos)
    calls = '、'.join(f'[{i["title"]}]({i["source"]})' for i in board if i['status'] == STATUS['招募'])
    status = f"**{len(rows)} 个公开仓库** · {len(CATEGORIES)} 个分类 · {date}（北京时间）"
    archive = sum(r['archived'] for r in rows)
    missing = len(repos) - len(rows)
    note = (f"按 GitHub Star 数从高到低排列，同星按完整仓库名排序，忽略大小写。"
            f"含 {archive} 个已归档仓库。最近推送日期按北京时间显示。")
    if missing:
        note += f' 本次有 {missing} 个项目不可见或内容为空，暂未计入。'
    shortcuts = [f"[{label}]({GITHUB}{repos[src]['name']})" for label, src in SHORTCUTS
                 if src in repos and not repos[src].get('unavailable')]
    top = [
        NOTICE, '# Awesome BUAA · 北航生活与学习', '',
        '从第一次到校找宿舍，到导出课表、选自习室、准备毕业答辩，按用途查找北京航空航天大学相关的 GitHub 项目。', '',
        status, '',
        f'**[在线搜索仓库 ↗]({PAGES})**　/　**[一起共建 ↗]({PAGES}#museum)**　/　[维护招募栏]({PAGES}#recruit)　/　'
        '[全部 Star 排名](RANKING.md)　/　[按分类浏览](CATEGORIES.md)　/　'
        f'[下载离线搜索页]({HOME}/raw/refs/heads/main/docs/index.html)　/　'
        f'[补充项目]({HOME}/issues/new?template=project.yml)', '',
        '## 常用入口', '', ' · '.join(shortcuts), '',
        '## 一起共建 Awesome BUAA', '',
        '还记得当年的校园工具吗？写一段回忆、复现一个旧问题，或帮忙改一条标签，都可以从这里开始。', '',
        '| 共建方向 | 可以先做的事 | 已整理 |',
        '| --- | --- | ---: |',
        *[f'| [{s["label"]}]({PAGES}#{key}) | {s["prompt"]} | {counts[key]} 条 |'
          for key, s in SECTIONS.items()], '',
        f'[在 GitHub 读共建清单](COMMUNITY.md) · [查看待核对的提议]({QUEUE}) · [投稿与审核流程](CONTRIBUTING.md)', '',
        f'已为 {covered} 个仓库初步整理标签。可以[按校区、平台、人群和主题筛选]({PAGES}#filters)，'
        '再点仓库旁的「校对」提出修改。新提议经维护者核对后收录。', '',
        '## 维护招募栏', '',
        f'想帮忙更新食堂价格、核对新生指南，或为下一届整理课程笔记？这里有 {board_summary(board)}。', '',
        *([f'{calls}在项目说明中列出了招募或加入方式。', ''] if calls else []),
        '招募栏区分原项目招募、欢迎贡献、本站建议和待确认的历史招募。每项都列出建议周期、第一步和原文。', '',
        f'**[在线筛选维护任务]({PAGES}#recruit)** · [在 GitHub 阅读完整清单](RECRUIT.md) · [发布或更正招募]({FORM})', '',
        '## 分类导航', '', *navigation(rows), '',
        '## GitHub Star 前 15 名', '', *table(rows[:15]), '',
        f'[查看全部 {len(rows)} 个仓库的排名 →](RANKING.md)', '',
        '## 如何使用这份清单', '',
        f'- **查找项目**　打开[在线搜索页]({PAGES})，按 `/` 搜索仓库名、作者或用途。可以输入“食堂”“电费”或“课表 Android”，再按分类筛选、隐藏已归档项目，或按最近推送排序。',
        '- **理解排名**　' + note + 'Star 反映关注度，项目是否适配当前校内系统请查阅原仓库。',
        '- **使用前**　这里是非官方索引。历史资料、课程原型和停服项目也可能在列。涉及账号、课件、选课或预约时，请先检查权限、凭据处理方式和学校规定。',
        '- **更新与纠错**　GitHub Actions 每周刷新一次已收录仓库的公开数据。新增项目和分类由人工审核，欢迎[提交线索或更正](CONTRIBUTING.md)。', '',
        '### 来源与致谢', '',
        '项目线索来自 [GitHub 公开搜索](https://github.com/search?q=buaa&type=repositories)、各项目主页与 README。'
        '感谢 [buaahub/awesome-buaa](https://github.com/buaahub/awesome-buaa) 的先期整理，以及 '
        '[北航新生入学民间指引](https://github.com/BUAA-Wjay/BUAANew)、'
        '[Awesome BUAA CS](https://github.com/awesome-buaa-cs) 和 '
        '[软院学生会资料站](https://github.com/Soft-Where-21) 等社区资源。', '',
        '[收录范围和检索记录](CONTRIBUTING.md) · [项目清单](data/projects.tsv) · [GitHub 数据快照](data/stars.json)',
    ]
    ranking = [
        NOTICE, '# GitHub Star 总榜', '', '[首页](README.md) · [分类索引](CATEGORIES.md)', '',
        status, '', note, '', '点击项目名查看原仓库，点击分类查看同类项目。', '',
    ]
    chunks = [rows[i:i + 100] for i in range(0, len(rows), 100)]
    ranking.extend([' · '.join(f"[{a[0]['rank']}–{a[-1]['rank']}](#rank-{a[0]['rank']})" for a in chunks), ''])
    for chunk in chunks:
        low, high = chunk[0]['rank'], chunk[-1]['rank']
        ranking.extend([f'<a id="rank-{low}"></a>', '', f'## 第 {low}–{high} 名', '',
                        *table(chunk, full=True), '', '[返回总榜顶部](#github-star-总榜)', ''])
    categories = [
        NOTICE, '# 分类索引', '', '[首页](README.md) · [Star 总榜](RANKING.md)', '',
        status, '', note, '',
        f'[按细分标签筛选与校对]({PAGES}#filters) · [参与共建](COMMUNITY.md)', '',
        '标签来自仓库简介和原文，部分信息有待校对。未标注的范围请以项目说明为准。', '',
        *navigation(rows), '',
    ]
    for cat, label in CATEGORIES.items():
        group = [r for r in rows if r['category'] == cat]
        categories.extend([f'<a id="{cat}"></a>', '', f'## {label} · {len(group)}', '',
                           *table(group, show_tags=True), '', '[返回分类索引](#分类索引)', ''])
    template = Path(__file__).with_name('index.template.html').read_text(encoding='utf-8')
    if template.count('__CATALOG__') != 1:
        raise ValueError('搜索页模板缺少唯一的数据位置')
    data = {'date': date, 'categories': CATEGORIES, 'recruitment': board, 'form': FORM,
            'community': community, 'facets': FACETS,
            'guide': HOME + '/blob/main/RECRUIT.md',
            'tracks': list(TRACKS.values()), 'statuses': list(STATUS.values()),
            'rows': [{k: v for k, v in r.items() if k != 'id'} for r in rows]}
    embedded = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    return {'README.md': text(top), 'RANKING.md': text(ranking), 'CATEGORIES.md': text(categories),
            'RECRUIT.md': text(board_lines(board)),
            'COMMUNITY.md': text(community_lines(community)),
            'docs/index.html': template.replace('__CATALOG__', embedded)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--refresh', action='store_true', help='使用已认证的 gh 更新 GitHub 数据')
    modes.add_argument('--check', action='store_true', help='离线校验所有生成文件')
    args = parser.parse_args()
    projects = load_projects()
    snapshot = json.loads(SNAPSHOT.read_text(encoding='utf-8')) if SNAPSHOT.exists() else {}
    if args.refresh:
        snapshot = refresh(projects, snapshot.get('repos', {}))
    if not snapshot:
        parser.error('缺少快照，请先执行 --refresh')
    files = render(projects, snapshot)
    if args.refresh:
        files['data/stars.json'] = serialize(snapshot)
    wrong = []
    for name, body in files.items():
        path = ROOT / name
        if args.check:
            if not path.is_file() or path.read_text(encoding='utf-8') != body:
                wrong.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding='utf-8')
    if wrong:
        raise SystemExit('以下生成结果已过期 ' + ', '.join(wrong))
    print(f"{len(ranked(projects, snapshot))} 个公开仓库，{len(CATEGORIES)} 个分类，快照日期 {snapshot['date']}")


if __name__ == '__main__':
    main()
