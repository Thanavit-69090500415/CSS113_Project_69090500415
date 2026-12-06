# -*- coding: utf-8 -*-
"""
CSS113 Graph Project - โปรแกรมบรรทัดคำสั่ง
รันได้ 2 แบบ:
  1) อาร์กิวเมนต์:  python src/main.py <ไฟล์กราฟ> --algo <ชื่อ> [--start S] [--source A --target B]
  2) เมนู:           python src/main.py [<ไฟล์กราฟ>]      (ไม่ใส่ --algo จะเข้าเมนูโต้ตอบ)

โปรแกรมตรวจเองว่ามีส่วนไหนพร้อมใช้งานบ้าง:
  * ตอนนี้มี DFS / BFS (algorithms.py)  -> ใช้ --algo dfs, bfs, dfs-bfs ได้
  * เมื่อเพื่อนเพิ่ม dijkstra / prim / kruskal ใน algorithms.py และเพิ่ม display.py
    ตัวเลือกและเมนูของอัลกอริทึมเหล่านั้นจะเปิดให้ใช้เองอัตโนมัติ (ไม่ต้องแก้ main.py)
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import algorithms as alg          # noqa: E402  (ส่วนประมวลผล)
from graph_io import GraphFormatError, read_graph  # noqa: E402  (ส่วนรับข้อมูล)

try:
    import display as out         # ส่วนแสดงผล (เพื่อนเป็นผู้เขียน)
except ModuleNotFoundError as _e:
    if _e.name != "display":      # ถ้าพังเพราะโมดูลอื่นใน display.py ต้องแจ้งตามจริง
        raise
    out = None                    # ยังไม่มี display.py -> ใช้ตัวจัดรูปแบบสำรองด้านล่าง

# อัลกอริทึมที่ใช้ได้จริงตอนนี้ (Dijkstra/Prim/Kruskal ต้องมีทั้งฟังก์ชันและ display.py)
_EXTRA = [a for a in ("dijkstra", "prim", "kruskal") if out is not None and hasattr(alg, a)]
ALGOS = ["dfs", "bfs", "dfs-bfs"] + _EXTRA + (["all"] if len(_EXTRA) == 3 else [])


class UsageError(ValueError):
    """ผู้ใช้ระบุอาร์กิวเมนต์ไม่ครบหรือไม่ถูกต้อง"""


# ------------- ตัวจัดรูปแบบสำรอง (ใช้เมื่อยังไม่มี display.py; ข้อความเหมือน display.py) -------------
def _fmt_w(w):
    if isinstance(w, float):
        r = round(w, 10)
        if r == int(r):
            return str(int(r))
        return format(r, ".10g")
    return str(w)


def _graph_summary(graph, path=None):
    head = f"กราฟ: N = {graph.n} จุดยอด, M = {graph.m} เส้นเชื่อม"
    return head if path is None else f"{head}  (ไฟล์: {path})"


def _format_traversal(res):
    line = "=" * 60
    lines = [f"{line}\n {res.name} เริ่มที่จุดยอด {res.start}\n{line}",
             "ลำดับการเยี่ยมชม : " + " -> ".join(map(str, res.order)),
             f"เส้นเชื่อมของต้นไม้จากการค้นหา ({len(res.tree_edges)} เส้น):"]
    for u, v, w in res.tree_edges:
        lines.append(f"  ({u}, {v})  น้ำหนัก {_fmt_w(w)}")
    if not res.tree_edges:
        lines.append("  (ไม่มี)")
    lines.append(f"เยี่ยมชมได้ {len(res.order)} จุดยอด")
    if res.unvisited:
        lines.append("ไปไม่ถึง (กราฟไม่เชื่อมโยงจากจุดเริ่มต้น): " +
                     ", ".join(map(str, res.unvisited)))
    return "\n".join(lines)


graph_summary = out.graph_summary if out else _graph_summary
format_traversal = out.format_traversal if out else _format_traversal


# ----------------------------- ส่วนเชื่อม ประมวลผล -> แสดงผล -----------------------------
def _check_vertex(graph, v, name):
    if v is None:
        raise UsageError(f"ต้องระบุ {name}")
    if not (0 <= v < graph.n):
        raise UsageError(f"{name} = {v} อยู่นอกช่วงจุดยอด 0..{graph.n - 1}")


def run_algorithm(graph, algo, start=None, source=None, target=None):
    """รันอัลกอริทึมตามชื่อ แล้วคืนข้อความผลลัพธ์ (ส่วนเชื่อม ประมวลผล -> แสดงผล)"""
    if algo not in ALGOS:
        raise UsageError(f"ยังไม่มีอัลกอริทึม '{algo}' ในโปรแกรมนี้ (ใช้ได้: {', '.join(ALGOS)})")
    parts = []
    if algo in ("dfs", "bfs", "dfs-bfs", "prim", "all"):
        _check_vertex(graph, start, "จุดยอดเริ่มต้น (--start)")
    if algo in ("dijkstra", "all"):
        if algo == "all" and source is None:
            source = start                          # โหมด all: ถ้าไม่ระบุ source ใช้จุดเริ่มต้นเดียวกัน
        _check_vertex(graph, source, "ต้นทาง (--source)")
        _check_vertex(graph, target, "ปลายทาง (--target)")

    if algo in ("dfs", "dfs-bfs", "all"):
        parts.append(format_traversal(alg.dfs(graph, start)))
    if algo in ("bfs", "dfs-bfs", "all"):
        parts.append(format_traversal(alg.bfs(graph, start)))
    if algo in ("dijkstra", "all"):
        try:
            parts.append(out.format_path(alg.dijkstra(graph, source, target)))
        except alg.NegativeWeightError as e:
            if algo == "dijkstra":
                raise                               # รัน Dijkstra อย่างเดียว -> แจ้งข้อผิดพลาด
            parts.append(f"Dijkstra: ข้ามการทำงาน ({e})")   # โหมด all -> รันอัลกอริทึมอื่นต่อ
    if algo in ("prim", "all"):
        parts.append(out.format_mst(alg.prim(graph, start)))
    if algo in ("kruskal", "all"):
        parts.append(out.format_mst(alg.kruskal(graph)))
    return "\n\n".join(parts)


# ----------------------------- โหมดเมนู -----------------------------
def _ask_vertex(graph, prompt):
    while True:
        raw = input(prompt).strip()
        try:
            v = int(raw)
        except ValueError:
            print("  กรุณากรอกจำนวนเต็ม")
            continue
        if 0 <= v < graph.n:
            return v
        print(f"  จุดยอดต้องอยู่ในช่วง 0..{graph.n - 1}")


# (หมายเลขเมนู, ข้อความ, อัลกอริทึมที่ต้องพร้อมใช้งาน) -- แสดงเฉพาะรายการที่พร้อมใช้
MENU_ITEMS = [
    ("1", "DFS และ BFS", "dfs-bfs"),
    ("2", "Dijkstra (เส้นทางสั้นที่สุด)", "dijkstra"),
    ("3", "Prim (MST)", "prim"),
    ("4", "Kruskal (MST)", "kruskal"),
    ("5", "รันทุกอัลกอริทึม", "all"),
]


def _menu_text():
    rows = [f" {k}) {label}" for k, label, algo in MENU_ITEMS if algo in ALGOS]
    return "\n".join(["", "-------------------- เมนู --------------------", *rows,
                      " 0) ออกจากโปรแกรม", "-" * 47])


def menu_loop(graph):
    available = {k for k, _, algo in MENU_ITEMS if algo in ALGOS}
    while True:
        print(_menu_text())
        choice = input("เลือกเมนู: ").strip()
        try:
            if choice == "0":
                return
            elif choice not in available:
                print("  ไม่มีเมนูนี้ กรุณาเลือกหมายเลขที่แสดงในเมนู")
            elif choice == "1":
                s = _ask_vertex(graph, "จุดยอดเริ่มต้น: ")
                print(run_algorithm(graph, "dfs-bfs", start=s))
            elif choice == "2":
                a = _ask_vertex(graph, "จุดยอดต้นทาง: ")
                b = _ask_vertex(graph, "จุดยอดปลายทาง: ")
                print(run_algorithm(graph, "dijkstra", source=a, target=b))
            elif choice == "3":
                s = _ask_vertex(graph, "จุดยอดเริ่มต้น: ")
                print(run_algorithm(graph, "prim", start=s))
            elif choice == "4":
                print(run_algorithm(graph, "kruskal"))
            elif choice == "5":
                s = _ask_vertex(graph, "จุดยอดเริ่มต้น (DFS/BFS/Prim และต้นทางของ Dijkstra): ")
                t = _ask_vertex(graph, "จุดยอดปลายทางของ Dijkstra: ")
                print(run_algorithm(graph, "all", start=s, source=s, target=t))
        except alg.NegativeWeightError as e:
            print(f"ข้อผิดพลาด: {e}")


# ----------------------------- main -----------------------------
def build_parser():
    p = argparse.ArgumentParser(
        description="CSS113 Graph Project: DFS, BFS, Dijkstra, Prim, Kruskal บนกราฟไม่มีทิศทางถ่วงน้ำหนัก")
    p.add_argument("file", nargs="?", help="ไฟล์กราฟ (ถ้าไม่ระบุ โปรแกรมจะถามในโหมดเมนู)")
    p.add_argument("--algo", "-a", choices=ALGOS,
                   help="อัลกอริทึม (ไม่ระบุ = เข้าเมนู). dfs-bfs = ทำทั้งสองวิธี, all = ทุกอัลกอริทึม")
    p.add_argument("--start", "-s", type=int, help="จุดยอดเริ่มต้น (DFS, BFS, Prim)")
    p.add_argument("--source", type=int, help="ต้นทางของ Dijkstra")
    p.add_argument("--target", type=int, help="ปลายทางของ Dijkstra")
    return p


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")   # กันภาษาไทยเพี้ยนบน Windows
    args = build_parser().parse_args(argv)
    try:
        path = args.file
        if path is None:
            path = input("ชื่อไฟล์กราฟ: ").strip()
        graph = read_graph(path)
        print(graph_summary(graph, path))
        if args.algo is None:
            menu_loop(graph)
        else:
            print()
            print(run_algorithm(graph, args.algo, args.start, args.source, args.target))
        return 0
    except (GraphFormatError, UsageError, alg.NegativeWeightError) as e:
        print(f"ข้อผิดพลาด: {e}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"ข้อผิดพลาด: เปิดไฟล์ไม่ได้ ({e})", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nออกจากโปรแกรม")
        return 0


if __name__ == "__main__":
    sys.exit(main())
