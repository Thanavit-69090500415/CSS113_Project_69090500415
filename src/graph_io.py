# -*- coding: utf-8 -*-
"""
ส่วนที่ 1: รับข้อมูล (Input)
----------------------------------------------------------------
หน้าที่: อ่านไฟล์ข้อความ -> ตรวจความถูกต้อง -> สร้างโครงสร้างกราฟ (Graph)

รูปแบบไฟล์ (จุดยอดนับจาก 0 ถึง N-1):
    N M
    u1 v1 w1
    ...
    uM vM wM

กฎที่ตรวจ (ตามโจทย์ CSS113):
  * กราฟไม่มีทิศทาง มีน้ำหนักบนเส้นเชื่อม
  * ห้ามมีเส้นเชื่อมวนกลับจุดเดิม (u == v)
  * ห้ามมีเส้นเชื่อมซ้ำ โดยคู่ (u, v) และ (v, u) นับเป็นคู่เดียวกัน
"""
import math
from dataclasses import dataclass


class GraphFormatError(ValueError):
    """ข้อมูลกราฟในไฟล์ไม่ถูกต้องตามรูปแบบที่กำหนด"""


@dataclass
class Graph:
    n: int            # จำนวนจุดยอด (0 .. n-1)
    edges: list       # รายการเส้นเชื่อม [(u, v, w)] ตามลำดับในไฟล์
    adj: list         # adjacency list: adj[u] = [(v, w), ...] เรียง v น้อย -> มาก

    @property
    def m(self):
        return len(self.edges)


def _to_int(token, what, line_no):
    if "_" in token:                       # int("1_0") ใน Python ยอมรับ จึงกันไว้
        raise GraphFormatError(f"บรรทัดที่ {line_no}: {what} ต้องเป็นจำนวนเต็ม (พบ '{token}')")
    try:
        return int(token)
    except ValueError:
        raise GraphFormatError(
            f"บรรทัดที่ {line_no}: {what} ต้องเป็นจำนวนเต็ม (พบ '{token}')") from None


def _to_weight(token, line_no):
    """น้ำหนักเป็นจำนวนเต็มหรือทศนิยมก็ได้ (ไม่รับ nan/inf)"""
    if "_" not in token:
        try:
            return int(token)
        except ValueError:
            pass
        try:
            w = float(token)
            if math.isfinite(w):
                return w
        except ValueError:
            pass
    raise GraphFormatError(f"บรรทัดที่ {line_no}: น้ำหนักต้องเป็นตัวเลข (พบ '{token}')")


def parse_graph_text(text):
    """แปลงข้อความทั้งไฟล์เป็น Graph (ข้ามบรรทัดว่าง)"""
    rows = [(i, ln.split()) for i, ln in enumerate(text.splitlines(), start=1) if ln.strip()]
    if not rows:
        raise GraphFormatError("ไฟล์ว่าง: ต้องมีบรรทัดแรกเป็น 'N M'")

    # --- บรรทัดหัว: N M ---
    line_no, toks = rows[0]
    if len(toks) != 2:
        raise GraphFormatError(f"บรรทัดที่ {line_no}: บรรทัดแรกต้องมี 2 ค่า คือ 'N M'")
    n = _to_int(toks[0], "N (จำนวนจุดยอด)", line_no)
    m = _to_int(toks[1], "M (จำนวนเส้นเชื่อม)", line_no)
    if n < 1:
        raise GraphFormatError("N ต้องมีค่าอย่างน้อย 1")
    if m < 0:
        raise GraphFormatError("M ต้องไม่ติดลบ")

    body = rows[1:]
    if len(body) < m:
        raise GraphFormatError(f"ระบุ M = {m} แต่มีบรรทัดเส้นเชื่อมเพียง {len(body)} บรรทัด")
    if len(body) > m:
        raise GraphFormatError(
            f"ระบุ M = {m} แต่มีบรรทัดเส้นเชื่อม {len(body)} บรรทัด (เกินมา {len(body) - m})")

    # --- เส้นเชื่อมทีละบรรทัด ---
    edges, seen = [], set()
    for line_no, toks in body:
        if len(toks) != 3:
            raise GraphFormatError(f"บรรทัดที่ {line_no}: ต้องมี 3 ค่า คือ 'u v w'")
        u = _to_int(toks[0], "u", line_no)
        v = _to_int(toks[1], "v", line_no)
        w = _to_weight(toks[2], line_no)
        if not (0 <= u < n and 0 <= v < n):
            raise GraphFormatError(
                f"บรรทัดที่ {line_no}: จุดยอด {u} หรือ {v} อยู่นอกช่วง 0..{n - 1}")
        if u == v:
            raise GraphFormatError(f"บรรทัดที่ {line_no}: ห้ามมีเส้นเชื่อมวนกลับจุดเดิม ({u} {v})")
        key = (min(u, v), max(u, v))
        if key in seen:
            raise GraphFormatError(
                f"บรรทัดที่ {line_no}: เส้นเชื่อมซ้ำระหว่างจุดยอด {key[0]} และ {key[1]} "
                f"(คู่ u v และ v u นับเป็นคู่เดียวกัน)")
        seen.add(key)
        edges.append((u, v, w))

    # --- สร้าง adjacency list (เรียงเพื่อนบ้านตามเลขจุดยอด เพื่อให้ผลลัพธ์แน่นอนทุกครั้ง) ---
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    for lst in adj:
        lst.sort(key=lambda item: item[0])
    return Graph(n=n, edges=edges, adj=adj)


def read_graph(path):
    """อ่านไฟล์กราฟ (UTF-8, รองรับ BOM)"""
    with open(path, "r", encoding="utf-8-sig") as f:
        return parse_graph_text(f.read())
