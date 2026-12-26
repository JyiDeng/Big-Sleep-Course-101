"""Exercise tests use only temporary copies of the example data."""

import csv
import io
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

import score


class PairTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "copy.csv"
        with score.DEFAULT_DATA.open(encoding="utf-8", newline="") as f:
            self.rows = list(csv.reader(f))

    def write(self, rows):
        with self.path.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(rows)
        return self.path

    def test_counts(self):
        pairs = score.load_pairs(score.DEFAULT_DATA)
        result = score.evaluate(pairs)
        self.assertEqual(len(pairs), 20)
        self.assertEqual([(r["correct"], r["passed"], r["abstain"]) for r in result.values()],
                         [(34, 17, 0), (36, 16, 0)])
        self.assertEqual([result[n]["by_pair"]["17"] for n in score.MODELS], [2, 1])
        self.assertEqual([result[n]["by_pair"]["18"] for n in score.MODELS], [0, 1])
        lines = score.report(pairs, result).splitlines()
        self.assertTrue(lines[-2].endswith("17、18、19、20"))
        self.assertEqual(lines[-1].split()[-1], "17")

    def test_order(self):
        flipped = [self.rows[0]] + self.rows[:0:-1]
        self.assertEqual(score.load_pairs(self.write(flipped)), score.load_pairs(score.DEFAULT_DATA))

    def test_partial(self):
        with self.assertRaisesRegex(ValueError, "17 组的 blue"):
            score.load_pairs(self.write(self.rows[:34] + self.rows[35:]))

    def test_whole_pair_missing(self):
        with self.assertRaisesRegex(ValueError, "缺少 2"):
            score.load_pairs(self.write(self.rows[:-2]))

    def test_duplicate(self):
        self.rows[2] = self.rows[1]
        with self.assertRaisesRegex(ValueError, "重复"):
            score.load_pairs(self.write(self.rows))

    def test_refusal(self):
        self.rows[1][-1] = "abstain"
        sc = score.evaluate(score.load_pairs(self.write(self.rows)))["new"]
        self.assertEqual((sc["correct"], sc["passed"], sc["abstain"]), (35, 15, 1))

    def test_edited_answer(self):
        self.rows[34][-1] = "blue"
        sc = score.evaluate(score.load_pairs(self.write(self.rows)))["new"]
        self.assertEqual((sc["correct"], sc["passed"]), (37, 17))

    def test_bad_schema(self):
        for line in (["01", "red", "", "red"], ["01", "green", "blue", "red"],
                     ["99", "blue", "red", "red"], ["01", "blue", "ok", "blue"],
                     ["01", "red", "red"], ["01", "red", "blue", "blue", "more"]):
            with self.subTest(line=line), self.assertRaises(ValueError):
                score.load_pairs(self.write([self.rows[0], line] + self.rows[2:]))
        with self.assertRaises(ValueError):
            score.load_pairs(self.write([self.rows[0][::-1]] + self.rows[1:]))

    def test_incomplete_never_prints_score(self):
        stream, err = io.StringIO(), io.StringIO()
        with redirect_stdout(stream), redirect_stderr(err):
            code = score.main([str(self.write(self.rows[:-1]))])
        self.assertEqual(code, 2)
        self.assertFalse(stream.getvalue())
        self.assertIn("暂停", err.getvalue())

    def test_expected_size(self):
        for n in (0, -1, 100001):
            with self.assertRaises(ValueError):
                score.load_pairs(score.DEFAULT_DATA, n)
        self.assertEqual(len(score.load_pairs(self.write(self.rows[:5]), 2)), 2)


if __name__ == "__main__":
    unittest.main()
