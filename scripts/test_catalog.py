import contextlib
import io
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from unittest.mock import patch

from catalog import CATEGORIES, ROOT, SNAPSHOT, fetch_batch, load_projects, ranked, refresh, serialize
from build import render
from recruitment import FIELDS, FORM, HOME, PAGES, load_board


def sample(name, stars=0):
    return dict(id=name, nameWithOwner=name, stargazerCount=stars, isPrivate=False,
                isEmpty=False, isArchived=False, isFork=False, pushedAt='2026-06-11T17:01:00Z')


class CatalogTests(unittest.TestCase):
    def test_ranking_tie_zero_and_time_zone(self):
        projects = {n: ('cloud', '云盘') for n in ['a/z', 'B/a', 'z/a']}
        def fake(names):
            return [sample(name, 3 if name == 'z/a' else 0) for name in names]
        with contextlib.redirect_stdout(io.StringIO()):
            snap = refresh(projects, {}, fake)
        result = ranked(projects, json.loads(serialize(snap)))
        self.assertEqual([(r['rank'], r['name']) for r in result], [(1, 'z/a'), (2, 'a/z'), (3, 'B/a')])
        self.assertEqual(result[0]['pushed'], '2026-06-12')

    def test_unavailable_never_ranked_as_zero(self):
        projects = {n: ('daily', '用电查询') for n in ['a/b', 'c/d', 'e/f', 'g/h']}
        fake = [None, dict(sample('c/d'), isEmpty=True), dict(sample('e/f'), isPrivate=True),
                dict(sample('new/name'), isArchived=True)]
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            snap = refresh(projects, {}, lambda names: fake)
        result = ranked(projects, snap)
        self.assertEqual([r['name'] for r in result], ['new/name'])
        self.assertTrue(result[0]['archived'])

    def test_refuse_duplicate_or_reused_identity(self):
        with self.assertRaises(ValueError):
            refresh(['a/b', 'c/d'], {}, lambda names: [sample('a/b')] * 2)
        with self.assertRaises(ValueError):
            refresh(['a/b'], {'a/b': {'id': 'old'}}, lambda names: [sample('a/b')])

    def test_reject_bad_input(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'list.tsv'
            for line in ['A/b\tcloud\t测试', 'a/c\tbad\t未知', 'a/../d\tdaily\t错误', 'b/c\tcloud\t[跳转]']:
                path.write_text('repo\tcategory\tdescription\na/b\tcloud\t云盘\n' + line + '\n', encoding='utf-8')
                with self.assertRaises(ValueError):
                    load_projects(path)

    @patch('catalog.time.sleep')
    @patch('catalog.subprocess.run')
    def test_api_errors(self, run, sleep):
        obj = {'data': {'r0': None, 'r1': sample('a/b')}, 'errors': [{'path': ['r0'], 'type': 'NOT_FOUND'}]}
        run.return_value = subprocess.CompletedProcess([], 1, stdout=json.dumps(obj), stderr='')
        self.assertEqual(fetch_batch(['c/d', 'a/b']), [None, sample('a/b')])
        obj['errors'][0]['type'] = 'RATE_LIMITED'
        run.return_value.stdout = json.dumps(obj)
        with self.assertRaises(RuntimeError):
            fetch_batch(['c/d', 'a/b'])

    def test_board_uses_current_name_and_skips_inactive_repos(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'board.tsv'
            pin = 'a' * 40 + '/参与项目.md?plain=1#L5-L12'
            row = f'a/b\tarchive\t招募\t目录\t每年\t查缺补漏\t2026-11-12\t{pin}\n'
            path.write_text('\t'.join(FIELDS) + '\n' + row, encoding='utf-8')
            repo = dict(name='c/d', archived=False, pushed='2026-11-30')
            item, = load_board({'a/b': repo}, path)
            self.assertEqual(item['name'], 'c/d')
            self.assertIn('/c/d/blob/', item['source'])
            self.assertIn('%E5%8F%82', item['source'])
            self.assertEqual(item['reviewed'], '2026-11-12')
            self.assertEqual(load_board({'a/b': dict(repo, archived=True)}, path), [])
            self.assertEqual(load_board({'a/b': {'unavailable': True}}, path), [])

    def test_board_rejects_invalid_entries(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'board.tsv'
            repo = dict(name='a/b', archived=False, pushed=None)
            pin = 'a' * 40 + '/README.md?plain=1#L1-L5'
            row = f'a/b\tupdate\t贡献\t食堂\t每周\t核价\t2026-11-12\t{pin}\n'
            for bad in [row * 2, row.replace('a/b', 'c/d'), row.replace('update', 'unknown'),
                        row.replace('贡献', '未核实'), row.replace('食堂', '[链接]'),
                        row.replace('-11-', '-13-'), row.replace(pin, 'https://example.com'),
                        row.replace('L1-L5', 'L7-L2'), row.replace('a' * 40, 'main')]:
                path.write_text('\t'.join(FIELDS) + '\n' + bad, encoding='utf-8')
                with self.assertRaises(ValueError):
                    load_board({'a/b': repo}, path)

    def test_all_views_and_links(self):
        projects = load_projects()
        snapshot = json.loads(SNAPSHOT.read_text(encoding='utf-8'))
        items = ranked(projects, snapshot)
        files = render(projects, snapshot)
        self.assertIn('](https://ethanhuangebor.github.io/awesome-buaa/)',
                      files['README.md'].split('## 常用入口')[0])
        names = [r['name'] for r in items]
        for file in ('RANKING.md', 'CATEGORIES.md'):
            links = re.findall(r'\]\(https://github.com/([^/)]+/[^/)]+)\)', files[file])
            self.assertCountEqual(links, names)
            if file == 'RANKING.md':
                self.assertEqual(links, names)
        embedded = re.search(r'const catalog = (.*);', files['docs/index.html'])
        data = json.loads(embedded.group(1))
        self.assertEqual([r['name'] for r in data['rows']], names)
        self.assertEqual(data['categories'], CATEGORIES)
        self.assertIn(PAGES + '#recruit', files['README.md'].split('## 常用入口')[0])
        self.assertIn('href="#recruit"', files['docs/index.html'])
        self.assertTrue((ROOT / '.github/ISSUE_TEMPLATE/recruitment.yml').is_file())
        board = data['recruitment']
        self.assertEqual(board, load_board(snapshot['repos']))
        self.assertEqual(len({i['name'] for i in board}), len(board))
        available = {row['name'] for row in items if not row['archived']}
        for i in board:
            self.assertIn(i['name'], available)
            self.assertIn(f']({i["source"]})', files['RECRUIT.md'])
            self.assertIn(f']({i["join"]})', files['RECRUIT.md'])
            self.assertTrue(i['join'].startswith(FORM + '&'))
            self.assertIn(HOME + '/issues/new', i['join'])
            query = parse_qs(urlparse(i['join']).query)
            self.assertEqual(query['repository'], ['https://github.com/' + i['name']])
            self.assertIn(i['name'], query['title'][0])
        for file in ('README.md', 'CATEGORIES.md', 'RANKING.md', 'RECRUIT.md'):
            for dest in re.findall(r'\]\((?!https://)([^)]+)\)', files[file]):
                target, _, anchor = dest.partition('#')
                if not target:
                    target = file
                self.assertTrue(target in files or (ROOT / target).is_file(), dest)
                if anchor:
                    page = files[target]
                    title = re.search(r'^# (.+)$', page, re.M).group(1).lower().replace(' ', '-')
                    self.assertTrue(f'id="{anchor}"' in page or title == anchor, dest)


if __name__ == '__main__':
    unittest.main()
