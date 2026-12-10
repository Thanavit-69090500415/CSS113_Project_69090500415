# -*- coding: utf-8 -*-
"""
ชุดทดสอบอัตโนมัติ CSS113 Graph Project
รัน:  python tests/run_tests.py          (หรือ python -m unittest discover -s tests -p "run_tests.py" -v)

โครงสร้าง
  1. TestCases      : กรณีทดสอบ 11 กรณี (case01-case11) ค่าคาดหวังคำนวณด้วยมือล่วงหน้า
  2. TestInvalid    : ไฟล์ข้อมูลผิดรูปแบบ 6 กรณี (invalid01-invalid06) ต้องถูกปฏิเสธพร้อมข้อความที่เหมาะสม
  3. TestCrossCheck : สุ่มกราฟ 300 กราฟ (seed คงที่) เทียบกับวิธีอิสระ
                        - Dijkstra  เทียบ Floyd-Warshall
                        - Prim / Kruskal เทียบการไล่ทุกชุดเส้นเชื่อม (brute force) และเทียบกันเอง
                        - DFS / BFS เทียบเซตจุดยอดที่ไปถึงได้
  4. TestCLI        : ตรวจคำสั่ง CLI/เมนู และทดสอบเปิดโปรแกรมจริงเทียบไฟล์ expected/
"""
import contextlib
import itertools
import io
import os
import random
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

import algorithms as alg                                     # noqa: E402
from graph_io import GraphFormatError, parse_graph_text, read_graph  # noqa: E402
import main as cli                                           # noqa: E402

DATA = os.path.join(HERE, "data")
MAIN = os.path.join(ROOT, "src", "main.py")
CLI_TIMEOUT_SECONDS = 30


def load(name):
    return read_graph(os.path.join(DATA, name))


def edge_set(edges):
    return {(u, v) for u, v, _ in edges}


# =====================================================================
class TestCases(unittest.TestCase):
    """กรณีทดสอบที่ 1-11 (ค่าคาดหวังคำนวณด้วยมือ ดูรายละเอียดใน tests/TEST_CASES.md)"""

    def test_case01_sample_from_assignment(self):
        g = load("case01_sample.txt")
        self.assertEqual((g.n, g.m), (5, 6))
        d = alg.dfs(g, 0)
        self.assertEqual(d.order, [0, 1, 2, 4, 3])
        self.assertEqual(d.tree_edges, [(0, 1, 2), (1, 2, 1), (2, 4, 3), (4, 3, 2)])
        self.assertEqual(d.unvisited, [])
        b = alg.bfs(g, 0)
        self.assertEqual(b.order, [0, 1, 2, 3, 4])
        self.assertEqual(b.tree_edges, [(0, 1, 2), (0, 2, 5), (1, 3, 4), (2, 4, 3)])
        self.assertEqual(len(d.tree_edges), 4)           # โจทย์: ต้องได้ต้นไม้ 4 เส้น
        p = alg.dijkstra(g, 0, 4)
        self.assertEqual((p.path, p.distance), ([0, 1, 2, 4], 6))   # โจทย์: 0->1->2->4 น้ำหนัก 6
        pr, kr = alg.prim(g, 0), alg.kruskal(g)
        self.assertEqual(pr.total, 8)                    # โจทย์: MST น้ำหนักรวม 8
        self.assertEqual(kr.total, 8)
        self.assertEqual(kr.edges, [(1, 2, 1), (0, 1, 2), (3, 4, 2), (2, 4, 3)])  # ตรงกับตัวอย่างในโจทย์
        self.assertEqual(edge_set(pr.edges), edge_set(kr.edges))

    def test_case02_single_vertex(self):
        g = load("case02_single_vertex.txt")
        self.assertEqual((g.n, g.m), (1, 0))
        self.assertEqual(alg.dfs(g, 0).order, [0])
        self.assertEqual(alg.bfs(g, 0).order, [0])
        p = alg.dijkstra(g, 0, 0)
        self.assertEqual((p.reachable, p.path, p.distance), (True, [0], 0))
        for r in (alg.prim(g, 0), alg.kruskal(g)):
            self.assertEqual((r.edges, r.total, r.spanning), ([], 0, True))

    def test_case03_disconnected(self):
        g = load("case03_disconnected.txt")
        self.assertEqual(alg.bfs(g, 0).order, [0, 1, 2])
        self.assertEqual(alg.bfs(g, 0).unvisited, [3, 4, 5])
        self.assertEqual(alg.dfs(g, 3).order, [3, 4, 5])
        self.assertFalse(alg.dijkstra(g, 0, 5).reachable)
        p = alg.dijkstra(g, 3, 5)
        self.assertEqual((p.path, p.distance), ([3, 4, 5], 9))
        k = alg.kruskal(g)
        self.assertEqual((k.total, k.components, k.spanning), (14, 2, False))
        pr = alg.prim(g, 0)
        self.assertEqual((pr.total, pr.unreached, pr.spanning), (5, [3, 4, 5], False))
        self.assertEqual(alg.prim(g, 3).total, 9)

    def test_case04_chain_tree(self):
        g = load("case04_chain_tree.txt")
        self.assertEqual(alg.dfs(g, 0).order, [0, 1, 2, 3, 4])
        self.assertEqual(alg.bfs(g, 0).order, [0, 1, 2, 3, 4])
        p = alg.dijkstra(g, 0, 4)
        self.assertEqual((p.path, p.distance), ([0, 1, 2, 3, 4], 9))
        pr, kr = alg.prim(g, 2), alg.kruskal(g)
        self.assertEqual((pr.total, kr.total), (9, 9))   # ต้นไม้อยู่แล้ว MST = ทุกเส้น
        self.assertEqual(kr.edges, [(1, 2, 1), (3, 4, 1), (0, 1, 3), (2, 3, 4)])

    def test_case05_equal_weights_tie(self):
        g = load("case05_equal_weights.txt")
        pr, kr = alg.prim(g, 0), alg.kruskal(g)
        self.assertEqual((pr.total, kr.total), (3, 3))   # MST ไม่ซ้ำกัน แต่น้ำหนักรวมต้องเท่ากัน
        self.assertEqual(kr.edges, [(0, 1, 1), (1, 2, 1), (2, 3, 1)])   # stable sort ตามลำดับในไฟล์
        p = alg.dijkstra(g, 0, 2)
        self.assertEqual((p.path, p.distance), ([0, 2], 1))

    def test_case06_complete_k4(self):
        g = load("case06_complete_k4.txt")
        kr = alg.kruskal(g)
        self.assertEqual(kr.edges, [(0, 1, 1), (1, 2, 2), (0, 3, 3)])
        self.assertEqual((kr.total, alg.prim(g, 3).total), (6, 6))
        p = alg.dijkstra(g, 3, 2)                        # เส้นตรง 7 แพ้เส้นอ้อม 3+1+2 = 6
        self.assertEqual((p.path, p.distance), ([3, 0, 1, 2], 6))
        self.assertEqual(alg.dfs(g, 0).order, [0, 1, 2, 3])
        self.assertEqual(alg.bfs(g, 0).tree_edges, [(0, 1, 1), (0, 2, 4), (0, 3, 3)])

    def test_case07_shortcut_many_edges_beats_direct(self):
        g = load("case07_shortcut.txt")
        p = alg.dijkstra(g, 0, 4)                        # 2+2+2+2 = 8 < เส้นตรง 10
        self.assertEqual((p.path, p.distance), ([0, 1, 2, 3, 4], 8))
        kr = alg.kruskal(g)
        self.assertEqual(kr.total, 8)
        self.assertNotIn((0, 4), edge_set(kr.edges))     # เส้นหนัก 10 ต้องไม่อยู่ใน MST

    def test_case08_zero_weight(self):
        g = load("case08_zero_weight.txt")
        p = alg.dijkstra(g, 0, 3)
        self.assertEqual((p.path, p.distance), ([0, 3], 1))
        kr = alg.kruskal(g)
        self.assertEqual(kr.edges, [(0, 1, 0), (1, 2, 0), (0, 3, 1)])
        self.assertEqual((kr.total, alg.prim(g, 2).total), (1, 1))

    def test_case09_negative_weight(self):
        g = load("case09_negative_weight.txt")
        with self.assertRaises(alg.NegativeWeightError):
            alg.dijkstra(g, 0, 2)
        kr = alg.kruskal(g)
        self.assertEqual((kr.edges, kr.total), ([(0, 1, -2), (1, 2, 3)], 1))
        self.assertEqual(alg.prim(g, 0).total, 1)

    def test_case10_float_weight(self):
        g = load("case10_float_weight.txt")
        p = alg.dijkstra(g, 0, 2)
        self.assertEqual((p.path, p.distance), ([0, 1, 2], 3.75))
        self.assertEqual((alg.kruskal(g).total, alg.prim(g, 1).total), (3.75, 3.75))

    def test_case11_no_edges(self):
        g = load("case11_no_edges.txt")
        self.assertEqual((g.n, g.m), (3, 0))
        d = alg.dfs(g, 0)
        self.assertEqual((d.order, d.unvisited), ([0], [1, 2]))
        self.assertFalse(alg.dijkstra(g, 0, 1).reachable)
        k = alg.kruskal(g)
        self.assertEqual((k.edges, k.total, k.components), ([], 0, 3))
        pr = alg.prim(g, 0)
        self.assertEqual((pr.total, pr.unreached), (0, [1, 2]))


# =====================================================================
class TestInvalid(unittest.TestCase):
    def check(self, filename, fragment):
        with self.assertRaises(GraphFormatError) as ctx:
            load(filename)
        self.assertIn(fragment, str(ctx.exception))

    def test_invalid01_self_loop(self):
        self.check("invalid01_self_loop.txt", "วนกลับจุดเดิม")

    def test_invalid02_duplicate_reverse_pair(self):
        self.check("invalid02_duplicate_reverse.txt", "เส้นเชื่อมซ้ำ")

    def test_invalid03_vertex_out_of_range(self):
        self.check("invalid03_vertex_out_of_range.txt", "นอกช่วง")

    def test_invalid04_missing_lines(self):
        self.check("invalid04_missing_lines.txt", "เพียง 2 บรรทัด")

    def test_invalid05_not_a_number(self):
        self.check("invalid05_not_number.txt", "จำนวนเต็ม")

    def test_invalid06_extra_lines(self):
        self.check("invalid06_extra_lines.txt", "เกินมา 1")

    def test_blank_lines_are_ignored(self):
        g = parse_graph_text("\n3 2\n\n0 1 1\n\n1 2 2\n\n")
        self.assertEqual((g.n, g.m), (3, 2))


_BAD_GRAPH_TEXTS = [
    ("empty_file", ""),
    ("blank_file", "   \n\n"),
    ("incomplete_header", "5"),
    ("zero_vertices", "0 0"),
    ("negative_edge_count", "3 -1"),
    ("incomplete_edge", "2 1\n0 1"),
    ("nan_weight", "2 1\n0 1 nan"),
    ("infinite_weight", "2 1\n0 1 inf"),
    ("underscored_weight", "2 1\n0 1 1_0"),
    ("nonnumeric_header", "a b"),
]


def _make_bad_graph_test(name, text):
    def test(self):
        with self.assertRaises(GraphFormatError, msg=repr(text)):
            parse_graph_text(text)
    test.__name__ = "test_rejects_" + name
    return test


for _name, _text in _BAD_GRAPH_TEXTS:
    setattr(TestInvalid, "test_rejects_" + _name, _make_bad_graph_test(_name, _text))


# =====================================================================
def random_connected_graph(rng, n, extra):
    """สุ่มกราฟเชื่อมโยง: สร้างต้นไม้สุ่มก่อน แล้วเติมเส้นเชื่อมเพิ่ม (ไม่ซ้ำ ไม่วนกลับ)"""
    pairs = {}
    for v in range(1, n):
        u = rng.randrange(v)
        pairs[(u, v)] = rng.randint(1, 9)
    all_pairs = [(a, b) for a in range(n) for b in range(a + 1, n) if (a, b) not in pairs]
    rng.shuffle(all_pairs)
    for key in all_pairs[:extra]:
        pairs[key] = rng.randint(1, 9)           # น้ำหนักช่วงแคบ ทำให้เกิดค่าซ้ำ (tie) บ่อย
    items = list(pairs.items())
    rng.shuffle(items)
    lines = [f"{n} {len(items)}"]
    for (a, b), w in items:
        if rng.random() < 0.5:
            a, b = b, a                          # สลับ u v เพื่อทดสอบว่าไม่ขึ้นกับทิศ
        lines.append(f"{a} {b} {w}")
    return parse_graph_text("\n".join(lines))


def floyd_warshall(g):
    INF = float("inf")
    d = [[INF] * g.n for _ in range(g.n)]
    for i in range(g.n):
        d[i][i] = 0
    for u, v, w in g.edges:
        d[u][v] = d[v][u] = min(d[u][v], w)
    for k in range(g.n):
        for i in range(g.n):
            for j in range(g.n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


def brute_force_mst_weight(g):
    """ไล่ทุกชุดเส้นเชื่อมขนาด n-1 ที่ไม่เกิดวงจร แล้วเลือกน้ำหนักรวมน้อยสุด"""
    best = None
    for combo in itertools.combinations(g.edges, g.n - 1):
        parent = list(range(g.n))

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        ok = True
        for u, v, _ in combo:
            ru, rv = find(u), find(v)
            if ru == rv:
                ok = False
                break
            parent[ru] = rv
        if ok:
            total = sum(w for _, _, w in combo)
            best = total if best is None else min(best, total)
    return best


def reachable_set(g, s):
    seen, frontier = {s}, [s]
    while frontier:
        nxt = []
        for u in frontier:
            for v, _ in g.adj[u]:
                if v not in seen:
                    seen.add(v)
                    nxt.append(v)
        frontier = nxt
    return seen


class TestCrossCheck(unittest.TestCase):
    def check_random_graph_batch(self, batch):
        rng = random.Random(113 + batch)          # seed คงที่ -> ผลทดสอบซ้ำได้ทุกครั้ง
        for offset in range(30):
            trial = batch * 30 + offset
            n = rng.randint(2, 7)
            max_extra = n * (n - 1) // 2 - (n - 1)
            g = random_connected_graph(rng, n, rng.randint(0, min(max_extra, 6)))
            tag = f"trial {trial}: {g}"

            # --- Dijkstra เทียบ Floyd-Warshall ทุกคู่ ---
            fw = floyd_warshall(g)
            for s in range(g.n):
                for t in range(g.n):
                    r = alg.dijkstra(g, s, t)
                    self.assertTrue(r.reachable, tag)
                    self.assertEqual(r.distance, fw[s][t], tag)
                    # เส้นทางต้องมีอยู่จริงและน้ำหนักรวมเท่าระยะทางที่รายงาน
                    wmap = {}
                    for u, v, w in g.edges:
                        wmap[(u, v)] = wmap[(v, u)] = w
                    self.assertEqual(r.path[0], s)
                    self.assertEqual(r.path[-1], t)
                    self.assertEqual(sum(wmap[(a, b)] for a, b in zip(r.path, r.path[1:])),
                                     r.distance, tag)

            # --- MST: Prim (ทุกจุดเริ่มต้น) = Kruskal = brute force ---
            best = brute_force_mst_weight(g)
            k = alg.kruskal(g)
            self.assertEqual(k.total, best, tag)
            self.assertEqual(len(k.edges), g.n - 1, tag)
            for s in range(g.n):
                p = alg.prim(g, s)
                self.assertEqual(p.total, best, tag)
                self.assertEqual(len(p.edges), g.n - 1, tag)
                self.assertTrue(p.spanning, tag)

            # --- DFS/BFS: เยี่ยมครบเท่ากับเซตที่ไปถึงได้ และต้นไม้มี n-1 เส้น ---
            for s in range(g.n):
                for r in (alg.dfs(g, s), alg.bfs(g, s)):
                    self.assertEqual(set(r.order), reachable_set(g, s), tag)
                    self.assertEqual(len(r.order), len(set(r.order)), tag)   # ไม่เยี่ยมซ้ำ
                    self.assertEqual(len(r.tree_edges), g.n - 1, tag)
                    self.assertEqual(r.unvisited, [], tag)

    def check_random_disconnected_batch(self, batch):
        """Kruskal ต้องให้ป่าครอบคลุม และ DFS/BFS ต้องไปถึงจุดยอดชุดเดียวกัน"""
        rng = random.Random(7 + batch)
        for _ in range(50):
            n = rng.randint(2, 8)
            pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
            rng.shuffle(pairs)
            chosen = pairs[:rng.randint(0, len(pairs) // 2)]
            text = "\n".join([f"{n} {len(chosen)}"] + [f"{a} {b} {rng.randint(1, 5)}" for a, b in chosen])
            g = parse_graph_text(text)
            comps, left = 0, set(range(n))
            while left:
                comps += 1
                left -= reachable_set(g, min(left))
            k = alg.kruskal(g)
            self.assertEqual(k.components, comps)
            self.assertEqual(len(k.edges), n - comps)
            for s in range(n):
                self.assertEqual(set(alg.dfs(g, s).order), set(alg.bfs(g, s).order))


def _make_connected_graph_test(batch):
    def test(self):
        self.check_random_graph_batch(batch)
    test.__name__ = f"test_random_graphs_{batch + 1:02d}"
    return test


def _make_disconnected_graph_test(batch):
    def test(self):
        self.check_random_disconnected_batch(batch)
    test.__name__ = f"test_random_disconnected_graphs_{batch + 1:02d}"
    return test


for _batch in range(10):
    setattr(TestCrossCheck, f"test_random_graphs_{_batch + 1:02d}",
            _make_connected_graph_test(_batch))
for _batch in range(2):
    setattr(TestCrossCheck, f"test_random_disconnected_graphs_{_batch + 1:02d}",
            _make_disconnected_graph_test(_batch))


# =====================================================================
class TestCLI(unittest.TestCase):
    def run_cli(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            result = cli.main(list(args))
        return SimpleNamespace(returncode=result, stdout=stdout.getvalue(), stderr=stderr.getvalue())

    def test_dfs_cli(self):
        r = self.run_cli(os.path.join(DATA, "case01_sample.txt"), "--algo", "dfs", "--start", "0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("DFS (Depth-First Search)", r.stdout)

    def test_bfs_cli(self):
        r = self.run_cli(os.path.join(DATA, "case01_sample.txt"), "--algo", "bfs", "--start", "0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("BFS (Breadth-First Search)", r.stdout)

    def test_dfs_bfs_cli(self):
        r = self.run_cli(os.path.join(DATA, "case01_sample.txt"), "--algo", "dfs-bfs", "--start", "0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("DFS (Depth-First Search)", r.stdout)
        self.assertIn("BFS (Breadth-First Search)", r.stdout)

    def test_all_cli(self):
        r = self.run_cli(os.path.join(DATA, "case01_sample.txt"), "--algo", "all",
                         "--start", "0", "--target", "4")
        self.assertEqual(r.returncode, 0, r.stderr)
        for output in ("DFS (Depth-First Search)", "BFS (Breadth-First Search)", "Dijkstra",
                       "Prim (MST)", "Kruskal (MST)"):
            self.assertIn(output, r.stdout)

    def test_golden_output_sample_all(self):
        r = subprocess.run([sys.executable, MAIN, os.path.join(DATA, "case01_sample.txt"),
                            "--algo", "all", "--start", "0", "--target", "4"],
                           capture_output=True, text=True, encoding="utf-8", cwd=ROOT,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"),
                           timeout=CLI_TIMEOUT_SECONDS)
        with open(os.path.join(HERE, "expected", "case01_all.txt"), encoding="utf-8") as f:
            expected = f.read()
        self.assertEqual(r.returncode, 0, r.stderr)
        # บรรทัดแรกมีชื่อไฟล์ (พาธต่างกันตามเครื่อง) จึงเทียบตั้งแต่บรรทัดที่ 2
        self.assertEqual(r.stdout.split("\n", 1)[1], expected.split("\n", 1)[1])

    def test_dijkstra_cli(self):
        r = self.run_cli(os.path.join(DATA, "case01_sample.txt"), "--algo", "dijkstra",
                         "--source", "0", "--target", "4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("เส้นทาง : 0 -> 1 -> 2 -> 4", r.stdout)
        self.assertIn("น้ำหนักรวมที่น้อยที่สุด : 6", r.stdout)

    def test_prim_cli(self):
        r = self.run_cli(os.path.join(DATA, "case06_complete_k4.txt"),
                         "--algo", "prim", "--start", "0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("น้ำหนักรวม : 6", r.stdout)

    def test_kruskal_cli(self):
        r = self.run_cli(os.path.join(DATA, "case06_complete_k4.txt"), "--algo", "kruskal")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("น้ำหนักรวม : 6", r.stdout)

    def test_mst_cli_prim_kruskal_agree(self):
        f = os.path.join(DATA, "case06_complete_k4.txt")
        a = self.run_cli(f, "--algo", "prim", "--start", "0").stdout
        b = self.run_cli(f, "--algo", "kruskal").stdout
        self.assertIn("น้ำหนักรวม : 6", a)
        self.assertIn("น้ำหนักรวม : 6", b)

    def test_invalid_graph_error_exit_code_1(self):
        bad = self.run_cli(os.path.join(DATA, "invalid01_self_loop.txt"), "--algo", "kruskal")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("ข้อผิดพลาด", bad.stderr)

    def test_missing_file_error_exit_code_1(self):
        missing = self.run_cli(os.path.join(DATA, "no_such_file.txt"), "--algo", "kruskal")
        self.assertEqual(missing.returncode, 1)

    def test_out_of_range_vertex_error_exit_code_1(self):
        out_range = self.run_cli(os.path.join(DATA, "case01_sample.txt"), "--algo", "bfs", "--start", "9")
        self.assertEqual(out_range.returncode, 1)

    def test_missing_start_error_exit_code_1(self):
        no_start = self.run_cli(os.path.join(DATA, "case01_sample.txt"), "--algo", "dfs")
        self.assertEqual(no_start.returncode, 1)

    def test_negative_weight_dijkstra_error_exit_code_1(self):
        neg = self.run_cli(os.path.join(DATA, "case09_negative_weight.txt"), "--algo", "dijkstra",
                           "--source", "0", "--target", "2")
        self.assertEqual(neg.returncode, 1)

    def test_menu_mode(self):
        inputs = iter(["1", "0", "2", "0", "4", "3", "0", "4", "5", "0", "4", "0"])
        with patch("builtins.input", side_effect=lambda _prompt="": next(inputs)):
            r = self.run_cli(os.path.join(DATA, "case01_sample.txt"))
        self.assertEqual(r.returncode, 0)
        self.assertIn("DFS (Depth-First Search)", r.stdout)
        self.assertIn("BFS (Breadth-First Search)", r.stdout)
        self.assertIn("น้ำหนักรวมที่น้อยที่สุด : 6", r.stdout)
        self.assertIn("Prim (MST)", r.stdout)
        self.assertIn("Kruskal (MST)", r.stdout)
        self.assertIn("น้ำหนักรวม : 8", r.stdout)

    def test_menu_exit(self):
        with patch("builtins.input", return_value="0"):
            r = self.run_cli(os.path.join(DATA, "case01_sample.txt"))
        self.assertEqual(r.returncode, 0)
        self.assertIn("0) ออกจากโปรแกรม", r.stdout)
        self.assertNotIn("DFS (Depth-First Search)", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
