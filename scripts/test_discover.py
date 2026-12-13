import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from discover import LIMIT, main, queries, report, search, shortlist, tracked

TODAY = date(2026, 12, 13)


def project(name='a/b', **overrides):
    row = dict(id=name, nameWithOwner=name, visibility='PUBLIC', isEmpty=False, isArchived=False,
               isFork=False, description='北航课表', createdAt='2026-12-07T17:00:00Z',
               pushedAt='2026-12-10T19:01:00Z')
    return {**row, **overrides}


class DiscoveryTests(unittest.TestCase):
    def test_skip_known_names_ids_and_optional_candidates(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / 'data'
            folder.mkdir()
            (folder / 'projects.tsv').write_text('repo\tcategory\tdescription\nx/old\tdaily\t校车\n', encoding='utf-8')
            snap = {'repos': {'x/old': {'name': 'x/new', 'id': 'ID1'}, 'y/missing': {'id': 'ID2', 'unavailable': True}}}
            (folder / 'stars.json').write_text(json.dumps(snap), encoding='utf-8')
            self.assertEqual(len(shortlist([project()], tracked(folder.parent), TODAY)), 1)
            (folder / 'candidates.tsv').write_text('repo\tstatus\nA/B\t待核对\n', encoding='utf-8')
            known = tracked(folder.parent)
            rows = [project(name) for name in ['x/OLD', 'X/new', 'a/b', 'EthanHuangEbor/awesome-buaa']]
            rows.extend([project('x/newer', id='ID1'), project('y/back', id='ID2')])
            self.assertEqual(shortlist(rows, known, TODAY), [])

    def test_skip_private_empty_archived_forks_and_irrelevant(self):
        rows = [project(visibility='PRIVATE'), project(visibility='INTERNAL'), project(isEmpty=True),
                project(isArchived=True), project(isFork=True), project(pushedAt=None), None,
                project(description='Beihang arXiv dataset campus'), project(description='北航 暗物质模型'),
                project(description='校园网钓鱼'), project('abc/../def'), project('abc/..'),
                project('evil/link](https://example.com)'), project('evil/link\n::warning::')]
        self.assertEqual(shortlist(rows, (set(), set()), TODAY), [])
        self.assertIn('未发现', report([], TODAY))

    def test_campus_term_alone_or_incidental_school_reference_is_not_enough(self):
        rows = [project('BUAA-user/JLU-Campus', description='吉林大学中心校区三维重建'),
                project('shop/campus-flyers', description='北航地推传单'),
                project('a/beihang-thesis', description='北京航空航天大学硕士论文题录与概要'),
                project('lab/buaa-team-schedule', description=None)]
        self.assertEqual([p[0] for p in shortlist(rows, (set(), set()), TODAY)], ['lab/buaa-team-schedule'])

    def test_shortlist_dedup_and_safe_rendering(self):
        rows = [project(description='北航校车和课表\n![image](https://example.com)\n::warning:: <script>'),
                project('A/B'), project('c/d', id='a/b'), project('e/BUAA-schedule', description=None)]
        picks = shortlist(rows, (set(), set()), TODAY)
        self.assertEqual([p[0] for p in picks], ['a/b', 'e/BUAA-schedule'])
        rendered = report(picks, TODAY)
        self.assertIn('校园生活、课表与教务', rendered)
        self.assertIn('2026-12-08 | 2026-12-11', rendered)
        self.assertNotRegex(rendered, r'example.com|script|::warning::')

    def test_new_projects_featured_and_limit(self):
        rows = [project(f's/u{i}', createdAt='2020-12-03T08:01:00Z', description='北航课表和毕业设计')
                for i in range(20)]
        rows.append(project('z/fresh'))
        picks = shortlist(rows, (set(), set()), TODAY)
        self.assertEqual(len(picks), LIMIT)
        self.assertEqual(picks[0][0], 'z/fresh')

    @patch('discover.subprocess.run')
    def test_graphql_error_does_not_leak_response(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, '{"errors":["sensitive"]}', 'secret')
        with self.assertRaises(RuntimeError) as error:
            search('北航')
        self.assertNotRegex(str(error.exception), r'sensitive|secret')

    @patch('discover.time.sleep')
    @patch('discover.subprocess.run')
    def test_read_only_search_budget(self, run, sleep):
        queries_today = list(queries(TODAY))
        self.assertEqual(sum('created:>=2026-12-05' in q for q in queries_today), 2)
        self.assertEqual(sum('pushed:>=2026-11-13' in q for q in queries_today), 4)
        response = {'data': {'search': {'nodes': [project('example/BUAA-map')]}}}
        run.return_value = subprocess.CompletedProcess([], 0, json.dumps(response))
        with contextlib.redirect_stdout(io.StringIO()) as captured:
            main()
        self.assertEqual(captured.getvalue().count('[example/BUAA-map]'), 1)
        self.assertEqual(run.call_count, 6)
        self.assertEqual(sleep.call_count, 5)
        for invocation in run.call_args_list:
            cmd = invocation.args[0]
            self.assertEqual(cmd[:3], ['gh', 'api', 'graphql'])
            self.assertTrue(cmd[4].startswith('query=query '))
            self.assertIn('is:public', cmd[6])


if __name__ == '__main__':
    unittest.main()
