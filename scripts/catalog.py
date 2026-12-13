"""Collect public GitHub metadata. Read the full project list from data/projects.tsv."""
import csv
import json
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / 'data/stars.json'
ZONE = ZoneInfo('Asia/Shanghai')
REPO = re.compile(r'[A-Za-z0-9-]+/[A-Za-z0-9_.-]+')
# The order here determines navigation order. Each repo has one primary category.
CATEGORIES = {
    'welcome': '新生指南与校园资讯',
    'daily': '食宿、出行与校园地图',
    'campus': '综合客户端与教务服务',
    'sports': '图书馆与体育场馆',
    'social': '社区、文创与校园游戏',
    'clubs': '社团、志愿服务与竞赛',
    'calendar': '课表、日历与自习室',
    'choose': '选课、博雅与课堂事务',
    'grades': '查分、绩点与毕业学分',
    'elearn': '课堂回放与在线学习',
    'network': '校园网与流量',
    'cloud': '云盘、邮箱与文献',
    'courses': '院系资料与培养方案',
    'practice': '单科笔记与复习指南',
    'labs': '实验与课程工具',
    'exams': '考研、推免与深造',
    'thesis': '毕业论文与开题报告',
    'design': '汇报、简历与设计素材',
}


def load_projects(path=ROOT / 'data/projects.tsv'):
    projects, seen = {}, set()
    with path.open(encoding='utf-8', newline='') as stream:
        rows = csv.reader(stream, delimiter='\t', quoting=csv.QUOTE_NONE)
        if next(rows, None) != ['repo', 'category', 'description']:
            raise ValueError('项目清单缺少表头')
        for line, (name, cat, description) in enumerate(rows, 2):
            if not REPO.fullmatch(name) or name.split('/')[1] in {'.', '..'}:
                raise ValueError(f'第 {line} 行仓库名无效')
            if name.lower() in seen or name.lower() == 'ethanhuangebor/awesome-buaa':
                raise ValueError(f'重复收录或自收录 {name}')
            if cat not in CATEGORIES or not description.strip() or re.search(r'[|<>\[\]]', description):
                raise ValueError(f'第 {line} 行分类或说明无效')
            seen.add(name.lower())
            projects[name] = (cat, description)
    if not projects:
        raise ValueError('清单为空')
    return projects


def fetch_batch(names):
    parts = []
    for i, name in enumerate(names):
        owner, repo = name.split('/')
        parts.append(f'r{i}:repository(owner:"{owner}",name:"{repo}")'
                     '{id nameWithOwner isPrivate isEmpty isArchived isFork pushedAt stargazerCount}')
    # A partial GraphQL response can contain both data and per-repository NOT_FOUND errors.
    for attempt in range(3):
        proc = subprocess.run(['gh', 'api', 'graphql', '-f', 'query=query {' + ' '.join(parts) + '}'],
                              text=True, capture_output=True, timeout=120)
        try:
            payload = json.loads(proc.stdout)
            data, errors = payload['data'], payload.get('errors', [])
            missed = {e['path'][0] for e in errors if e.get('type') == 'NOT_FOUND' and e.get('path')}
            if (not proc.returncode or errors) and len(missed) == len(errors) and isinstance(data, dict):
                return [data[f'r{i}'] if f'r{i}' not in missed else None for i in range(len(names))]
        except (ValueError, KeyError, TypeError):
            pass
        if attempt < 2:
            time.sleep(2 ** (attempt + 1))
    raise RuntimeError(f'GitHub 查询失败，未更新快照。{proc.stderr[:250]}')


def refresh(projects, previous, fetch=fetch_batch):
    names = sorted(projects, key=str.lower)
    rows, ids = {}, set()
    for start in range(0, len(names), 40):
        batch = names[start:start + 40]
        results = fetch(batch)
        if len(results) != len(batch):
            raise RuntimeError('GitHub 响应不完整')
        for source, data in zip(batch, results):
            old = previous.get(source, {})
            if not data or data['isPrivate'] or data['isEmpty']:
                print('不可见或空仓库', source, file=sys.stderr)
                rows[source] = {'id': old.get('id'), 'unavailable': True}
                continue
            name = data['nameWithOwner']
            if old.get('id') and data['id'] != old['id']:
                raise ValueError(f'{source} 的仓库 ID 已更换，请人工核对')
            if data['id'] in ids:
                raise ValueError(f'{source} 与另一条记录指向同一仓库 {name}')
            ids.add(data['id'])
            pushed = data['pushedAt']
            rows[source] = {
                'id': data['id'], 'name': name, 'stars': data['stargazerCount'],
                'pushed': datetime.fromisoformat(pushed.replace('Z', '+00:00')).astimezone(ZONE).date().isoformat() if pushed else None,
                'archived': data['isArchived'], 'fork': data['isFork'],
            }
        print(f'已核对 {start + len(batch)}/{len(names)}', flush=True)
    if not ids or (len(names) >= 20 and len(ids) < 0.9 * len(names)):
        raise RuntimeError('缺失项目过多，保留上次快照')
    return {'date': datetime.now(ZONE).date().isoformat(), 'repos': rows}


def ranked(projects, snapshot):
    repos = snapshot['repos']
    if projects.keys() != repos.keys():
        raise ValueError('项目与快照不一致，请先执行 --refresh')
    ids, rows = set(), []
    for source, (cat, description) in projects.items():
        row = repos[source]
        if row.get('unavailable'):
            continue
        if (not REPO.fullmatch(row['name']) or not row['id'] or row['id'] in ids
                or type(row['stars']) is not int or row['stars'] < 0):
            raise ValueError(f'快照数据异常 {source}')
        ids.add(row['id'])
        rows.append(dict(row, category=cat, description=description))
    rows.sort(key=lambda row: (-row['stars'], row['name'].lower()))
    for i, row in enumerate(rows, 1):
        row['rank'] = i
    return rows


def serialize(snapshot):
    # One line per repository keeps the weekly diff small.
    lines = [f'    {json.dumps(k)}: {json.dumps(v)}' for k, v in snapshot['repos'].items()]
    return '{\n  "date": "' + snapshot['date'] + '",\n  "repos": {\n' + ',\n'.join(lines) + '\n  }\n}\n'
