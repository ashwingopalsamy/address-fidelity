"""Unit tests for the inferential helpers in paper_data.py. Run: python3 -I scripts/test_paper_stats.py

The helpers are pure functions defined inside the (side-effecting) report script, so they are extracted from
its source and exec'd here rather than importing the module (importing would regenerate paper/generated/).
"""
import ast, math, pathlib, random, collections, bisect, statistics, unittest

SRC = (pathlib.Path(__file__).resolve().parent / "paper_data.py").read_text()
TREE = ast.parse(SRC)
WANT = {"wilson", "holm", "auroc", "fleiss_kappa", "cluster_perm_p", "_pct_ci", "dersimonian_laird", "t_ppf975"}
ns = {"math": math, "random": random, "collections": collections, "bisect": bisect, "statistics": statistics,
      "SEED": 20261202, "B": 2000, "PERM_REPS": 20000}
try:
    import numpy
    ns["np"] = numpy
except ImportError:
    ns["np"] = None
for node in TREE.body:
    if isinstance(node, ast.FunctionDef) and node.name in WANT:
        exec(compile(ast.Module([node], []), "paper_data.py", "exec"), ns)
holm, auroc, fleiss_kappa, wilson, cluster_perm_p, dersimonian_laird = (ns[k] for k in (
    "holm", "auroc", "fleiss_kappa", "wilson", "cluster_perm_p", "dersimonian_laird"))


class T(unittest.TestCase):
    def test_holm(self):
        a = holm([0.01, 0.04, 0.03, 0.005])   # classic: sorted 0.005,0.01,0.03,0.04 -> x4,x3,x2,x1, then running max
        for x, y in zip(a, [0.03, 0.06, 0.06, 0.02]):
            self.assertAlmostEqual(x, y)
        self.assertEqual(holm([0.6, 0.9]), [1.0, 1.0])          # capped at 1
        self.assertAlmostEqual(holm([0.001, 0.02])[1], 0.02)      # monotone: max(prev, (m-k)p)
        self.assertEqual(holm([]), [])

    def test_auroc_ties(self):
        self.assertEqual(auroc([3, 4], [1, 2]), 1.0)
        self.assertEqual(auroc([1, 2], [3, 4]), 0.0)
        self.assertEqual(auroc([1, 1], [1, 1]), 0.5)
        # pos {1,2}, neg {1,3}: pairs 1v1 tie .5, 1v3 0, 2v1 1, 2v3 0 -> 1.5/4
        self.assertAlmostEqual(auroc([1, 2], [1, 3]), 0.375)
        self.assertTrue(math.isnan(auroc([], [1])))

    def test_fleiss_textbook(self):  # Fleiss (1971) / Wikipedia worked example: kappa = 0.210
        t = [[0, 0, 0, 0, 14], [0, 2, 6, 4, 2], [0, 0, 3, 5, 6], [0, 3, 9, 2, 0], [2, 2, 8, 1, 1],
             [7, 7, 0, 0, 0], [3, 2, 6, 3, 0], [2, 5, 3, 2, 2], [6, 5, 2, 1, 0], [0, 2, 2, 3, 7]]
        self.assertAlmostEqual(fleiss_kappa(t), 0.210, places=3)
        self.assertEqual(fleiss_kappa([[3, 0], [3, 0]]), None)    # one category only: undefined
        self.assertAlmostEqual(fleiss_kappa([[3, 0], [0, 3]]), 1.0)

    def test_wilson(self):
        p, lo, hi = wilson(8, 10)
        self.assertAlmostEqual(p, 0.8)
        self.assertAlmostEqual(lo, 0.4902, places=3); self.assertAlmostEqual(hi, 0.9433, places=3)
        self.assertEqual(wilson(0, 0), (0.0, 0.0, 0.0))
        self.assertEqual(wilson(10, 10)[2], 1.0)

    def test_perm(self):
        ids = list(range(40))
        cl = lambda i: i // 2                                       # 20 clusters
        p_big = cluster_perm_p(ids, lambda i: 1.0, cl, reps=4000)   # every difference +1: p ~ 2/2^20
        self.assertLess(p_big, 0.01)
        self.assertEqual(cluster_perm_p(ids, lambda i: 0.0, cl, reps=1000), 1.0)
        d = [1, -1, 1, -1] * 5 + [1, 1, -1, -1] * 5                 # cancels inside every cluster pair
        self.assertEqual(cluster_perm_p(ids, lambda i: d[i], cl, reps=1000), 1.0)
        # two clusters of +1 and -1: the permutation distribution of |sum| is {0 or 2}; observed 0 -> p = 1
        self.assertEqual(cluster_perm_p([0, 1], lambda i: [1, -1][i], lambda i: i, reps=500), 1.0)
        # two equal-sign clusters: |obs| is the max, hit by half the sign patterns -> p ~ 0.5
        p2 = cluster_perm_p([0, 1], lambda i: 1.0, lambda i: i, reps=4000)
        self.assertAlmostEqual(p2, 0.5, delta=0.05)
        self.assertEqual(cluster_perm_p(ids, lambda i: 0.3, cl, reps=300), cluster_perm_p(ids, lambda i: 0.3, cl, reps=300))

    def test_dl(self):
        r = dersimonian_laird([0.2, 0.2, 0.2], [0.05, 0.05, 0.05])   # homogeneous
        self.assertAlmostEqual(r["mu"], 0.2); self.assertEqual(r["isq"], 0.0); self.assertEqual(r["tau"], 0.0)
        r = dersimonian_laird([0.0, 0.5, 0.25], [0.01, 0.01, 0.01])   # heterogeneous
        self.assertGreater(r["isq"], 0.9); self.assertLess(r["lo"], r["mu"]); self.assertGreater(r["hi"], r["mu"])
        # the prediction interval is wider than the Hartung-Knapp interval, which is wider than DL here
        self.assertLess(r["pilo"], r["hklo"]); self.assertGreater(r["pihi"], r["hkhi"])


if __name__ == "__main__":
    unittest.main()
