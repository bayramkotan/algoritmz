"""Pseudo-code and Python of every algorithm, with the line each step of the run belongs to.

A listing is plain text; a line may end with ``@name name …``: the phase keys (without the
topic's prefix) of the steps that happen on that line. ``listing(topic, kind)`` returns the
clean lines and a phase → line index map, which the code panel uses to light up the line.
"""
from __future__ import annotations

PREFIX = {
    "bubble": "bu", "selection": "se", "insertion": "in", "shell": "sh", "merge": "me", "quick": "qu", "heap": "he",
    "counting": "co", "radix": "ra", "linear": "li", "binary": "bi", "stackqueue": "sq", "linkedlist": "ll",
    "bst": "bs", "avl": "av", "trie": "tr", "hashtable": "ht", "unionfind": "uf", "bfs": "bf", "dfs": "df",
    "dijkstra": "dj", "bellman": "be", "floyd": "fw", "astar": "as", "mst": "ms", "prim": "pr", "topo": "to",
    "fib": "fi", "coins": "cc", "lis": "ls", "knapsack": "kn", "lcs": "lc", "editdist": "ed", "matrixchain": "mc",
    "hanoi": "ha", "nqueens": "nq", "sudoku": "su", "kmp": "km", "rabinkarp": "rk", "boyermoore": "bm",
    "sieve": "si", "hull": "ch",
}

KINDS = ("pseudo", "python")

CODE: dict[str, dict[str, str]] = {}


def _add(topic: str, pseudo: str, python: str) -> None:
    CODE[topic] = {"pseudo": pseudo.strip("\n"), "python": python.strip("\n")}


# ====================================================================== sorting
_add("bubble", """
procedure bubbleSort(a)                       @start
    for p ← 0 to n − 2
        swapped ← false
        for j ← 0 to n − 2 − p
            if a[j] > a[j + 1]                @compare
                swap a[j], a[j + 1]           @swap
                swapped ← true
        if not swapped: stop                  @early
    end                                       @pass
    return a                                  @done
""", """
def bubble_sort(a):                           @start
    n = len(a)
    for p in range(n - 1):
        swapped = False
        for j in range(n - 1 - p):
            if a[j] > a[j + 1]:               @compare
                a[j], a[j + 1] = a[j + 1], a[j]   @swap
                swapped = True
        if not swapped:                       @early
            break
        # a[n-1-p] is in place now            @pass
    return a                                  @done
""")
_add("selection", """
procedure selectionSort(a)                    @start
    for i ← 0 to n − 2
        min ← i                               @pass
        for j ← i + 1 to n − 1
            if a[j] < a[min]                  @compare
                min ← j                       @newmin
        if min ≠ i: swap a[i], a[min]         @swap
        else: a[i] stays                      @stay
    return a                                  @done
""", """
def selection_sort(a):                        @start
    n = len(a)
    for i in range(n - 1):
        m = i                                 @pass
        for j in range(i + 1, n):
            if a[j] < a[m]:                   @compare
                m = j                         @newmin
        if m != i:
            a[i], a[m] = a[m], a[i]           @swap
                                              @stay
    return a                                  @done
""")
_add("insertion", """
procedure insertionSort(a)                    @start
    for i ← 1 to n − 1
        key ← a[i]                            @pick
        j ← i − 1
        while j ≥ 0 and a[j] > key            @compare
            a[j + 1] ← a[j]                   @shift
            j ← j − 1
        a[j + 1] ← key                        @insert
    return a                                  @done
""", """
def insertion_sort(a):                        @start
    for i in range(1, len(a)):
        key = a[i]                            @pick
        j = i - 1
        while j >= 0 and a[j] > key:          @compare
            a[j + 1] = a[j]                   @shift
            j -= 1
        a[j + 1] = key                        @insert
    return a                                  @done
""")
_add("shell", """
procedure shellSort(a)                        @start
    gap ← ⌊n / 2⌋
    while gap > 0                             @gap
        for i ← gap to n − 1
            j ← i
            while j ≥ gap and a[j − gap] > a[j]   @compare
                swap a[j − gap], a[j]         @swap
                j ← j − gap
        gap ← ⌊gap / 2⌋
    return a                                  @done
""", """
def shell_sort(a):                            @start
    n = len(a)
    gap = n // 2
    while gap > 0:                            @gap
        for i in range(gap, n):
            j = i
            while j >= gap and a[j - gap] > a[j]:   @compare
                a[j - gap], a[j] = a[j], a[j - gap]   @swap
                j -= gap
        gap //= 2
    return a                                  @done
""")
_add("merge", """
procedure mergeSort(a, lo, hi)                @start
    if hi − lo < 1: return
    mid ← ⌊(lo + hi) / 2⌋                     @split
    mergeSort(a, lo, mid); mergeSort(a, mid + 1, hi)
    copy a[lo…hi] to tmp                      @copy
    while both halves have elements
        take the smaller head                 @compare
        write it to a[k]                      @write
    copy what is left                         @rest
    a[lo…hi] is sorted                        @merged
return a                                      @done
""", """
def merge_sort(a, lo, hi):                    @start
    if hi <= lo:
        return
    mid = (lo + hi + 1) // 2                  @split
    merge_sort(a, lo, mid - 1)
    merge_sort(a, mid, hi)
    tmp = a[lo:hi + 1]                        @copy
    i, j, k = 0, mid - lo, lo
    while i < mid - lo and j <= hi - lo:
        if tmp[i] <= tmp[j]:                  @compare
            a[k] = tmp[i]; i += 1             @write
        else:
            a[k] = tmp[j]; j += 1
        k += 1
    a[k:hi + 1] = tmp[i:mid - lo] + tmp[j:]   @rest
                                              @merged done
""")
_add("quick", """
procedure quickSort(a, lo, hi)                @start
    if lo ≥ hi: return
    (optional) move the middle to the end     @mid
    pivot ← a[hi]; i ← lo                     @pivot
    for j ← lo to hi − 1
        if a[j] < pivot                       @compare
            swap a[i], a[j]; i ← i + 1        @swap grow
    swap a[i], a[hi]                          @place
    quickSort(a, lo, i − 1); quickSort(a, i + 1, hi)
return a                                      @done
""", """
def quick_sort(a, lo, hi):                    @start
    if lo >= hi:
        return
    # middle pivot: a[(lo+hi)//2] ↔ a[hi]     @mid
    pivot, i = a[hi], lo                      @pivot
    for j in range(lo, hi):
        if a[j] < pivot:                      @compare
            a[i], a[j] = a[j], a[i]           @swap
            i += 1                            @grow
    a[i], a[hi] = a[hi], a[i]                 @place
    quick_sort(a, lo, i - 1)
    quick_sort(a, i + 1, hi)                  @done
""")
_add("heap", """
procedure heapSort(a)                         @start
    for i ← ⌊n/2⌋ − 1 down to 0               @build
        siftDown(a, i, n)
    heap ready                                @built
    for end ← n − 1 down to 1
        swap a[0], a[end]                     @extract
        siftDown(a, 0, end)
return a                                      @done

procedure siftDown(a, i, size)
    c ← larger child of i                     @compare
    if no child: stop                         @leaf
    if a[c] > a[i]: swap, i ← c, repeat       @swap
    else stop                                 @ok
""", """
def heap_sort(a):                             @start
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):       @build
        sift_down(a, i, n)
    # a[0] is the largest now                 @built
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]           @extract
        sift_down(a, 0, end)
    return a                                  @done

def sift_down(a, i, size):
    while 2 * i + 1 < size:                   @leaf
        c = 2 * i + 1
        if c + 1 < size and a[c + 1] > a[c]:  @compare
            c += 1
        if a[c] <= a[i]:                      @ok
            return
        a[i], a[c] = a[c], a[i]               @swap
        i = c
""")
_add("counting", """
procedure countingSort(a)                     @start
    c ← array of k zeros
    for each v in a: c[v] ← c[v] + 1          @count
    for v ← 1 to k − 1: c[v] ← c[v] + c[v − 1]   @prefix
    for i ← n − 1 down to 0
        c[a[i]] ← c[a[i]] − 1
        out[c[a[i]]] ← a[i]                   @place
    return out                                @done
""", """
def counting_sort(a):                         @start
    lo, k = min(a), max(a) - min(a) + 1
    c = [0] * k
    for v in a:
        c[v - lo] += 1                        @count
    for v in range(1, k):
        c[v] += c[v - 1]                      @prefix
    out = [None] * len(a)
    for v in reversed(a):
        c[v - lo] -= 1
        out[c[v - lo]] = v                    @place
    return out                                @done
""")
_add("radix", """
procedure radixSort(a)                        @start
    for each digit d, ones first              @pass
        put every number in bucket digit(d)   @put
        read the buckets back in order        @collect
    return a                                  @done
""", """
def radix_sort(a):                            @start
    place = 1
    while max(a) // place > 0:                @pass
        buckets = [[] for _ in range(10)]
        for v in a:
            buckets[v // place % 10].append(v)   @put
        a = [v for b in buckets for v in b]   @collect
        place *= 10
    return a                                  @done
""")

# ====================================================================== searching
_add("linear", """
procedure linearSearch(a, x)                  @start
    for i ← 0 to n − 1
        if a[i] = x                           @compare
            return i                          @found
    return not found                          @none
""", """
def linear_search(a, x):                      @start
    for i, v in enumerate(a):
        if v == x:                            @compare
            return i                          @found
    return -1                                 @none
""")
_add("binary", """
procedure binarySearch(a, x)                  @start
    lo ← 0; hi ← n − 1
    while lo ≤ hi
        mid ← ⌊(lo + hi) / 2⌋                 @mid
        if a[mid] = x: return mid             @found
        if a[mid] < x: lo ← mid + 1           @right
        else: hi ← mid − 1                    @left
    return not found                          @none
""", """
def binary_search(a, x):                      @start
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2                  @mid
        if a[mid] == x:
            return mid                        @found
        if a[mid] < x:
            lo = mid + 1                      @right
        else:
            hi = mid - 1                      @left
    return -1                                 @none
""")

# ====================================================================== data structures
_add("stackqueue", """
structure Stack / Queue                       @start
    push(x): add x at the top / back          @push
    pop():   if empty: error                  @empty
             stack: remove the top            @pop
             queue: remove the front
    peek():  look without removing            @peek
                                              @done
""", """
from collections import deque                 @start
s = []            # stack
q = deque()       # queue
s.append(x); q.append(x)                      @push
if not s: raise IndexError                    @empty
s.pop(); q.popleft()                          @pop
s[-1]; q[0]                                   @peek
                                              @done
""")
_add("linkedlist", """
structure LinkedList: head → node → … → nil   @start
    append(x): walk to the last node, link    @walk append
    prepend(x): new.next ← head; head ← new   @prepend
    insert(i, x): walk i nodes, relink        @insert
    find(x): walk until x                     @found none
    delete(x): prev.next ← x.next             @unlink delete
    reverse(): flip every next pointer        @rev reversed
                                              @done
""", """
class Node:                                   @start
    def __init__(self, v, nxt=None):
        self.v, self.next = v, nxt

def append(head, v):
    c = head
    while c.next:                             @walk
        c = c.next
    c.next = Node(v)                          @append

def prepend(head, v):
    return Node(v, head)                      @prepend

def insert_after(node, v):
    node.next = Node(v, node.next)            @insert

def find(head, v):
    while head and head.v != v:
        head = head.next
    return head                               @found none

def delete(prev):
    prev.next = prev.next.next                @unlink delete

def reverse(head):
    prev = None
    while head:                               @rev
        head.next, prev, head = prev, head, head.next
    return prev                               @reversed done
""")
_add("bst", """
procedure insert(root, k)                     @start root
    c ← root
    while c ≠ nil
        if k < c.key: c ← c.left else c ← c.right   @cmp
    attach k as a leaf                        @insert
procedure find(k)                             @find
    walk left / right until k or nil          @found none
procedure delete(k)                           @del_mark
    0 or 1 child: lift the child              @del1
    2 children: take the in-order successor   @succ_walk succ
                and delete it instead         @del2
                                              @done
""", """
def insert(t, k):                             @start root
    c = t.root
    while True:
        side = "l" if k < c.key else "r"      @cmp
        if getattr(c, side) is None:
            setattr(c, side, Node(k))         @insert
            return
        c = getattr(c, side)

def find(t, k):                               @find
    c = t.root
    while c and c.key != k:
        c = c.l if k < c.key else c.r
    return c                                  @found none

def successor(n):                             @del_mark del1
    s = n.r
    while s.l:                                @succ_walk
        s = s.l
    return s                                  @succ del2 done
""")
_add("avl", """
procedure avlInsert(root, k)                  @start
    walk down as in a BST                     @cmp
    attach k as a leaf                        @insert
    for each node x on the way up
        h(x) ← 1 + max(h(x.left), h(x.right))
        bf ← h(x.left) − h(x.right)
        if |bf| > 1                           @unbalanced
            LL: rotateRight(x)                @rot_ll
            RR: rotateLeft(x)                 @rot_rr
            LR: rotateLeft(x.left); rotateRight(x)   @rot_lr
            RL: rotateRight(x.right); rotateLeft(x)  @rot_rl
                                              @done
""", """
def rotate_right(y):
    x = y.l
    y.l, x.r = x.r, y
    fix(y); fix(x)
    return x                                  @rot_ll

def insert(node, k):                          @start
    if node is None:
        return Node(k)                        @insert
    if k < node.key:                          @cmp
        node.l = insert(node.l, k)
    else:
        node.r = insert(node.r, k)
    fix(node)
    b = h(node.l) - h(node.r)                 @unbalanced
    if b > 1 and k < node.l.key:
        return rotate_right(node)
    if b < -1 and k > node.r.key:
        return rotate_left(node)              @rot_rr
    if b > 1:
        node.l = rotate_left(node.l)          @rot_lr
        return rotate_right(node)
    if b < -1:
        node.r = rotate_right(node.r)         @rot_rl
        return rotate_left(node)
    return node                               @done
""")
_add("trie", """
procedure insert(word)                        @start
    c ← root
    for each letter ch
        if c has a child ch: c ← child        @walk
        else: c ← new child ch                @new
    mark c as a word end                      @end
procedure search(word)
    c ← root
    for each letter ch
        if no child ch: return none           @miss
        c ← child                             @find
    return word if c is an end else prefix    @found prefix
                                              @done
""", """
def insert(root, word):                       @start
    c = root
    for ch in word:
        if ch in c.kids:
            c = c.kids[ch]                    @walk
        else:
            c = c.kids.setdefault(ch, Node())   @new
    c.end = True                              @end

def search(root, word):
    c = root
    for ch in word:
        if ch not in c.kids:
            return "none"                     @miss
        c = c.kids[ch]                        @find
    return "word" if c.end else "prefix"      @found prefix done
""")
_add("hashtable", """
procedure put(key)                            @start
    b ← h(key) = key mod m                    @hash
    chaining: append key to bucket b          @chain
    probing: while bucket b is taken          @collide
                 b ← (b + 1) mod m            @probe
             store key in bucket b            @put
procedure get(key): look in bucket h(key)     @lookup
                                              @done
""", """
def put(table, key, probe=False):             @start
    m = len(table)
    b = key % m                               @hash
    if not probe:
        table[b].append(key)                  @chain
        return
    while table[b] is not None:               @collide
        b = (b + 1) % m                       @probe
    table[b] = key                            @put

def get(table, key):
    return key in table[key % len(table)]     @lookup done
""")
_add("unionfind", """
procedure find(x)                             @find
    while parent[x] ≠ x: x ← parent[x]        @up
    link the whole path to the root           @compress
    return x                                  @root
procedure union(a, b)                         @start
    ra ← find(a); rb ← find(b)
    if ra = rb: return                        @same
    hang the lower rank under the higher      @union
                                              @done
""", """
def find(parent, x):                          @find
    root = x
    while parent[root] != root:               @up
        root = parent[root]
    while parent[x] != root:                  @compress
        parent[x], x = root, parent[x]
    return root                               @root

def union(parent, rank, a, b):                @start
    ra, rb = find(parent, a), find(parent, b)
    if ra == rb:
        return                                @same
    if rank[ra] < rank[rb]:
        ra, rb = rb, ra
    parent[rb] = ra                           @union
    if rank[ra] == rank[rb]:
        rank[ra] += 1                         @done
""")

# ====================================================================== graphs
_add("bfs", """
procedure BFS(G, s)                           @start
    queue ← [s]; seen ← {s}
    while queue not empty
        u ← dequeue                           @dequeue
        for each neighbour v of u
            if v not seen                     @seen
                seen ← seen ∪ {v}; enqueue v  @enqueue
                                              @done
""", """
from collections import deque

def bfs(adj, s):                              @start
    seen, q, order = {s}, deque([s]), []
    while q:
        u = q.popleft()                       @dequeue
        order.append(u)
        for v in adj[u]:
            if v in seen:                     @seen
                continue
            seen.add(v)
            q.append(v)                       @enqueue
    return order                              @done
""")
_add("dfs", """
procedure DFS(G, u)                           @start
    mark u visited                            @visit
    for each neighbour v of u
        if v visited: skip                    @seen
        DFS(G, v)                             @go
    back to the caller                        @back
                                              @done
""", """
def dfs(adj, u, seen, order):                 @start
    seen.add(u)                               @visit
    order.append(u)
    for v in adj[u]:
        if v in seen:                         @seen
            continue
        dfs(adj, v, seen, order)              @go
    return order                              @back done
""")
_add("dijkstra", """
procedure Dijkstra(G, s)                      @start
    d[s] ← 0; all others ∞
    while unfinished nodes remain
        u ← unfinished node with smallest d   @pop
        u is final                            @final
        for each edge (u, v, w)
            if d[u] + w < d[v]: d[v] ← d[u] + w   @relax
            else keep d[v]                    @keep
                                              @done
""", """
import heapq

def dijkstra(adj, s):                         @start
    d = {s: 0}
    pq, done = [(0, s)], set()
    while pq:
        du, u = heapq.heappop(pq)             @pop
        if u in done:
            continue
        done.add(u)                           @final
        for v, w in adj[u]:
            if du + w < d.get(v, float("inf")):
                d[v] = du + w                 @relax
                heapq.heappush(pq, (d[v], v))
                                              @keep
    return d                                  @done
""")
_add("bellman", """
procedure BellmanFord(G, s)                   @start
    d[s] ← 0; all others ∞
    repeat V − 1 times                        @round
        for each edge (u, v, w)
            if d[u] = ∞: skip                 @skip
            if d[u] + w < d[v]: d[v] ← d[u] + w   @relax
            else keep                         @keep
        if nothing changed: stop              @early
    for each edge (u, v, w)                   @check
        if d[u] + w < d[v]: negative cycle!   @cycle
                                              @done
""", """
def bellman_ford(nodes, edges, s):            @start
    d = {u: float("inf") for u in nodes}
    d[s] = 0
    for _ in range(len(nodes) - 1):           @round
        changed = False
        for u, v, w in edges:
            if d[u] == float("inf"):          @skip
                continue
            if d[u] + w < d[v]:
                d[v] = d[u] + w               @relax
                changed = True
                                              @keep
        if not changed:
            break                             @early
    for u, v, w in edges:                     @check
        if d[u] + w < d[v]:
            raise ValueError("negative cycle")   @cycle
    return d                                  @done
""")
_add("floyd", """
procedure FloydWarshall(G)                    @start
    d[i][j] ← w(i, j), d[i][i] ← 0, else ∞
    for k ← 1 to V                            @k
        for i ← 1 to V
            for j ← 1 to V
                if d[i][k] + d[k][j] < d[i][j]
                    d[i][j] ← d[i][k] + d[k][j]   @better
                else keep                     @keep
                                              @done
""", """
def floyd_warshall(n, edges):                 @start
    INF = float("inf")
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
    for k in range(n):                        @k
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]   @better
                                              @keep
    return d                                  @done
""")
_add("astar", """
procedure AStar(start, goal)                  @start
    open ← {start}; g[start] ← 0
    while open not empty
        u ← node in open with smallest g + h  @expand
        if u = goal: rebuild the path         @goal
        for each neighbour v
            if g[u] + 1 < g[v]: update, add v
    no path                                   @none
                                              @done
""", """
import heapq

def astar(start, goal, walls, h):             @start
    g = {start: 0}
    came, pq = {}, [(h(start), start)]
    while pq:
        _, u = heapq.heappop(pq)              @expand
        if u == goal:
            return path(came, u)              @goal done
        for v in neighbours(u, walls):
            if g[u] + 1 < g.get(v, 1e9):
                g[v], came[v] = g[u] + 1, u
                heapq.heappush(pq, (g[v] + h(v), v))
    return None                               @none
""")
_add("mst", """
procedure Kruskal(G)                          @start
    sort the edges by weight
    for each edge (u, v, w)                   @consider
        if find(u) ≠ find(v)
            take the edge; union(u, v)        @take
        else: it would close a cycle          @reject
                                              @done
""", """
def kruskal(nodes, edges):                    @start
    parent = {u: u for u in nodes}
    tree = []
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        ru, rv = find(parent, u), find(parent, v)   @consider
        if ru == rv:
            continue                          @reject
        parent[rv] = ru
        tree.append((u, v, w))                @take
    return tree                               @done
""")
_add("prim", """
procedure Prim(G, s)                          @start
    key[s] ← 0; all others ∞
    while nodes remain outside the tree
        u ← outside node with smallest key    @pick
        for each edge (u, v, w), v outside
            if w < key[v]: key[v] ← w; par[v] ← u   @update
            else keep                         @keep
                                              @done
""", """
def prim(nodes, adj, s):                      @start
    key = {u: float("inf") for u in nodes}
    key[s], par, tree = 0, {}, set()
    while len(tree) < len(nodes):
        u = min((v for v in nodes if v not in tree), key=key.get)   @pick
        tree.add(u)
        for v, w in adj[u]:
            if v not in tree and w < key[v]:
                key[v], par[v] = w, u         @update
                                              @keep
    return par                                @done
""")
_add("topo", """
procedure Kahn(G)                             @start
    count the in-degree of every node
    queue ← nodes with in-degree 0
    while queue not empty
        u ← dequeue; add u to the order       @take
        for each edge u → v
            indeg[v] ← indeg[v] − 1           @dec
            if indeg[v] = 0: enqueue v        @ready
    if nodes are left: there is a cycle       @cycle
                                              @done
""", """
from collections import deque

def kahn(nodes, edges):                       @start
    indeg = {u: 0 for u in nodes}
    for _, v in edges:
        indeg[v] += 1
    q = deque(u for u in nodes if indeg[u] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)                       @take
        for a, v in edges:
            if a == u:
                indeg[v] -= 1                 @dec
                if indeg[v] == 0:
                    q.append(v)               @ready
    if len(order) < len(nodes):
        raise ValueError("cycle")             @cycle
    return order                              @done
""")

# ====================================================================== dynamic programming
_add("fib", """
procedure F(n)                                @start
    if n < 2: return n                        @leaf
    if n is in memo: return memo[n]           @hit
    call F(n − 1) and F(n − 2)                @call
    memo[n] ← their sum; return it            @return
table version:
    T[0] ← 0; T[1] ← 1                        @base
    for i ← 2 to n: T[i] ← T[i−1] + T[i−2]    @cell
                                              @done done_calls
""", """
def fib(n, memo={}):                          @start
    if n < 2:
        return n                              @leaf
    if n in memo:
        return memo[n]                        @hit
    v = fib(n - 1) + fib(n - 2)               @call
    memo[n] = v
    return v                                  @return

def fib_table(n):
    T = [0, 1]                                @base
    for i in range(2, n + 1):
        T.append(T[i - 1] + T[i - 2])         @cell
    return T[n]                               @done done_calls
""")
_add("coins", """
procedure coinChange(coins, A)                @start
    T[0] ← 0
    for x ← 1 to A
        for each coin c ≤ x
            if T[x − c] + 1 < T[x]
                T[x] ← T[x − c] + 1           @better
            else keep                         @keep
        if no coin fits: T[x] ← ∞             @none
    walk back through the table               @back
                                              @done
""", """
def coin_change(coins, A):                    @start
    INF = float("inf")
    T, use = [0] + [INF] * A, [0] * (A + 1)
    for x in range(1, A + 1):
        for c in coins:
            if c <= x and T[x - c] + 1 < T[x]:
                T[x], use[x] = T[x - c] + 1, c   @better
                                              @keep none
    picks = []
    while A > 0 and T[A] < INF:
        picks.append(use[A])                  @back
        A -= use[A]
    return picks                              @done
""")
_add("lis", """
procedure LIS(a)                              @start
    L[i] ← 1 for every i
    for i ← 0 to n − 1
        for j ← 0 to i − 1
            if a[j] < a[i] and L[j] + 1 > L[i]
                L[i] ← L[j] + 1; prev[i] ← j  @better
            else keep                         @keep
    follow prev back from the largest L       @back
                                              @done
""", """
def lis(a):                                   @start
    n = len(a)
    L, prev = [1] * n, [-1] * n
    for i in range(n):
        for j in range(i):
            if a[j] < a[i] and L[j] + 1 > L[i]:
                L[i], prev[i] = L[j] + 1, j   @better
                                              @keep
    k, out = L.index(max(L)), []
    while k != -1:
        out.append(a[k])                      @back
        k = prev[k]
    return out[::-1]                          @done
""")
_add("knapsack", """
procedure knapsack(items, W)                  @start
    T[0][w] ← 0
    for i ← 1 to n
        for w ← 0 to W
            if wᵢ > w: T[i][w] ← T[i−1][w]    @heavy
            else T[i][w] ← max(T[i−1][w], T[i−1][w−wᵢ] + vᵢ)   @choose
    walk back: did the value change?          @back_take back_skip
                                              @done
""", """
def knapsack(items, W):                       @start
    n = len(items)
    T = [[0] * (W + 1) for _ in range(n + 1)]
    for i, (wi, vi) in enumerate(items, 1):
        for w in range(W + 1):
            if wi > w:
                T[i][w] = T[i - 1][w]         @heavy
            else:
                T[i][w] = max(T[i - 1][w], T[i - 1][w - wi] + vi)   @choose
    take, w = [], W
    for i in range(n, 0, -1):
        if T[i][w] != T[i - 1][w]:
            take.append(i); w -= items[i - 1][0]   @back_take
                                              @back_skip
    return T[n][W], take                      @done
""")
_add("lcs", """
procedure LCS(a, b)                           @start
    for i ← 1 to n, j ← 1 to m
        if a[i] = b[j]: T[i][j] ← T[i−1][j−1] + 1   @match
        else T[i][j] ← max(T[i−1][j], T[i][j−1])     @max
    walk back along the diagonals             @take
                                              @done
""", """
def lcs(a, b):                                @start
    n, m = len(a), len(b)
    T = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                T[i][j] = T[i - 1][j - 1] + 1   @match
            else:
                T[i][j] = max(T[i - 1][j], T[i][j - 1])   @max
    out, i, j = [], n, m
    while i and j:
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1]); i -= 1; j -= 1   @take
        elif T[i - 1][j] >= T[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))             @done
""")
_add("editdist", """
procedure editDistance(a, b)                  @start
    T[i][0] ← i; T[0][j] ← j
    for i ← 1 to n, j ← 1 to m
        if a[i] = b[j]: T[i][j] ← T[i−1][j−1]   @same
        else T[i][j] ← 1 + min(delete, insert, replace)   @cell
    walk back: replace / delete / insert      @sub del ins
                                              @done
""", """
def edit_distance(a, b):                      @start
    n, m = len(a), len(b)
    T = [[i + j if i * j == 0 else 0 for j in range(m + 1)] for i in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                T[i][j] = T[i - 1][j - 1]     @same
            else:
                T[i][j] = 1 + min(T[i - 1][j],      # delete   @cell del
                                  T[i][j - 1],      # insert   @ins
                                  T[i - 1][j - 1])  # replace  @sub
    return T[n][m]                            @done
""")
_add("matrixchain", """
procedure matrixChain(d)                      @start
    m[i][i] ← 0
    for length ← 2 to n
        for i, j = i + length − 1
            for k ← i to j − 1
                cost ← m[i][k] + m[k+1][j] + d[i−1]·d[k]·d[j]
                if cost < m[i][j]: m[i][j] ← cost; s[i][j] ← k   @better
                else keep                     @keep
    parenthesise with s                       @done
""", """
def matrix_chain(d):                          @start
    n = len(d) - 1
    m = [[0] * n for _ in range(n)]
    s = [[0] * n for _ in range(n)]
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            m[i][j] = float("inf")
            for k in range(i, j):
                cost = m[i][k] + m[k + 1][j] + d[i] * d[k + 1] * d[j + 1]
                if cost < m[i][j]:
                    m[i][j], s[i][j] = cost, k   @better
                                              @keep
    return m[0][n - 1], s                     @done
""")

# ====================================================================== recursion and backtracking
_add("hanoi", """
procedure hanoi(n, from, to, via)             @start
    if n = 0: return
    hanoi(n − 1, from, via, to)
    move disk n: from → to                    @move
    hanoi(n − 1, via, to, from)
                                              @done
""", """
def hanoi(n, a="A", c="C", b="B"):            @start
    if n == 0:
        return
    hanoi(n - 1, a, b, c)
    print(f"disk {n}: {a} → {c}")             @move
    hanoi(n - 1, b, c, a)                     @done
""")
_add("nqueens", """
procedure place(row)                          @start
    if row = n: solved                        @done
    for col ← 0 to n − 1
        if a queen attacks (row, col): skip   @conflict
        put a queen at (row, col)             @place
        if place(row + 1): return true
        remove it                             @back
    return false
""", """
def place(b, r, n):                           @start
    if r == n:
        return True                           @done
    for c in range(n):
        if any(b[q] == c or abs(b[q] - c) == r - q for q in range(r)):
            continue                          @conflict
        b[r] = c                              @place
        if place(b, r + 1, n):
            return True
        b[r] = -1                             @back
    return False
""")
_add("sudoku", """
procedure solve(k)                            @start
    if every empty square is filled: solved   @done
    (r, c) ← k-th empty square
    for v ← 1 to n
        if v is in row r, column c or the box: skip   @clash
        grid[r][c] ← v                        @place
        if solve(k + 1): return true
        grid[r][c] ← empty                    @back
    return false
""", """
def solve(g, empties, k=0):                   @start
    if k == len(empties):
        return True                           @done
    r, c = empties[k]
    for v in range(1, len(g) + 1):
        if clash(g, r, c, v):
            continue                          @clash
        g[r][c] = v                           @place
        if solve(g, empties, k + 1):
            return True
        g[r][c] = 0                           @back
    return False
""")

# ====================================================================== string search
_add("kmp", """
procedure KMP(T, P)                           @start
    build π: π[q] = longest prefix of P that is also a suffix of P[0…q]
        extend: k ← k + 1                     @lps_eq
        fall back: k ← π[k − 1]               @lps_fall
        none: π[q] ← 0                        @lps_zero
    π ready                                   @lps_done
    i ← 0; j ← 0
    while i < n
        if T[i] = P[j]: i, j ← i + 1, j + 1   @eq
            if j = m: match at i − m          @found
        else if j > 0: j ← π[j − 1]           @skip
        else i ← i + 1                        @next
                                              @done
""", """
def kmp(T, P):                                @start
    m, pi, k = len(P), [0] * len(P), 0
    for q in range(1, m):
        while k and P[q] != P[k]:
            k = pi[k - 1]                     @lps_fall
        if P[q] == P[k]:
            k += 1                            @lps_eq
        pi[q] = k                             @lps_zero
    found, j = [], 0                          @lps_done
    for i, ch in enumerate(T):
        while j and ch != P[j]:
            j = pi[j - 1]                     @skip
        if ch == P[j]:
            j += 1                            @eq
        else:
            continue                          @next
        if j == m:
            found.append(i - m + 1)           @found
            j = pi[j - 1]
    return found                              @done
""")
_add("rabinkarp", """
procedure RabinKarp(T, P, d, q)               @start
    h(P), h(T[0…m−1])                         @phash
    for s ← 0 to n − m
        if h(window) ≠ h(P): skip             @skip
        else compare the letters              @hit
            all equal: match at s             @found
            else a spurious hit               @spurious
        roll: drop T[s], add T[s + m]         @roll
                                              @done
""", """
def rabin_karp(T, P, d=10, q=13):             @start
    n, m = len(T), len(P)
    h = pow(d, m - 1, q)
    ph = th = 0
    for k in range(m):
        ph = (d * ph + ord(P[k])) % q
        th = (d * th + ord(T[k])) % q         @phash
    found = []
    for s in range(n - m + 1):
        if th == ph:                          @hit skip
            if T[s:s + m] == P:
                found.append(s)               @found
                                              @spurious
        if s < n - m:
            th = (d * (th - ord(T[s]) * h) + ord(T[s + m])) % q   @roll
    return found                              @done
""")
_add("boyermoore", """
procedure BoyerMoore(T, P)                    @start
    last[c] ← last position of c in P
    s ← 0
    while s ≤ n − m
        j ← m − 1
        while j ≥ 0 and P[j] = T[s + j]: j ← j − 1   @eq
        if j < 0: match at s                  @found
        else if T[s + j] is in P: s ← s + j − last[T[s + j]]   @shift
        else: s ← s + j + 1                   @jump
                                              @done
""", """
def boyer_moore(T, P):                        @start
    n, m = len(T), len(P)
    last = {ch: k for k, ch in enumerate(P)}
    s, found = 0, []
    while s <= n - m:
        j = m - 1
        while j >= 0 and P[j] == T[s + j]:
            j -= 1                            @eq
        if j < 0:
            found.append(s)                   @found
            s += m - last.get(T[s + m], -1) if s + m < n else 1
        else:
            s += max(1, j - last.get(T[s + j], -1))   @shift jump
    return found                              @done
""")

# ====================================================================== numbers and geometry
_add("sieve", """
procedure sieve(n)                            @start
    mark every number from 2 to n as a candidate
    for p ← 2 while p² ≤ n
        if p is crossed out: skip             @skip
        p is prime                            @prime
        for m ← p², p² + p, … ≤ n: cross out m   @cross
    p² > n: every candidate left is prime     @stop
                                              @done
""", """
def sieve(n):                                 @start
    prime = [False, False] + [True] * (n - 1)
    p = 2
    while p * p <= n:
        if not prime[p]:
            p += 1                            @skip
            continue
        for m in range(p * p, n + 1, p):      @prime
            prime[m] = False                  @cross
        p += 1
    # p * p > n                               @stop
    return [k for k in range(n + 1) if prime[k]]   @done
""")
_add("hull", """
procedure convexHull(points)                  @start
    sort the points by x, then y
    for each point p, left to right
        while the last two and p do not turn left   @left
            pop                               @pop
        push p                                @push
    lower chain done; repeat right to left    @lower
    hull ← lower + upper                      @done
""", """
def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

def hull(points):                             @start
    pts = sorted(points)
    def chain(seq):
        st = []
        for p in seq:
            while len(st) >= 2 and cross(st[-2], st[-1], p) <= 0:   @left
                st.pop()                      @pop
            st.append(p)                      @push
        return st
    lower = chain(pts)                        @lower
    upper = chain(pts[::-1])
    return lower[:-1] + upper[:-1]            @done
""")


def listing(topic: str, kind: str = "pseudo") -> tuple[list[str], dict[str, int]]:
    """Clean lines of a listing and the line of every phase (first line that names it)."""
    text = CODE.get(topic, {}).get(kind, "")
    pre = PREFIX.get(topic, "")
    lines, where = [], {}
    for raw in text.split("\n"):
        code, _, tags = raw.partition("@")
        if not code.strip() and lines:      # a tag-only line belongs to the line above it
            k = len(lines) - 1
        else:
            k = len(lines)
            lines.append(code.rstrip())
        for t in tags.split():
            where.setdefault(f"{pre}_{t}", k)
    return lines, where
