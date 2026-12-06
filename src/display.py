# -*- coding: utf-8 -*-
"""
ส่วนที่ 3: แสดงผล (Output)
----------------------------------------------------------------
รับผลลัพธ์จาก algorithms.py แล้วจัดรูปแบบเป็นข้อความ (ไม่คำนวณกราฟในส่วนนี้)
ฟังก์ชันทั้งหมดคืนค่าเป็น str เพื่อให้นำไปทดสอบเทียบผลได้ง่าย
"""

LINE = "=" * 60


def fmt_w(w):
    """จัดรูปน้ำหนัก: 6.0 -> '6', 3.75 -> '3.75' (กันเศษทศนิยมจากการบวก float)"""
    if isinstance(w, float):
        r = round(w, 10)
        if r == int(r):
            return str(int(r))
        return format(r, ".10g")
    return str(w)


def _header(title):
    return f"{LINE}\n {title}\n{LINE}"


def graph_summary(graph, path=None):
    head = f"กราฟ: N = {graph.n} จุดยอด, M = {graph.m} เส้นเชื่อม"
    return head if path is None else f"{head}  (ไฟล์: {path})"


def format_traversal(res):
    out = [_header(f"{res.name} เริ่มที่จุดยอด {res.start}"),
           "ลำดับการเยี่ยมชม : " + " -> ".join(map(str, res.order)),
           f"เส้นเชื่อมของต้นไม้จากการค้นหา ({len(res.tree_edges)} เส้น):"]
    for u, v, w in res.tree_edges:
        out.append(f"  ({u}, {v})  น้ำหนัก {fmt_w(w)}")
    if not res.tree_edges:
        out.append("  (ไม่มี)")
    out.append(f"เยี่ยมชมได้ {len(res.order)} จุดยอด")
    if res.unvisited:
        out.append("ไปไม่ถึง (กราฟไม่เชื่อมโยงจากจุดเริ่มต้น): " +
                   ", ".join(map(str, res.unvisited)))
    return "\n".join(out)


def format_path(res):
    out = [_header(f"Dijkstra จากจุดยอด {res.source} ไป {res.target}")]
    if not res.reachable:
        out.append(f"ไม่มีเส้นทางจาก {res.source} ไป {res.target} (อยู่คนละส่วนของกราฟ)")
    else:
        out.append("เส้นทาง : " + " -> ".join(map(str, res.path)))
        out.append(f"น้ำหนักรวมที่น้อยที่สุด : {fmt_w(res.distance)}")
    return "\n".join(out)


def format_mst(res):
    title = f"{res.name} (MST)"
    if res.start is not None:
        title += f" เริ่มที่จุดยอด {res.start}"
    out = [_header(title), f"เส้นเชื่อมของ MST ({len(res.edges)} เส้น):"]
    for u, v, w in res.edges:
        out.append(f"  ({u}, {v})  น้ำหนัก {fmt_w(w)}")
    if not res.edges:
        out.append("  (ไม่มี)")
    out.append(f"น้ำหนักรวม : {fmt_w(res.total)}")
    if not res.spanning:
        if res.start is not None:
            out.append("คำเตือน: กราฟไม่เชื่อมโยง ได้เพียงต้นไม้ของส่วนที่เชื่อมกับจุดเริ่มต้น "
                       "ไปไม่ถึงจุดยอด: " + ", ".join(map(str, res.unreached)))
        else:
            out.append(f"คำเตือน: กราฟไม่เชื่อมโยง ได้ป่าแผ่ทั่ว (minimum spanning forest) "
                       f"จำนวน {res.components} ต้นไม้")
    return "\n".join(out)
