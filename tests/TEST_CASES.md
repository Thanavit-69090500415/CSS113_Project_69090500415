# ตารางกรณีทดสอบ (Test Cases)

รันทั้งหมดด้วย `python tests/run_tests.py` (26 การทดสอบ) — ค่าคาดหวังทุกตัวคำนวณด้วยมือก่อนเขียนโค้ดทดสอบ

| # | ไฟล์ข้อมูลนำเข้า | จุดประสงค์ | อัลกอริทึมที่ทดสอบ | ผลที่คาดหวัง |
|---|---|---|---|---|
| 1 | case01_sample.txt | ตัวอย่างจากโจทย์ (N=5, M=6) | DFS, BFS, Dijkstra 0→4, Prim, Kruskal | DFS: 0,1,2,4,3 (4 เส้น); BFS: 0,1,2,3,4 (4 เส้น); Dijkstra: 0→1→2→4 น้ำหนัก 6; Prim = Kruskal = 8; Kruskal เลือก (1,2),(0,1),(3,4),(2,4) |
| 2 | case02_single_vertex.txt | กรณีขอบ: จุดยอดเดียว ไม่มีเส้นเชื่อม | ทั้ง 5 | DFS/BFS เยี่ยม [0]; Dijkstra 0→0 น้ำหนัก 0; MST ไม่มีเส้น น้ำหนัก 0 |
| 3 | case03_disconnected.txt | กราฟไม่เชื่อมโยง 2 ส่วน {0,1,2} {3,4,5} | BFS, DFS, Dijkstra, Prim, Kruskal | BFS จาก 0 ไม่ถึง 3,4,5; Dijkstra 0→5 ไม่มีเส้นทาง, 3→5 = 9; Kruskal ได้ป่า 2 ต้น น้ำหนัก 14; Prim จาก 0 น้ำหนัก 5 |
| 4 | case04_chain_tree.txt | กราฟที่เป็นต้นไม้อยู่แล้ว (โซ่ 5 จุด) | ทั้ง 5 | DFS = BFS = 0,1,2,3,4; Dijkstra 0→4 = 9; MST = ทุกเส้น น้ำหนัก 9 |
| 5 | case05_equal_weights.txt | น้ำหนักเท่ากันทุกเส้น (ทดสอบ tie-break) | Prim, Kruskal, Dijkstra | MST น้ำหนัก 3 ทั้งสองวิธี (ชุดเส้นเชื่อมอาจต่างกันได้); Kruskal = (0,1),(1,2),(2,3); Dijkstra 0→2 ไปตรง น้ำหนัก 1 |
| 6 | case06_complete_k4.txt | กราฟสมบูรณ์ 4 จุด | ทั้ง 5 | MST = (0,1),(1,2),(0,3) น้ำหนัก 6; Dijkstra 3→2 = 3→0→1→2 น้ำหนัก 6 (เส้นตรง 7) |
| 7 | case07_shortcut.txt | ทางอ้อมหลายเส้นเบากว่าทางตรงหนัก | Dijkstra, Kruskal | Dijkstra 0→4 = 0→1→2→3→4 น้ำหนัก 8 (ทางตรง 10); MST น้ำหนัก 8 ไม่มีเส้น (0,4) |
| 8 | case08_zero_weight.txt | น้ำหนัก 0 | Dijkstra, Prim, Kruskal | Dijkstra 0→3 = 0→3 น้ำหนัก 1; MST น้ำหนัก 1 |
| 9 | case09_negative_weight.txt | น้ำหนักติดลบ | Dijkstra (ต้องปฏิเสธ), Prim, Kruskal | Dijkstra แจ้งข้อผิดพลาด; MST น้ำหนัก 1 (เส้น (0,1) = -2, (1,2) = 3) |
| 10 | case10_float_weight.txt | น้ำหนักทศนิยม | Dijkstra, Prim, Kruskal | Dijkstra 0→2 = 0→1→2 น้ำหนัก 3.75; MST 3.75 |
| 11 | case11_no_edges.txt | มีจุดยอด 3 จุด ไม่มีเส้นเชื่อม | ทั้ง 5 | DFS จาก 0 ไปถึงแค่ [0]; Dijkstra 0→1 ไม่มีเส้นทาง; Kruskal 3 ต้นไม้ น้ำหนัก 0 |
| 12 | invalid01_self_loop.txt | เส้นเชื่อมวนกลับจุดเดิม (1 1 3) | อ่านไฟล์ | ปฏิเสธ + แจ้งเลขบรรทัด |
| 13 | invalid02_duplicate_reverse.txt | เส้นซ้ำแบบ u v และ v u | อ่านไฟล์ | ปฏิเสธ (นับเป็นคู่เดียวกัน) |
| 14 | invalid03_vertex_out_of_range.txt | จุดยอดนอกช่วง 0..N-1 | อ่านไฟล์ | ปฏิเสธ |
| 15 | invalid04_missing_lines.txt | จำนวนบรรทัดเส้นเชื่อมน้อยกว่า M | อ่านไฟล์ | ปฏิเสธ |
| 16 | invalid05_not_number.txt | มีตัวอักษรแทนตัวเลข | อ่านไฟล์ | ปฏิเสธ |
| 17 | invalid06_extra_lines.txt | จำนวนบรรทัดเส้นเชื่อมมากกว่า M | อ่านไฟล์ | ปฏิเสธ |
| 18 | สุ่ม 300 กราฟเชื่อมโยง (seed 113) | ตรวจไขว้กับวิธีอิสระ | ทั้ง 5 | Dijkstra = Floyd–Warshall ทุกคู่; Prim ทุกจุดเริ่ม = Kruskal = brute force; DFS/BFS เยี่ยมครบเซตที่ไปถึงได้ |
| 19 | สุ่ม 100 กราฟไม่เชื่อมโยง (seed 7) | ตรวจจำนวน component | Kruskal, DFS, BFS | เส้นของป่า = N − จำนวน component; DFS/BFS ได้เซตจุดยอดเดียวกัน |
| 20 | CLI จริง (subprocess) | ตรวจ exit code, เมนู, golden output | main.py | ตรงกับ tests/expected/case01_all.txt; ข้อผิดพลาดคืนรหัส 1 |

หมายเหตุ: ผลตัวอย่างที่ 1 ตรงกับ "ผลที่ใช้ตรวจสอบตัวอย่าง" ในเอกสารโจทย์ทุกข้อ
