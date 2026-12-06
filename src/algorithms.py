# -*- coding: utf-8 -*-
"""
ส่วนที่ 2: ประมวลผล (Processing)
----------------------------------------------------------------
เขียนอัลกอริทึมเองทั้งหมด: DFS, BFS, Dijkstra, Prim, Kruskal
โครงสร้างข้อมูลมาตรฐานที่ใช้ (โจทย์อนุญาต):
    list              -> Stack ของ DFS, รายการเส้นเชื่อม
    collections.deque -> Queue ของ BFS
    heapq             -> Priority Queue ของ Dijkstra และ Prim
    คลาส DisjointSet (Union-Find) เขียนเองสำหรับ Kruskal
ไม่ใช้ไลบรารีคำนวณกราฟสำเร็จรูป (เช่น networkx / scipy.sparse.csgraph)

ข้อตกลงเพื่อให้ผลลัพธ์แน่นอน (deterministic):
    * เพื่อนบ้านของทุกจุดยอดถูกพิจารณาตามเลขจุดยอดจากน้อยไปมาก
    * Kruskal เรียงเส้นเชื่อมตามน้ำหนัก ถ้าเท่ากันคงลำดับตามไฟล์ (stable sort)
"""
import heapq
from collections import deque
from dataclasses import dataclass, field

INF = float("inf")


class NegativeWeightError(ValueError):
    """Dijkstra ใช้ไม่ได้เมื่อมีเส้นเชื่อมน้ำหนักติดลบ"""


# ----------------------------- ผลลัพธ์ -----------------------------
@dataclass
class TraversalResult:
    name: str
    start: int
    order: list                                    # ลำดับการเยี่ยมชม
    tree_edges: list                               # [(parent, child, w)] ตามลำดับที่ค้นพบ
    unvisited: list = field(default_factory=list)  # จุดยอดที่ไปไม่ถึง


@dataclass
class PathResult:
    source: int
    target: int
    reachable: bool
    distance: object = None                        # น้ำหนักรวมน้อยที่สุด
    path: list = field(default_factory=list)       # [source, ..., target]


@dataclass
class MSTResult:
    name: str
    start: object                                  # Prim = จุดเริ่มต้น, Kruskal = None
    edges: list                                    # [(u, v, w)] โดย u < v ตามลำดับที่เลือก
    total: object                                  # น้ำหนักรวม
    spanning: bool                                 # True = ครอบคลุมทุกจุดยอด (กราฟเชื่อมโยง)
    components: int = 1                            # จำนวนต้นไม้ในผลลัพธ์ (Kruskal กรณีกราฟไม่เชื่อมโยง > 1)
    unreached: list = field(default_factory=list)  # Prim: จุดยอดที่ไปไม่ถึง


# ----------------------------- DFS -----------------------------
def dfs(graph, start):
    """DFS ใช้ Stack (list) เก็บ (จุดยอด, ดัชนีเพื่อนบ้านถัดไป) -> ลำดับเหมือน DFS แบบเรียกซ้ำ"""
    visited = [False] * graph.n
    order, tree = [start], []
    visited[start] = True
    stack = [(start, 0)]
    while stack:
        v, i = stack[-1]
        if i < len(graph.adj[v]):
            stack[-1] = (v, i + 1)
            u, w = graph.adj[v][i]
            if not visited[u]:
                visited[u] = True
                order.append(u)
                tree.append((v, u, w))
                stack.append((u, 0))
        else:
            stack.pop()                            # หมดเพื่อนบ้าน -> ย้อนกลับ (backtrack)
    unvisited = [v for v in range(graph.n) if not visited[v]]
    return TraversalResult("DFS (Depth-First Search)", start, order, tree, unvisited)


# ----------------------------- BFS -----------------------------
def bfs(graph, start):
    """BFS ใช้ Queue (deque) -> เยี่ยมชมทีละระดับ"""
    visited = [False] * graph.n
    visited[start] = True
    order, tree = [], []
    queue = deque([start])
    while queue:
        v = queue.popleft()
        order.append(v)
        for u, w in graph.adj[v]:
            if not visited[u]:
                visited[u] = True                  # ทำเครื่องหมายตอนใส่คิว กันใส่ซ้ำ
                tree.append((v, u, w))
                queue.append(u)
    unvisited = [v for v in range(graph.n) if not visited[v]]
    return TraversalResult("BFS (Breadth-First Search)", start, order, tree, unvisited)


# ----------------------------- Dijkstra -----------------------------
def dijkstra(graph, source, target):
    """เส้นทางที่น้ำหนักรวมน้อยที่สุดจาก source ไป target ด้วย Priority Queue (min-heap)"""
    for _, _, w in graph.edges:
        if w < 0:
            raise NegativeWeightError(
                "พบเส้นเชื่อมน้ำหนักติดลบ: Dijkstra ใช้ได้เฉพาะน้ำหนักไม่ติดลบ")
    dist = [INF] * graph.n
    parent = [-1] * graph.n
    done = [False] * graph.n
    dist[source] = 0
    heap = [(0, source)]                           # (ระยะทางชั่วคราว, จุดยอด)
    while heap:
        d, u = heapq.heappop(heap)
        if done[u]:
            continue                               # รายการเก่าที่ถูกแทนที่แล้ว (lazy deletion)
        done[u] = True
        if u == target:
            break                                  # ค่าของ target ถูกยืนยันแล้ว
        for v, w in graph.adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heapq.heappush(heap, (nd, v))
    if not done[target]:
        return PathResult(source, target, False)
    path, cur = [], target
    while cur != -1:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return PathResult(source, target, True, dist[target], path)


# ----------------------------- Prim -----------------------------
def prim(graph, start):
    """Prim: ขยายต้นไม้จาก start โดยเลือกเส้นเชื่อมเบาที่สุดที่ออกจากต้นไม้เสมอ (min-heap)"""
    in_tree = [False] * graph.n
    in_tree[start] = True
    heap = [(w, start, v) for v, w in graph.adj[start]]
    heapq.heapify(heap)                            # (น้ำหนัก, จากจุด, ถึงจุด)
    edges, total = [], 0
    while heap and len(edges) < graph.n - 1:
        w, u, v = heapq.heappop(heap)
        if in_tree[v]:
            continue                               # ปลายอีกด้านอยู่ในต้นไม้แล้ว -> จะเกิดวงจร ข้าม
        in_tree[v] = True
        edges.append((min(u, v), max(u, v), w))
        total += w
        for x, wx in graph.adj[v]:
            if not in_tree[x]:
                heapq.heappush(heap, (wx, v, x))
    unreached = [v for v in range(graph.n) if not in_tree[v]]
    return MSTResult("Prim", start, edges, total, not unreached, 1, unreached)


# ----------------------------- Kruskal -----------------------------
class DisjointSet:
    """Union-Find (path halving + union by rank) ใช้ตรวจว่าเส้นเชื่อมทำให้เกิดวงจรหรือไม่"""

    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # path halving
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                           # อยู่ชุดเดียวกันแล้ว -> จะเกิดวงจร
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def kruskal(graph):
    """Kruskal: เรียงเส้นเชื่อมตามน้ำหนัก แล้วเลือกทีละเส้นถ้าไม่ทำให้เกิดวงจร"""
    ordered = sorted(((min(u, v), max(u, v), w) for u, v, w in graph.edges),
                     key=lambda e: e[2])           # sorted() เป็น stable sort
    ds = DisjointSet(graph.n)
    edges, total = [], 0
    for u, v, w in ordered:
        if ds.union(u, v):
            edges.append((u, v, w))
            total += w
            if len(edges) == graph.n - 1:
                break
    components = graph.n - len(edges)              # ป่าที่มี k เส้น จาก n จุด -> n-k ต้นไม้
    return MSTResult("Kruskal", None, edges, total, components == 1, components)
