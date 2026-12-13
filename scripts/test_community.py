"""Offline tests for editorial data and every generated community entry point."""
import json
import re
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from build import render
from catalog import SNAPSHOT, load_projects
from community import (FACETS, FIELDS, FORM, HALL, PAGES, QUEUE, ROOT, SECTIONS,
                       apply_lanes, apply_tags, evidence, load_candidates, load_community, load_tags)


class CommunityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'test.tsv'
        self.projects = {'a/b': ('daily', '校园地图')}
        self.repos = {'a/b': {'name': 'new/name', 'pushed': '2019-01-01', 'archived': True}}
        self.pin = 'a' * 40 + '/docs/说明.md?plain=1#L3-L5'
        self.row = ['a/b', 'museum', '服务关闭', '早期地图', '标注地点', '核对时间', self.pin, '2026-02-28']

    def write_rows(self, fields, *rows):
        self.path.write_text(''.join('\t'.join(r) + '\n' for r in (fields, *rows)), encoding='utf-8')

    def test_tags_are_optional_but_validated_and_follow_renames(self):
        header = ['repo', *FACETS]
        row = ['a/b', '学院路、沙河', '', '新生', '校园地图']
        self.write_rows(header, row)
        tags = load_tags(self.repos, self.path)
        rows = [{'name': 'new/name'}, {'name': 'other/name'}]
        apply_tags(rows, self.repos, tags)
        self.assertEqual(rows[0]['tags']['campus'], ['学院路', '沙河'])
        self.assertEqual(rows[1]['tags'], {})
        for invalid in [[row, row], [['a/b', '', '', '', '']], [['a/c', *row[1:]]],
                        [[*row[:4], 'a、a']], [[*row[:4], '<script>']], [row[:4]]]:
            self.write_rows(header, *invalid)
            with self.assertRaises(ValueError):
                load_tags(self.repos, self.path)

    def test_exclusive_destinations_and_archive_is_not_a_decision(self):
        second = self.row.copy()
        second[1:3] = ['repair', '待复现']
        second[6] = 'issues/42'
        self.write_rows(FIELDS, self.row, second)
        with self.assertRaisesRegex(ValueError, '去向冲突'):
            load_community(self.projects, self.repos, {}, self.path)
        self.write_rows(FIELDS, self.row)
        memorial = load_community(self.projects, self.repos, {}, self.path)
        rows = [dict(name='new/name', rank=1), dict(name='c/d', archived=True, rank=2)]
        apply_lanes(rows, memorial, [])
        self.assertEqual(rows[0]['lane'], 'museum')
        self.assertNotIn('lane', rows[1])
        self.assertEqual([r['rank'] for r in rows], [1, 2])
        with self.assertRaises(ValueError):
            apply_lanes(rows, memorial, [{'name': 'new/name'}])
        self.assertIn('new/name/blob/', memorial['items'][0]['source'])
        self.write_rows(FIELDS, second)
        items = load_community(self.projects, self.repos, {}, self.path)['items']
        self.assertEqual(items[0]['section'], 'repair')
        self.assertTrue(items[0]['archived'])
        self.assertEqual(items[0]['source'], 'https://github.com/new/name/issues/42')
        missing = {'a/b': {'unavailable': True}}
        self.assertEqual(load_community(self.projects, missing, {}, self.path)['items'], [])

    def test_candidates_separate_from_existing_and_renamed_repositories(self):
        fields = ['repo', 'category', 'description', 'check', 'source', 'checked']
        row = ['new/project', 'daily', '地图', '核对校区', self.pin, '2026-02-28']
        self.write_rows(fields, row)
        item, = load_candidates(self.repos, self.path)
        self.assertEqual(item['name'], 'new/project')
        self.assertIn('template=project.yml', item['submit'])
        for name in ['a/b', 'NEW/Name', 'new/PROJECT', 'bad/name/path', 'EthanHuangEbor/awesome-buaa']:
            self.write_rows(fields, row, [name, *row[1:]])
            with self.assertRaises(ValueError):
                load_candidates(self.repos, self.path)

    def test_untrusted_or_ambiguous_fields_rejected(self):
        self.write_rows(FIELDS, self.row, self.row)
        with self.assertRaises(ValueError):
            load_community(self.projects, self.repos, {}, self.path)
        for index, invalid in [(0, 'bad/name'), (1, 'missing'), (2, '已归档'), (3, '[链接]'),
                               (4, 'a|b'), (5, ''), (6, 'issues/-1'), (7, '2026-02-29')]:
            row = self.row.copy()
            row[index] = invalid
            self.write_rows(FIELDS, row)
            with self.assertRaises(ValueError):
                load_community(self.projects, self.repos, {}, self.path)
        for source in ['https://example.com', self.pin.replace('docs', '..'),
                       self.pin.replace('L3-L5', 'L5-L2'), self.pin.replace('a' * 40, 'main')]:
            with self.assertRaises(ValueError):
                evidence('a/b', source)

    def test_published_tasks_and_tag_metadata(self):
        snapshot = json.loads(SNAPSHOT.read_text(encoding='utf-8'))
        files = render(load_projects(), snapshot)
        page = files['docs/index.html']
        data = json.loads(re.search(r'const catalog = (.*);', page).group(1))
        self.assertEqual(re.findall(r'^## (.+)$', files['README.md'], re.M),
                         ['仓库榜单', '子项目维护', '项目维护'])
        nav = re.search(r'<nav class="wrap views".*?</nav>', page, re.S).group(0)
        self.assertEqual(re.findall(r'href="#(\w+)"[^>]*>(.*?)</a>', nav),
                         [('ranking', '仓库榜单'), ('recruit', '子项目维护'), ('maintain', '项目维护')])
        tasks = data['community']['items']
        self.assertEqual(data['facets'], FACETS)
        self.assertIn(QUEUE, files['COMMUNITY.md'])
        self.assertIn(PAGES + '#filters', files['README.md'])
        self.assertTrue((ROOT / '.github/ISSUE_TEMPLATE/community.yml').is_file())
        for section in SECTIONS:
            self.assertIn(PAGES + '#' + section, files['README.md'])
            self.assertIn(f'id="{section}"', files['COMMUNITY.md'])
        ranked = {r['name']: r for r in data['rows']}
        for item in data['community']['candidates']:
            self.assertNotIn(item['name'], ranked)
            self.assertIn(item['submit'], files['COMMUNITY.md'])
            self.assertIn(item['source'], files['COMMUNITY.md'])
        self.assertTrue((ROOT / '.github/workflows/discover.yml').is_file())
        for item in tasks:
            if item['section'] != 'classify':
                self.assertEqual(ranked[item['name']]['lane'], item['section'])
                self.assertIn(f"COMMUNITY.md#{item['section']}", files['RANKING.md'])
            if item['section'] == 'museum':
                self.assertIn(HALL[item['status']], files['COMMUNITY.md'])
            self.assertEqual(item['tags'], ranked[item['name']]['tags'])
            self.assertIn(item['source'], files['COMMUNITY.md'])
            self.assertIn(item['submit'], files['COMMUNITY.md'])
            self.assertTrue(item['submit'].startswith(FORM + '&'))
            query = parse_qs(urlparse(item['submit']).query)
            self.assertEqual(query['repository'], ['https://github.com/' + item['name']])
            self.assertIn('[项目维护]', query['title'][0])
            self.assertIn(SECTIONS[item['section']]['label'], query['title'][0])


if __name__ == '__main__':
    unittest.main()
