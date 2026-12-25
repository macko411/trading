import io
import unittest
from pathlib import Path
from audit import audit, D, FIELDS

EXAMPLE = Path(__file__).with_name('example.csv').read_text()


class SetupTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(audit(io.StringIO(EXAMPLE)), ({'long': 1, 'short': 1}, []))

    def test_columns_track_pine(self):
        code = Path(__file__).with_name('continuation.pine').read_text()
        for name in FIELDS:
            self.assertIn('"' + name + '"', code)

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            audit(io.StringIO('time,close'))

    def test_bad_rows(self):
        for replacement in ['100,,103', '100,98,104', '100,100,103',
                            '100,102,103', 'NaN,98,103', '100,98,97']:
            with self.subTest(replacement=replacement):
                counts, errors = audit(io.StringIO(EXAMPLE.replace('100,98,103', replacement)))
                self.assertEqual(counts['long'], 0)
                self.assertEqual(len(errors), 1)
                self.assertIn('line 3', errors[0])

    def test_filter(self):
        data = EXAMPLE.replace('103,1,1,1,1,1,1', '103,1,1,1,0,1,0')
        self.assertIn('BB Filter Pass', audit(io.StringIO(data))[1][0])

    def test_rounded_export(self):
        data = EXAMPLE.replace('103,', '103.01,')
        self.assertFalse(audit(io.StringIO(data), tolerance=D('0.01'))[1])

    def test_custom_ratio(self):
        data = EXAMPLE.replace('103,', '104,').replace('97,', '96,')
        self.assertFalse(audit(io.StringIO(data), rr=D(2))[1])
