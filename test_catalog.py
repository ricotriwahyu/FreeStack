import unittest
from io import StringIO
from pathlib import Path

from check_catalog import check
from build import read_rows, refresh
from unittest.mock import patch


class CatalogValidation(unittest.TestCase):
    def setUp(self):
        header, sample = Path('resources.tsv').read_text(encoding='utf-8').splitlines()[:2]
        self.columns = header.split('\t')
        self.sample = dict(zip(self.columns, sample.split('\t')))
        self.base = header + '\n' + sample + '\n'

    def appended(self, **fields):
        row = dict(self.sample, **fields)
        return StringIO(self.base + '\t'.join(row[k] for k in self.columns) + '\n')

    def test_invalid_submissions(self):
        for fields in [dict(icon=''), dict(name=self.sample['name'].upper()),
                       dict(url='https://example.org/pricing?ref=partner'),
                       dict(url='https://example.org/invite/reward'),
                       dict(url='https://example.org/%72ef/code'), dict(url='http://example.org/')]:
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                check(self.appended(**{'name':'New Tool', 'url':'https://example.org/', **fields}))

    def test_duplicate_source(self):
        with self.assertRaises(ValueError):
            check(self.appended(name='Different Name',url=self.sample['url'].rstrip('/')+'/#pricing'))

    def test_valid_resource(self):
        check(self.appended(name='Another tool',url='https://example.org/pricing'))

    def test_student_catalog(self):
        rows = read_rows('students')
        self.assertEqual({r['model'] for r in rows}, {'Free', 'Credits', 'Discount', 'Trial'})
        self.assertTrue(all(r['proof'] and r['term'] for r in rows))
        text = Path('students.tsv').read_text(encoding='utf-8')
        for invalid in [text.replace('\tCredits\t', '\tHosted\t', 1),
                        text.replace('\tEnrollment\t', '\tUnverified\t', 1),
                        text.replace('#jetbrains', '#github-copilot'),
                        text.replace('#jetbrains', '#bad/path')]:
            with self.assertRaises(ValueError):
                check(StringIO(invalid), students=True)

    @patch('build.probe', return_value=(200, {'jetbrains'}))
    def test_pack_checked_once_and_missing_offer_flagged(self, probe):
        rows = [{'url':'https://education.github.com/pack#'+slug} for slug in ['jetbrains','expired']]
        refresh(rows, {}, True)
        probe.assert_called_once_with('https://education.github.com/pack')
        self.assertEqual([r['status'] for r in rows], [200, 404])
