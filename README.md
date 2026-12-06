# CSS113 Graph Project

โปรแกรมบรรทัดคำสั่งรับกราฟไม่มีทิศทางที่มีน้ำหนักจากไฟล์ข้อความ แล้วประมวลผลด้วยอัลกอริทึมที่เขียนเอง
**DFS, BFS, Dijkstra, Prim, Kruskal**

สมาชิกกลุ่ม
| ชื่อ | รหัสนักศึกษา |
|---|---|
| ธนวิชญ์ ศิริโชติวณิชย์ | 69090500415 (ตัวแทนกลุ่ม) |
| ภัทรานิษฐ์ กุลสวัสดิ์ | 69090500441 |
| ณิชากร โมเทียน | 69090500450 |

## 1. ภาษาและเวอร์ชัน
- Python 3.8 ขึ้นไป (พัฒนาและทดสอบด้วย **Python 3.12.3**)
- **ไม่ต้องติดตั้งไลบรารีเพิ่ม** ใช้เฉพาะ Standard Library (ดู `requirements.txt`)

## 2. วิธีติดตั้ง
1. ติดตั้ง Python จาก https://www.python.org/downloads/ (Windows: ติ๊ก *Add Python to PATH*)
2. ตรวจสอบ: `python --version` (macOS/Linux อาจใช้ `python3 --version`)
3. แตกไฟล์ ZIP แล้วเปิด Terminal / Command Prompt ในโฟลเดอร์ที่แตกออกมา (โฟลเดอร์เดียวกับไฟล์ README.md)

## 3. โครงสร้างโฟลเดอร์
```
src/graph_io.py     ส่วนรับข้อมูล: อ่านไฟล์ ตรวจความถูกต้อง สร้าง adjacency list
src/algorithms.py   ส่วนประมวลผล: DFS, BFS, Dijkstra, Prim, Kruskal (+ Union-Find)
src/display.py      ส่วนแสดงผล: จัดรูปแบบข้อความผลลัพธ์
src/main.py         จุดเริ่มโปรแกรม: อาร์กิวเมนต์ + เมนู
tests/data/         ไฟล์กราฟทดสอบ (case01-11 ปกติ, invalid01-06 ผิดรูปแบบ)
tests/run_tests.py  ชุดทดสอบอัตโนมัติ    tests/TEST_CASES.md  ตารางกรณีทดสอบ
sample_graph.txt    กราฟตัวอย่างจากโจทย์
CSS113_Report.pdf   รายงาน PDF (เนื้อหาหลัก 7 หน้า + ภาคผนวก 2 หน้า)
WORK_LOG_บันทึกการแบ่งงาน.docx   บันทึกการแบ่งงานและหลักฐาน
```

## 4. รูปแบบข้อมูลนำเข้า
```
N M
u1 v1 w1
...
uM vM wM
```
- N = จำนวนจุดยอด (จุดยอดมีหมายเลข **0 ถึง N-1**), M = จำนวนเส้นเชื่อม
- แต่ละบรรทัดถัดไป = จุดยอดสองจุดและน้ำหนัก (จำนวนเต็มหรือทศนิยม)
- กราฟไม่มีทิศทาง, ห้ามเส้นเชื่อมวนกลับจุดเดิม, ห้ามเส้นเชื่อมซ้ำ (`u v` กับ `v u` นับเป็นคู่เดียวกัน)
- ข้ามบรรทัดว่างได้ ไฟล์ผิดรูปแบบจะแสดงข้อผิดพลาดพร้อมเลขบรรทัด

ตัวอย่าง (`sample_graph.txt`):
```
5 6
0 1 2
0 2 5
1 2 1
1 3 4
2 4 3
3 4 2
```

## 5. วิธีรัน

### แบบอาร์กิวเมนต์
```
python src/main.py sample_graph.txt --algo dfs-bfs --start 0
python src/main.py sample_graph.txt --algo dijkstra --source 0 --target 4
python src/main.py sample_graph.txt --algo prim --start 0
python src/main.py sample_graph.txt --algo kruskal
python src/main.py sample_graph.txt --algo all --start 0 --target 4
```
| `--algo` | ความหมาย | ต้องระบุ |
|---|---|---|
| `dfs` / `bfs` | ค้นหาแบบลึก / กว้าง | `--start` |
| `dfs-bfs` | ทำทั้ง DFS และ BFS (ตามโจทย์) | `--start` |
| `dijkstra` | เส้นทางสั้นที่สุด | `--source` และ `--target` |
| `prim` | MST ด้วย Prim | `--start` |
| `kruskal` | MST ด้วย Kruskal | ไม่ต้อง |
| `all` | ทุกอัลกอริทึม | `--start`, `--target` (`--source` ไม่ใส่ = ใช้ `--start`) |

### แบบเมนู (ไม่ใส่ `--algo`)
```
python src/main.py sample_graph.txt
```
เลือกเมนู 1-5 แล้วกรอกหมายเลขจุดยอดตามที่ถาม, เลือก 0 เพื่อออก

### รันชุดทดสอบ
```
python tests/run_tests.py
```
ผลที่ถูกต้อง: `Ran 26 tests ... OK`

## 6. ตัวอย่างผลลัพธ์ที่คาดหวัง (sample_graph.txt)
| คำสั่ง | ผลสำคัญ |
|---|---|
| `--algo dfs-bfs --start 0` | DFS: 0 -> 1 -> 2 -> 4 -> 3 (4 เส้น) / BFS: 0 -> 1 -> 2 -> 3 -> 4 (4 เส้น) |
| `--algo dijkstra --source 0 --target 4` | เส้นทาง 0 -> 1 -> 2 -> 4 น้ำหนักรวม 6 |
| `--algo prim --start 0` | (0,1) (1,2) (2,4) (3,4) น้ำหนักรวม 8 |
| `--algo kruskal` | (1,2) (0,1) (3,4) (2,4) น้ำหนักรวม 8 |

## 7. ข้อตกลงของโปรแกรม
- ผลลัพธ์แน่นอนทุกครั้ง: พิจารณาเพื่อนบ้านตามเลขจุดยอดน้อย -> มาก, Kruskal เรียงแบบ stable (น้ำหนักเท่ากันตามลำดับในไฟล์)
- กราฟไม่เชื่อมโยง: DFS/BFS แจ้งจุดที่ไปไม่ถึง, Dijkstra แจ้งว่าไม่มีเส้นทาง, Prim ได้ต้นไม้ของส่วนที่เชื่อมกับจุดเริ่ม, Kruskal ได้ป่าแผ่ทั่ว (พร้อมคำเตือน)
- น้ำหนักติดลบ: Dijkstra จะปฏิเสธ (ใช้ได้เฉพาะน้ำหนัก >= 0) ส่วน Prim/Kruskal ใช้ได้
