// algoritmz for JavaScript: the same 42 algorithm runs as the Python desktop app.
// Every function returns the same result as the desktop lesson (counts of comparisons and
// swaps, visit orders, tables, paths), so the three packages can be checked against each
// other with tests/golden.json. Random inputs come from the same tiny generator (mulberry32).
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const pkg = JSON.parse(readFileSync(join(here, "..", "package.json"), "utf8"));
export const version = pkg.version;

export const CHAPTERS = [
  ["sort", ["bubble", "selection", "insertion", "shell", "merge", "quick", "heap", "counting", "radix"]],
  ["search", ["linear", "binary"]],
  ["ds", ["stackqueue", "linkedlist", "bst", "avl", "trie", "hashtable", "unionfind"]],
  ["graph", ["bfs", "dfs", "dijkstra", "bellman", "floyd", "astar", "mst", "prim", "topo"]],
  ["dp", ["fib", "coins", "lis", "knapsack", "lcs", "editdist", "matrixchain"]],
  ["rec", ["hanoi", "nqueens", "sudoku"]],
  ["str", ["kmp", "rabinkarp", "boyermoore"]],
  ["math", ["sieve", "hull"]],
];
export const TOPICS = CHAPTERS.flatMap(([, keys]) => keys);

// ------------------------------------------------------------------ random numbers
export class Rng {
  constructor(seed) {
    this.state = seed >>> 0;
  }
  nextU32() {
    this.state = (this.state + 0x6d2b79f5) >>> 0;
    let t = this.state;
    t = Math.imul(t ^ (t >>> 15), t | 1) >>> 0;
    t = (t ^ ((t + (Math.imul(t ^ (t >>> 7), t | 61) >>> 0)) >>> 0)) >>> 0;
    return (t ^ (t >>> 14)) >>> 0;
  }
  below(n) {
    return this.nextU32() % n;
  }
}

// ------------------------------------------------------------------ inputs
export function parseArray(text) {
  const parts = String(text).replace(/;/g, " ").replace(/,/g, " ").split(/\s+/).filter(Boolean);
  const vals = parts.map((p) => Math.trunc(Number(p)));
  if (vals.some((v) => Number.isNaN(v))) throw new Error("arr_bad");
  if (vals.length < 2 || vals.length > 20) throw new Error("arr_len");
  if (vals.some((v) => v < 0 || v > 999)) throw new Error("arr_range");
  return vals;
}

export function makeArray({ size = 10, order = "random", seed = 7, array = "" } = {}) {
  if (array && String(array).trim()) return parseArray(array);
  const n = Math.max(2, Math.min(20, size | 0));
  const r = new Rng(seed);
  if (order === "few") return Array.from({ length: n }, () => 15 * (1 + r.below(5)));
  const vals = Array.from({ length: n }, () => 10 + r.below(90));
  const asc = (a, b) => a - b;
  if (order === "sorted") vals.sort(asc);
  else if (order === "reversed") vals.sort((a, b) => b - a);
  else if (order === "nearly") {
    vals.sort(asc);
    for (let k = 0; k < Math.max(1, Math.floor(n / 6)); k++) {
      const i = r.below(n), j = r.below(n);
      [vals[i], vals[j]] = [vals[j], vals[i]];
    }
  }
  return vals;
}

// ------------------------------------------------------------------ sorting
export function bubble(o = {}) {
  const a = makeArray(o), n = a.length;
  let cmp = 0, swp = 0;
  for (let p = 0; p < n - 1; p++) {
    let swapped = false;
    for (let j = 0; j < n - 1 - p; j++) {
      cmp++;
      if (a[j] > a[j + 1]) { [a[j], a[j + 1]] = [a[j + 1], a[j]]; swp++; swapped = true; }
    }
    if (!swapped) break;
  }
  return { final: a, cmp, swp };
}

export function selection(o = {}) {
  const a = makeArray(o), n = a.length;
  let cmp = 0, swp = 0;
  for (let i = 0; i < n - 1; i++) {
    let m = i;
    for (let j = i + 1; j < n; j++) { cmp++; if (a[j] < a[m]) m = j; }
    if (m !== i) { [a[i], a[m]] = [a[m], a[i]]; swp++; }
  }
  return { final: a, cmp, swp };
}

export function insertion(o = {}) {
  const a = makeArray(o), n = a.length;
  let cmp = 0, swp = 0;
  for (let i = 1; i < n; i++) {
    const key = a[i];
    let j = i - 1;
    while (j >= 0) {
      cmp++;
      if (!(a[j] > key)) break;
      a[j + 1] = a[j]; swp++; j--;
    }
    a[j + 1] = key; swp++;
  }
  return { final: a, cmp, swp };
}

export function merge(o = {}) {
  const a = makeArray(o), n = a.length;
  let cmp = 0, swp = 0;
  const sort = (lo, hi) => {
    if (hi - lo <= 1) return;
    const mid = (lo + hi) >> 1;
    sort(lo, mid); sort(mid, hi);
    const aux = a.slice(lo, hi);
    let i = 0, j = mid - lo, k = lo;
    const L = mid - lo, H = hi - lo;
    while (i < L && j < H) {
      cmp++;
      if (aux[i] <= aux[j]) a[k++] = aux[i++]; else a[k++] = aux[j++];
      swp++;
    }
    while (i < L) { a[k++] = aux[i++]; swp++; }
    while (j < H) { a[k++] = aux[j++]; swp++; }
  };
  sort(0, n);
  return { final: a, cmp, swp };
}

export function quick(o = {}) {
  const a = makeArray(o), n = a.length, pivot = o.pivot || "last";
  let cmp = 0, swp = 0;
  const part = (lo, hi) => {
    if (pivot === "middle") {
      const m = (lo + hi) >> 1;
      if (m !== hi) { [a[m], a[hi]] = [a[hi], a[m]]; swp++; }
    }
    const pv = a[hi];
    let i = lo - 1;
    for (let j = lo; j < hi; j++) {
      cmp++;
      if (a[j] <= pv) { i++; if (i !== j) { [a[i], a[j]] = [a[j], a[i]]; swp++; } }
    }
    const p = i + 1;
    if (p !== hi) { [a[p], a[hi]] = [a[hi], a[p]]; swp++; }
    return p;
  };
  const sort = (lo, hi) => {
    if (lo >= hi) return;
    const p = part(lo, hi);
    sort(lo, p - 1); sort(p + 1, hi);
  };
  sort(0, n - 1);
  return { final: a, cmp, swp };
}

export function heap(o = {}) {
  const a = makeArray(o), n = a.length;
  let cmp = 0, swp = 0;
  const sift = (i, size) => {
    for (;;) {
      const l = 2 * i + 1, r = 2 * i + 2;
      if (l >= size) return;
      let big = i;
      cmp++; if (a[l] > a[big]) big = l;
      if (r < size) { cmp++; if (a[r] > a[big]) big = r; }
      if (big === i) return;
      [a[i], a[big]] = [a[big], a[i]]; swp++;
      i = big;
    }
  };
  for (let i = (n >> 1) - 1; i >= 0; i--) sift(i, n);
  for (let end = n - 1; end > 0; end--) { [a[0], a[end]] = [a[end], a[0]]; swp++; sift(0, end); }
  return { final: a, cmp, swp };
}

export function radix(o = {}) {
  let a = makeArray(o);
  const n = a.length, digits = Math.max(1, String(Math.max(...a)).length);
  let swp = 0, place = 1;
  for (let d = 0; d < digits; d++) {
    const b = Array.from({ length: 10 }, () => []);
    for (const v of a) { b[Math.floor(v / place) % 10].push(v); swp++; }
    a = b.flat(); swp += n; place *= 10;
  }
  return { final: a, cmp: 0, swp };
}

function target(a, t, seed) {
  if (t && t > 0) return t | 0;
  return a[new Rng(seed + 101).below(a.length)];
}

export function linear(o = {}) {
  const a = makeArray(o), x = target(a, o.target, o.seed ?? 7);
  let cmp = 0, index = -1;
  for (let i = 0; i < a.length; i++) { cmp++; if (a[i] === x) { index = i; break; } }
  return { index, cmp, target: x };
}

export function binary(o = {}) {
  const a = makeArray({ size: 12, ...o }).sort((p, q) => p - q), x = target(a, o.target, o.seed ?? 7);
  let lo = 0, hi = a.length - 1, cmp = 0, index = -1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    cmp++;
    if (a[mid] === x) { index = mid; break; }
    if (a[mid] < x) lo = mid + 1; else hi = mid - 1;
  }
  return { index, cmp, target: x, array: a };
}

// ------------------------------------------------------------------ data structures
const WORDS = {
  push: "push", ekle: "push", enqueue: "push", add: "push", put: "push", pop: "pop", "çıkar": "pop", cikar: "pop",
  dequeue: "pop", al: "pop", remove: "pop", peek: "peek", bak: "peek", top: "peek", front: "peek",
  append: "append", sona: "append", prepend: "prepend", "başa": "prepend", basa: "prepend", insert: "insert",
  araya: "insert", find: "find", bul: "find", ara: "find", delete: "delete", sil: "delete", reverse: "reverse",
  ters: "reverse", "çevir": "reverse",
};
const NEED = { push: 1, append: 1, prepend: 1, find: 1, delete: 1, insert: 2 };
export const STACK_OPS = "push 5, push 8, push 3, peek, pop, push 7, push 1, pop, pop, pop, pop, pop";
export const LIST_OPS = "append 4, append 7, prepend 2, append 9, insert 2 5, find 9, delete 7, reverse";

export function parseOps(text, allowed) {
  const out = [];
  for (const chunk of String(text).replace(/;/g, ",").replace(/\n/g, ",").split(",")) {
    const words = chunk.trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (!words.length) continue;
    const op = WORDS[words[0]];
    if (!op || !allowed.includes(op)) throw new Error("ops_bad");
    const nums = words.slice(1).map((w) => Math.trunc(Number(w)));
    if (nums.some((v) => Number.isNaN(v)) || nums.length !== (NEED[op] || 0) || nums.some((v) => Math.abs(v) > 999))
      throw new Error("ops_bad");
    out.push([op, ...nums]);
  }
  if (!out.length) throw new Error("ops_bad");
  return out.slice(0, 30);
}

export function stackqueue({ mode = "stack", ops = "" } = {}) {
  const items = [], out = [];
  for (const op of parseOps(ops || STACK_OPS, ["push", "pop", "peek"])) {
    if (op[0] === "push") items.push(op[1]);
    else if (op[0] === "pop" && items.length) out.push(mode === "stack" ? items.pop() : items.shift());
  }
  return { items, out };
}

export function linkedlist({ ops = "" } = {}) {
  let list = [];
  for (const op of parseOps(ops || LIST_OPS, ["append", "prepend", "insert", "find", "delete", "reverse"])) {
    if (op[0] === "append") list.push(op[1]);
    else if (op[0] === "prepend") list.unshift(op[1]);
    else if (op[0] === "insert") list.splice(Math.max(0, Math.min(op[1], list.length)), 0, op[2]);
    else if (op[0] === "delete") { const i = list.indexOf(op[1]); if (i >= 0) list.splice(i, 1); }
    else if (op[0] === "reverse") list = list.reverse();
  }
  return { values: list };
}

export function distinctKeys(n, seed, lo = 10, span = 90) {
  const r = new Rng(seed), out = [];
  let guard = 0;
  while (out.length < n && guard < 10000) {
    const v = lo + r.below(span);
    guard++;
    if (!out.includes(v)) out.push(v);
  }
  return out;
}

function keysOf(array, size, seed, max) {
  if (array && String(array).trim()) return [...new Set(parseArray(array))];
  return distinctKeys(Math.max(2, Math.min(max, size | 0)), seed);
}

export function bst({ size = 9, seed = 5, array = "", find = 0, remove = 0 } = {}) {
  const keys = keysOf(array, size, seed, 15);
  const t = new Map();
  let root = null;
  for (const key of keys) {
    if (root === null) { root = key; t.set(key, { l: null, r: null }); continue; }
    let c = root;
    for (;;) {
      const side = key < c ? "l" : "r";
      if (t.get(c)[side] === null) { t.get(c)[side] = key; t.set(key, { l: null, r: null }); break; }
      c = t.get(c)[side];
    }
  }
  const gone = remove && remove > 0 ? remove
    : (keys.find((k) => t.get(k).l !== null && t.get(k).r !== null) ?? root);
  let parent = null, c = root;
  while (c !== null && c !== gone) { parent = c; c = gone < c ? t.get(c).l : t.get(c).r; }
  if (c !== null) {
    const node = t.get(c);
    const relink = (p, old, nw) => {
      if (p === null) root = nw;
      else if (t.get(p).l === old) t.get(p).l = nw;
      else t.get(p).r = nw;
    };
    if (node.l !== null && node.r !== null) {
      let sp = c, s = node.r;
      while (t.get(s).l !== null) { sp = s; s = t.get(s).l; }
      if (sp === c) t.get(sp).r = t.get(s).r; else t.get(sp).l = t.get(s).r;
      t.set(s, { l: t.get(c).l, r: t.get(c).r });
      relink(parent, c, s);
      t.delete(c);
    } else {
      relink(parent, c, node.l !== null ? node.l : node.r);
      t.delete(c);
    }
  }
  const inorder = [];
  const walk = (x) => { if (x !== null) { walk(t.get(x).l); inorder.push(x); walk(t.get(x).r); } };
  walk(root);
  const height = (x) => (x === null ? 0 : 1 + Math.max(height(t.get(x).l), height(t.get(x).r)));
  return { inorder, height: height(root), root };
}

export function hashtable({ size = 8, seed = 11, array = "", buckets = 7, method = "chain" } = {}) {
  let keys = keysOf(array, size, seed, 14);
  const m = Math.max(3, Math.min(13, buckets | 0));
  let collisions = 0, probes = 0, table;
  if (method === "probe") {
    keys = keys.slice(0, m);
    table = Array(m).fill(null);
    for (const k of keys) {
      let b = k % m;
      while (table[b] !== null) { collisions++; probes++; b = (b + 1) % m; }
      table[b] = k;
    }
  } else {
    table = Array.from({ length: m }, () => []);
    for (const k of keys) { if (table[k % m].length) collisions++; table[k % m].push(k); }
  }
  return { table, collisions, probes };
}

// ------------------------------------------------------------------ graphs
export const GRAPHS = {
  city: [["A", "B", 4], ["A", "C", 2], ["B", "C", 1], ["B", "D", 5], ["C", "D", 8], ["C", "H", 10], ["D", "E", 3],
         ["D", "F", 6], ["D", "H", 2], ["E", "G", 4], ["F", "G", 1], ["H", "F", 3], ["B", "E", 11]],
  tree: [["A", "B", 3], ["A", "C", 2], ["B", "D", 4], ["B", "E", 1], ["C", "F", 5], ["C", "G", 2], ["E", "H", 2],
         ["E", "I", 6], ["F", "I", 1]],
  web: [["A", "B", 7], ["A", "E", 3], ["B", "C", 2], ["B", "F", 6], ["C", "D", 4], ["C", "F", 3], ["D", "G", 5],
        ["E", "F", 4], ["E", "H", 6], ["F", "G", 2], ["F", "I", 5], ["G", "J", 3], ["H", "I", 2], ["I", "J", 8],
        ["A", "F", 9], ["D", "J", 12]],
};
export const DAGS = {
  courses: [["D", "F", 1], ["D", "B", 1], ["A", "B", 1], ["A", "H", 1], ["F", "C", 1], ["B", "C", 1], ["B", "G", 1],
            ["H", "G", 1], ["C", "E", 1], ["G", "E", 1]],
  dress: [["B", "E", 1], ["A", "E", 1], ["A", "C", 1], ["E", "H", 1], ["E", "D", 1], ["C", "F", 1], ["H", "G", 1],
          ["D", "G", 1], ["D", "F", 1]],
  cycle: [["A", "B", 1], ["A", "C", 1], ["B", "D", 1], ["D", "E", 1], ["E", "B", 1], ["C", "F", 1]],
};

const byStr = (a, b) => (a < b ? -1 : a > b ? 1 : 0);

export function graph(name, directed = false) {
  const edges = (directed ? DAGS[name] || DAGS.courses : GRAPHS[name] || GRAPHS.city);
  const nodes = [...new Set(edges.flatMap(([u, v]) => [u, v]))].sort(byStr);
  const adj = Object.fromEntries(nodes.map((u) => [u, []]));
  for (const [u, v, w] of edges) {
    adj[u].push([v, w]);
    if (!directed) adj[v].push([u, w]);
  }
  for (const u of nodes) adj[u].sort((p, q) => byStr(p[0], q[0]) || p[1] - q[1]);
  return { nodes, adj, edges };
}

export function bfs({ graph: name = "tree", start = "A" } = {}) {
  const g = graph(name), s = g.nodes.includes(start) ? start : g.nodes[0];
  const seen = new Set([s]), q = [s], dist = { [s]: 0 }, order = [];
  while (q.length) {
    const u = q.shift();
    order.push(u);
    for (const [v] of g.adj[u]) if (!seen.has(v)) { seen.add(v); q.push(v); dist[v] = dist[u] + 1; }
  }
  return { order, dist };
}

export function dfs({ graph: name = "tree", start = "A" } = {}) {
  const g = graph(name), s = g.nodes.includes(start) ? start : g.nodes[0];
  const seen = new Set(), order = [], finish = [];
  const visit = (u) => {
    seen.add(u); order.push(u);
    for (const [v] of g.adj[u]) if (!seen.has(v)) visit(v);
    finish.push(u);
  };
  visit(s);
  return { order, finish };
}

export function dijkstra({ graph: name = "city", start = "A", target: tgt = "G" } = {}) {
  const g = graph(name), s = g.nodes.includes(start) ? start : g.nodes[0];
  const t = g.nodes.includes(tgt) ? tgt : g.nodes[g.nodes.length - 1];
  const INF = 1e9, dist = Object.fromEntries(g.nodes.map((u) => [u, INF])), prev = { [s]: null }, done = new Set();
  dist[s] = 0;
  for (;;) {
    const cand = g.nodes.filter((u) => !done.has(u) && dist[u] < INF);
    if (!cand.length) break;
    const u = cand.reduce((b, x) => (dist[x] < dist[b] || (dist[x] === dist[b] && x < b) ? x : b));
    for (const [v, w] of g.adj[u]) {
      if (done.has(v)) continue;
      if (dist[u] + w < dist[v]) { dist[v] = dist[u] + w; prev[v] = u; }
    }
    done.add(u);
  }
  const path = [];
  if (dist[t] < INF) for (let x = t; x !== null && x !== undefined; x = prev[x]) path.unshift(x);
  return { dist: Object.fromEntries(g.nodes.map((u) => [u, dist[u] < INF ? dist[u] : null])), path };
}

export function mst({ graph: name = "city" } = {}) {
  const g = graph(name);
  const parent = Object.fromEntries(g.nodes.map((u) => [u, u]));
  const find = (x) => { while (parent[x] !== x) x = parent[x]; return x; };
  const edges = [...g.edges].sort((p, q) => p[2] - q[2] || byStr(p[0], q[0]) || byStr(p[1], q[1]));
  const tree = [];
  let total = 0;
  for (const [u, v, w] of edges) {
    const ru = find(u), rv = find(v);
    if (ru === rv) continue;
    parent[rv] = ru; total += w; tree.push([u, v]);
    if (tree.length === g.nodes.length - 1) break;
  }
  return { tree, total };
}

export function topo({ graph: name = "courses" } = {}) {
  const g = graph(name, true);
  const indeg = Object.fromEntries(g.nodes.map((u) => [u, 0]));
  for (const [, v] of g.edges) indeg[v]++;
  const q = g.nodes.filter((u) => indeg[u] === 0), order = [];
  while (q.length) {
    const u = q.shift();
    order.push(u);
    for (const [v] of g.adj[u]) { indeg[v]--; if (indeg[v] === 0) q.push(v); }
  }
  return { order };
}

export const COLS = 14, ROWS = 9;
export const MAZES = {
  open: [],
  wall: [...Array.from({ length: 7 }, (_, y) => [6, y]), ...Array.from({ length: 7 }, (_, y) => [9, y + 2])],
  maze: [...Array.from({ length: 6 }, (_, y) => [3, y]), ...Array.from({ length: 6 }, (_, y) => [6, y + 3]),
         ...Array.from({ length: 6 }, (_, y) => [9, y]), ...Array.from({ length: 5 }, (_, y) => [11, y + 4]), [4, 7], [5, 7]],
  rooms: [...Array.from({ length: 14 }, (_, x) => [x, 4]).filter(([x]) => x !== 2 && x !== 10),
          ...Array.from({ length: 9 }, (_, y) => [7, y]).filter(([, y]) => y !== 2 && y !== 6)],
};

export function astar({ maze = "wall", heuristic = "manhattan" } = {}) {
  const S = [1, 4], G = [12, 4], key = (c) => c[0] + "," + c[1];
  const walls = new Set((MAZES[maze] || MAZES.wall).map(key));
  walls.delete(key(S)); walls.delete(key(G));
  const h = (c) => (heuristic === "manhattan" ? Math.abs(c[0] - G[0]) + Math.abs(c[1] - G[1]) : 0);
  const g = new Map([[key(S), 0]]), prev = new Map([[key(S), null]]), closed = new Set();
  const open = [[h(S), h(S), 0, S]];
  let cnt = 1, found = false;
  const less = (p, q) => p[0] - q[0] || p[1] - q[1] || p[2] - q[2];
  while (open.length) {
    let bi = 0;
    for (let i = 1; i < open.length; i++) if (less(open[i], open[bi]) < 0) bi = i;
    const [, , , c] = open.splice(bi, 1)[0];
    if (closed.has(key(c))) continue;
    closed.add(key(c));
    if (c[0] === G[0] && c[1] === G[1]) { found = true; break; }
    for (const [dx, dy] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) {
      const n = [c[0] + dx, c[1] + dy];
      if (n[0] < 0 || n[0] >= COLS || n[1] < 0 || n[1] >= ROWS || walls.has(key(n)) || closed.has(key(n))) continue;
      const ng = g.get(key(c)) + 1;
      if (ng < (g.has(key(n)) ? g.get(key(n)) : 1e9)) {
        g.set(key(n), ng); prev.set(key(n), key(c));
        open.push([ng + h(n), h(n), cnt++, n]);
      }
    }
  }
  let length = -1;
  if (found) { length = 0; for (let x = key(G); prev.get(x) !== null; x = prev.get(x)) length++; }
  return { length, expanded: closed.size };
}

// ------------------------------------------------------------------ dynamic programming
export function fib({ n = 6, method = "memo" } = {}) {
  n = Math.max(2, Math.min(12, n | 0));
  if (method === "naive") n = Math.min(n, 7);
  if (method === "table") {
    const t = [0, 1];
    for (let i = 2; i <= n; i++) t[i] = t[i - 1] + t[i - 2];
    return { value: t[n], calls: 0 };
  }
  const memo = new Map();
  let calls = 0;
  const f = (k) => {
    calls++;
    if (method === "memo" && memo.has(k)) return memo.get(k);
    if (k < 2) { if (method === "memo") memo.set(k, k); return k; }
    const v = f(k - 1) + f(k - 2);
    if (method === "memo") memo.set(k, v);
    return v;
  };
  const value = f(n);
  return { value, calls };
}

export const ITEMS = { camp: [[1, 1], [3, 4], [4, 5], [5, 7]], gold: [[2, 3], [3, 4], [4, 5], [5, 8], [9, 10]],
                       small: [[2, 3], [3, 4], [4, 6]] };

export function knapsack({ items = "camp", capacity = 7 } = {}) {
  const it = ITEMS[items] || ITEMS.camp, W = Math.max(1, Math.min(12, capacity | 0)), n = it.length;
  const T = Array.from({ length: n + 1 }, () => Array(W + 1).fill(0));
  for (let i = 1; i <= n; i++) {
    const [wi, vi] = it[i - 1];
    for (let w = 1; w <= W; w++) T[i][w] = wi > w ? T[i - 1][w] : Math.max(T[i - 1][w], T[i - 1][w - wi] + vi);
  }
  const take = [];
  for (let i = n, w = W; i > 0; i--) if (T[i][w] !== T[i - 1][w]) { take.push(i); w -= it[i - 1][0]; }
  return { value: T[n][W], take: take.sort((p, q) => p - q) };
}

function clean(text, def) {
  const t = [...String(text ?? "").trim()].filter((ch) => !/\s/.test(ch)).join("");
  return [...(t || def)].slice(0, 12).join("");
}

export function lcs({ a = "ABCBDAB", b = "BDCABA" } = {}) {
  a = clean(a, "ABCBDAB"); b = clean(b, "BDCABA");
  const A = [...a], B = [...b], n = A.length, m = B.length;
  const T = Array.from({ length: n + 1 }, () => Array(m + 1).fill(0));
  for (let i = 1; i <= n; i++)
    for (let j = 1; j <= m; j++)
      T[i][j] = A[i - 1] === B[j - 1] ? T[i - 1][j - 1] + 1 : Math.max(T[i - 1][j], T[i][j - 1]);
  const out = [];
  for (let i = n, j = m; i > 0 && j > 0;) {
    if (A[i - 1] === B[j - 1]) { out.unshift(A[i - 1]); i--; j--; }
    else if (T[i - 1][j] >= T[i][j - 1]) i--;
    else j--;
  }
  return { lcs: out.join(""), length: T[n][m] };
}

export function editdist({ a = "kitten", b = "sitting" } = {}) {
  a = clean(a, "kitten"); b = clean(b, "sitting");
  const A = [...a], B = [...b], n = A.length, m = B.length;
  const T = Array.from({ length: n + 1 }, (_, i) => Array.from({ length: m + 1 }, (_, j) => (i === 0 ? j : j === 0 ? i : 0)));
  for (let i = 1; i <= n; i++)
    for (let j = 1; j <= m; j++)
      T[i][j] = Math.min(T[i - 1][j] + 1, T[i][j - 1] + 1, T[i - 1][j - 1] + (A[i - 1] === B[j - 1] ? 0 : 1));
  const ops = [];
  let i = n, j = m;
  while (i > 0 || j > 0) {
    if (i > 0 && j > 0 && A[i - 1] === B[j - 1] && T[i][j] === T[i - 1][j - 1]) { i--; j--; continue; }
    if (i > 0 && j > 0 && T[i][j] === T[i - 1][j - 1] + 1) { ops.push(`${A[i - 1]}→${B[j - 1]}`); i--; j--; }
    else if (i > 0 && T[i][j] === T[i - 1][j] + 1) { ops.push(`−${A[i - 1]}`); i--; }
    else { ops.push(`+${B[j - 1]}`); j--; }
  }
  return { distance: T[n][m], ops: ops.reverse() };
}

// ------------------------------------------------------------------ recursion, backtracking, strings
export function hanoi({ disks = 3 } = {}) {
  const n = Math.max(1, Math.min(6, disks | 0));
  let moves = 0;
  const solve = (k) => { if (k === 0) return; solve(k - 1); moves++; solve(k - 1); };
  solve(n);
  return { moves };
}

export function nqueens({ board = 4 } = {}) {
  const n = Math.max(4, Math.min(8, board | 0)), b = Array(n).fill(-1);
  let tries = 0, backs = 0;
  const ok = (r, c) => { for (let rr = 0; rr < r; rr++) if (b[rr] === c || Math.abs(b[rr] - c) === r - rr) return false; return true; };
  const place = (r) => {
    if (r === n) return true;
    for (let c = 0; c < n; c++) {
      tries++;
      if (!ok(r, c)) continue;
      b[r] = c;
      if (place(r + 1)) return true;
      b[r] = -1; backs++;
    }
    return false;
  };
  place(0);
  return { board: b, tries, backs };
}

export function kmp({ text = "ABABDABACDABABCABAB", pattern = "ABABCABAB" } = {}) {
  let T = [...String(text ?? "")].filter((ch) => !/\s/.test(ch)).slice(0, 30);
  if (!T.length) T = [..."ABABDABACDABABCABAB"];
  const P = [...clean(pattern, "ABABCABAB")], m = P.length, lps = Array(m).fill(0);
  let cmp = 0, k = 0, q = 1;
  while (q < m) {
    cmp++;
    if (P[q] === P[k]) { k++; lps[q] = k; q++; }
    else if (k > 0) k = lps[k - 1];
    else { lps[q] = 0; q++; }
  }
  const found = [];
  let i = 0, j = 0;
  while (i < T.length) {
    cmp++;
    if (T[i] === P[j]) { i++; j++; if (j === m) { found.push(i - m); j = lps[m - 1]; } }
    else if (j > 0) j = lps[j - 1];
    else i++;
  }
  return { lps, found, cmp };
}

// ------------------------------------------------------------------ v0.0.2: sixteen more algorithms
export function shell(o = {}) {
  const a = makeArray({ size: 12, ...o }), n = a.length;
  let cmp = 0, swp = 0;
  for (let gap = Math.floor(n / 2); gap > 0; gap = Math.floor(gap / 2)) {
    for (let i = gap; i < n; i++) {
      for (let j = i; j >= gap; j -= gap) {
        cmp++;
        if (!(a[j - gap] > a[j])) break;
        [a[j - gap], a[j]] = [a[j], a[j - gap]];
        swp++;
      }
    }
  }
  return { final: a, cmp, swp };
}

export function makeSmallArray({ size = 10, seed = 7, array = "", order = "random" } = {}) {
  if (array && String(array).trim()) {
    const a = parseArray(array);
    if (Math.max(...a) - Math.min(...a) > 20) throw new Error("arr_span");
    return a;
  }
  const n = Math.max(2, Math.min(20, size | 0));
  const r = new Rng(seed);
  const a = Array.from({ length: n }, () => r.below(10));
  if (order === "sorted") a.sort((p, q) => p - q);
  else if (order === "reversed") a.sort((p, q) => q - p);
  return a;
}

export function counting(o = {}) {
  const a = makeSmallArray(o), n = a.length;
  const lo = Math.min(...a), k = Math.max(...a) - lo + 1;
  const c = Array(k).fill(0), out = Array(n).fill(null);
  let swp = 0;
  for (const v of a) { c[v - lo]++; swp++; }
  for (let j = 1; j < k; j++) c[j] += c[j - 1];
  for (let i = n - 1; i >= 0; i--) { c[a[i] - lo]--; out[c[a[i] - lo]] = a[i]; swp++; }
  return { final: out, cmp: 0, swp };
}

export function avl({ size = 9, seed = 5, array = "", order = "sorted" } = {}) {
  let keys;
  if (array && String(array).trim()) keys = [...new Set(parseArray(array))];
  else {
    keys = distinctKeys(Math.max(2, Math.min(15, size | 0)), seed);
    if (order === "sorted") keys.sort((p, q) => p - q);
  }
  const T = new Map();
  let root = null, rot = 0;
  const h = (x) => (x === null ? 0 : T.get(x).h);
  const fix = (x) => { T.get(x).h = 1 + Math.max(h(T.get(x).l), h(T.get(x).r)); };
  const bf = (x) => h(T.get(x).l) - h(T.get(x).r);
  const rotR = (y) => { const x = T.get(y).l; T.get(y).l = T.get(x).r; T.get(x).r = y; fix(y); fix(x); return x; };
  const rotL = (x) => { const y = T.get(x).r; T.get(x).r = T.get(y).l; T.get(y).l = x; fix(x); fix(y); return y; };
  const relink = (p, old, nw) => {
    if (p === null) root = nw;
    else if (T.get(p).l === old) T.get(p).l = nw;
    else T.get(p).r = nw;
  };
  for (const key of keys) {
    const path = [];
    let c = root;
    while (c !== null) { path.push(c); c = key < c ? T.get(c).l : T.get(c).r; }
    T.set(key, { l: null, r: null, h: 1 });
    if (!path.length) root = key;
    else if (key < path[path.length - 1]) T.get(path[path.length - 1]).l = key;
    else T.get(path[path.length - 1]).r = key;
    for (let d = path.length - 1; d >= 0; d--) {
      const x = path[d], parent = d > 0 ? path[d - 1] : null;
      fix(x);
      const b = bf(x);
      if (Math.abs(b) <= 1) continue;
      rot++;
      let top;
      if (b > 1 && key < T.get(x).l) top = rotR(x);
      else if (b < -1 && key > T.get(x).r) top = rotL(x);
      else if (b > 1) { T.get(x).l = rotL(T.get(x).l); top = rotR(x); }
      else { T.get(x).r = rotR(T.get(x).r); top = rotL(x); }
      relink(parent, x, top);
      break;
    }
  }
  const ino = [];
  const walk = (x) => { if (x === null) return; walk(T.get(x).l); ino.push(x); walk(T.get(x).r); };
  walk(root);
  return { inorder: ino, height: h(root), root, rotations: rot };
}

export function parseWords(text, def) {
  const words = String(text || def).replace(/;/g, ",").split(",").map((w) => w.trim().toLowerCase()).filter(Boolean);
  if (!words.length || words.some((w) => [...w].length > 12 || !/^\p{L}+$/u.test(w))) throw new Error("words_bad");
  return words.slice(0, 12);
}

export function trie({ words = "", find = "" } = {}) {
  const ws = parseWords(words, "car, cat, cart, care, dog, do, dot");
  const qs = parseWords(find, "cat, ca, cow, dot");
  const nodes = [{ kids: new Map(), end: false }];
  for (const w of ws) {
    let c = 0;
    for (const ch of w) {
      if (!nodes[c].kids.has(ch)) { nodes.push({ kids: new Map(), end: false }); nodes[c].kids.set(ch, nodes.length - 1); }
      c = nodes[c].kids.get(ch);
    }
    nodes[c].end = true;
  }
  const results = qs.map((q) => {
    let c = 0;
    for (const ch of q) {
      if (!nodes[c].kids.has(ch)) return "none";
      c = nodes[c].kids.get(ch);
    }
    return nodes[c].end ? "word" : "prefix";
  });
  return { nodes: nodes.length - 1, results };
}

const UF_WORDS = { union: "union", "birleştir": "union", birlestir: "union", find: "find", bul: "find" };

export function parseUf(text, n) {
  const out = [];
  for (const chunk of String(text || "union 0 1, union 2 3, union 1 3, find 3, union 4 5, union 6 7, union 5 7, find 7, union 3 7, find 6")
    .replace(/;/g, ",").split(",")) {
    const words = chunk.trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (!words.length) continue;
    const op = UF_WORDS[words[0]];
    const nums = words.slice(1).map((w) => (/^[+-]?\d+$/.test(w) ? parseInt(w, 10) : NaN));
    if (nums.some((v) => Number.isNaN(v))) throw new Error("ops_bad");
    if (!op || nums.length !== (op === "union" ? 2 : 1) || nums.some((v) => v < 0 || v >= n)) throw new Error("ops_bad");
    out.push([op, ...nums]);
  }
  if (!out.length) throw new Error("ops_bad");
  return out.slice(0, 20);
}

export function unionfind({ n = 8, ops = "" } = {}) {
  n = Math.max(2, Math.min(12, n | 0));
  const seq = parseUf(ops, n);
  const parent = Array.from({ length: n }, (_, i) => i), rank = Array(n).fill(0), finds = [];
  const find = (x) => {
    const path = [x];
    while (parent[path[path.length - 1]] !== path[path.length - 1]) path.push(parent[path[path.length - 1]]);
    const r = path[path.length - 1];
    for (const v of path.slice(0, -1)) parent[v] = r;
    return r;
  };
  for (const op of seq) {
    if (op[0] === "find") { finds.push(find(op[1])); continue; }
    let ra = find(op[1]), rb = find(op[2]);
    if (ra === rb) continue;
    if (rank[ra] < rank[rb]) [ra, rb] = [rb, ra];
    parent[rb] = ra;
    if (rank[ra] === rank[rb]) rank[ra]++;
  }
  return { parent, sets: parent.filter((p, i) => p === i).length, finds };
}

export const WDIGRAPHS = {
  neg: [["S", "A", 6], ["S", "B", 7], ["A", "C", 5], ["A", "D", -4], ["A", "B", 8], ["B", "C", -3], ["B", "D", 9],
        ["C", "A", -2], ["D", "E", 7], ["C", "E", 3], ["D", "S", 2]],
  negcycle: [["S", "A", 4], ["S", "B", 5], ["A", "C", 2], ["C", "B", -6], ["B", "A", 3], ["C", "D", 1]],
  five: [["A", "B", 3], ["A", "C", 8], ["A", "E", -4], ["B", "D", 1], ["B", "E", 7], ["C", "B", 4], ["D", "A", 2],
         ["D", "C", -5], ["E", "D", 6]],
};
const INF = 1e9;

function wdigraph(name) {
  const edges = WDIGRAPHS[name] || null;
  if (!edges) return graph(name, true);
  const nodes = [...new Set(edges.flatMap(([u, v]) => [u, v]))].sort(byStr);
  return { nodes, edges };
}

export function bellman({ graph: name = "neg", start = "S" } = {}) {
  const g = wdigraph(name), s = g.nodes.includes(start) ? start : g.nodes[0];
  const edges = [...g.edges].sort((p, q) => byStr(p[0], q[0]) || byStr(p[1], q[1]));
  const dist = Object.fromEntries(g.nodes.map((u) => [u, INF]));
  dist[s] = 0;
  let rounds = 0;
  for (let r = 1; r < g.nodes.length; r++) {
    rounds = r;
    let changed = false;
    for (const [u, v, w] of edges) {
      if (dist[u] >= INF) continue;
      if (dist[u] + w < dist[v]) { dist[v] = dist[u] + w; changed = true; }
    }
    if (!changed) break;
  }
  const bad = edges.some(([u, v, w]) => dist[u] < INF && dist[u] + w < dist[v]);
  const show = Object.fromEntries(g.nodes.map((u) => [u, dist[u] < INF ? dist[u] : null]));
  return { dist: show, neg_cycle: bad, rounds };
}

export function floyd({ graph: name = "five" } = {}) {
  const g = wdigraph(name), n = g.nodes.length, ix = Object.fromEntries(g.nodes.map((u, i) => [u, i]));
  const D = Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => (i === j ? 0 : INF)));
  for (const [u, v, w] of g.edges) D[ix[u]][ix[v]] = Math.min(D[ix[u]][ix[v]], w);
  for (let k = 0; k < n; k++)
    for (let i = 0; i < n; i++)
      for (let j = 0; j < n; j++) {
        if (i === j || i === k || j === k || D[i][k] >= INF || D[k][j] >= INF) continue;
        if (D[i][k] + D[k][j] < D[i][j]) D[i][j] = D[i][k] + D[k][j];
      }
  return { dist: D.map((row) => row.map((x) => (x >= INF ? null : x))) };
}

export function prim({ graph: name = "city", start = "A" } = {}) {
  const g = graph(name), s = g.nodes.includes(start) ? start : g.nodes[0];
  const key = Object.fromEntries(g.nodes.map((u) => [u, INF])), par = {}, intree = new Set(), tree = [];
  key[s] = 0;
  let total = 0;
  for (;;) {
    const cand = g.nodes.filter((u) => !intree.has(u) && key[u] < INF);
    if (!cand.length) break;
    const u = cand.reduce((b, x) => (key[x] < key[b] || (key[x] === key[b] && x < b) ? x : b));
    intree.add(u);
    total += key[u];
    if (par[u] !== undefined) tree.push([par[u], u]);
    for (const [v, w] of g.adj[u]) {
      if (intree.has(v)) continue;
      if (w < key[v]) { key[v] = w; par[v] = u; }
    }
  }
  return { tree, total };
}

export const COINS = { tricky: [1, 3, 4], euro: [1, 2, 5, 10], odd: [2, 5], lira: [1, 5, 10, 25] };

export function coins({ coins: set = "tricky", amount = 6 } = {}) {
  const cs = COINS[set] || COINS.tricky, A = Math.max(1, Math.min(30, amount | 0));
  const T = [0], use = [null];
  for (let x = 1; x <= A; x++) {
    let best = INF;
    for (const c of cs) {
      if (c > x) continue;
      const cand = T[x - c] >= INF ? INF : T[x - c] + 1;
      if (cand < best) { best = cand; use[x] = c; }
    }
    T[x] = best;
  }
  const pick = [];
  if (T[A] < INF) for (let x = A; x > 0; x -= use[x]) pick.push(use[x]);
  let g = 0, rest = A;
  for (const c of [...cs].sort((p, q) => q - p)) { g += Math.floor(rest / c); rest %= c; }
  return { min: T[A] < INF ? T[A] : -1, use: pick.sort((p, q) => q - p), greedy: rest === 0 ? g : -1 };
}

export function lis({ size = 10, seed = 7, array = "" } = {}) {
  const a = makeArray({ size, seed, array, order: "random" }), n = a.length;
  const L = Array(n).fill(1), P = Array(n).fill(-1);
  for (let i = 0; i < n; i++)
    for (let j = 0; j < i; j++)
      if (a[j] < a[i] && L[j] + 1 > L[i]) { L[i] = L[j] + 1; P[i] = j; }
  let best = 0;
  for (let k = 1; k < n; k++) if (L[k] > L[best]) best = k;
  const seq = [];
  for (let k = best; k !== -1; k = P[k]) seq.unshift(a[k]);
  return { length: L[best], seq };
}

export const CHAINS = { four: [10, 30, 5, 60, 10], five: [40, 20, 30, 10, 30, 15], clrs: [30, 35, 15, 5, 10, 20, 25] };

export function matrixchain({ dims = "four" } = {}) {
  const d = CHAINS[dims] || CHAINS.four, n = d.length - 1;
  const M = Array.from({ length: n }, () => Array(n).fill(0)), S = Array.from({ length: n }, () => Array(n).fill(0));
  for (let len = 2; len <= n; len++)
    for (let i = 0; i + len - 1 < n; i++) {
      const j = i + len - 1;
      let best = null;
      for (let k = i; k < j; k++) {
        const cost = M[i][k] + M[k + 1][j] + d[i] * d[k + 1] * d[j + 1];
        if (best === null || cost < best) { best = cost; M[i][j] = cost; S[i][j] = k; }
      }
    }
  const paren = (i, j) => (i === j ? `A${i + 1}` : `(${paren(i, S[i][j])}${paren(S[i][j] + 1, j)})`);
  return { cost: M[0][n - 1], order: paren(0, n - 1) };
}

export const PUZZLES = {
  mini: [".....412.2.44..1", 4, [2, 2]],
  six: ["..3.5.4..1.3......56...13..6.564..1.", 6, [2, 3]],
  classic: [".34.7.912.7...534....342..7..9.6...34268537.17.3.2..56.61537...28741..3.3452.....", 9, [3, 3]],
};

export function sudoku({ puzzle = "mini" } = {}) {
  const [text, n, [bh, bw]] = PUZZLES[puzzle] || PUZZLES.mini;
  const g = Array.from({ length: n }, (_, r) => [...text.slice(r * n, (r + 1) * n)].map((ch) => (ch === "." ? 0 : +ch)));
  const empties = [];
  for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (g[r][c] === 0) empties.push([r, c]);
  let tries = 0, backs = 0;
  const clash = (r, c, v) => {
    for (let k = 0; k < n; k++) if (g[r][k] === v || g[k][c] === v) return true;
    const r0 = Math.floor(r / bh) * bh, c0 = Math.floor(c / bw) * bw;
    for (let rr = r0; rr < r0 + bh; rr++) for (let cc = c0; cc < c0 + bw; cc++) if (g[rr][cc] === v) return true;
    return false;
  };
  const solve = (idx) => {
    if (idx === empties.length) return true;
    const [r, c] = empties[idx];
    for (let v = 1; v <= n; v++) {
      tries++;
      if (clash(r, c, v)) continue;
      g[r][c] = v;
      if (solve(idx + 1)) return true;
      g[r][c] = 0;
      backs++;
    }
    return false;
  };
  solve(0);
  return { grid: g, tries, backs };
}

function textOf(text, def, limit = 30) {
  const t = [...String(text ?? "")].filter((ch) => !/\s/.test(ch)).slice(0, limit);
  return t.length ? t : [...def];
}

export function rabinkarp({ text = "2359023141526739921", pattern = "31415", q = 13 } = {}) {
  const T = textOf(text, "2359023141526739921"), P = textOf(pattern, "31415", 12);
  q = q | 0;
  const digits = T.every((ch) => /[0-9]/.test(ch)) && P.every((ch) => /[0-9]/.test(ch));
  const d = digits ? 10 : 256;
  const code = (ch) => (digits ? +ch : ch.codePointAt(0) % 256);
  const mod = (x) => ((x % q) + q) % q;
  const n = T.length, m = P.length;
  if (m > n) return { found: [], hits: 0, spurious: 0 };
  let h = 1 % q;
  for (let k = 0; k < m - 1; k++) h = (h * d) % q;
  let ph = 0, th = 0;
  for (let k = 0; k < m; k++) { ph = (d * ph + code(P[k])) % q; th = (d * th + code(T[k])) % q; }
  const found = [];
  let hits = 0, spurious = 0;
  for (let s = 0; s <= n - m; s++) {
    if (th === ph) {
      hits++;
      let ok = true;
      for (let k = 0; k < m; k++) if (T[s + k] !== P[k]) { ok = false; break; }
      if (ok) found.push(s); else spurious++;
    }
    if (s < n - m) th = mod(d * (th - code(T[s]) * h) + code(T[s + m]));
  }
  return { found, hits, spurious };
}

export function boyermoore({ text = "HEREISASIMPLEEXAMPLE", pattern = "EXAMPLE" } = {}) {
  const T = textOf(text, "HEREISASIMPLEEXAMPLE"), P = textOf(pattern, "EXAMPLE", 12), n = T.length, m = P.length;
  const last = new Map();
  P.forEach((ch, k) => last.set(ch, k));
  const lastOf = (ch) => (last.has(ch) ? last.get(ch) : -1);
  let s = 0, cmp = 0, shifts = 0;
  const found = [];
  while (s <= n - m) {
    let j = m - 1;
    while (j >= 0) { cmp++; if (P[j] !== T[s + j]) break; j--; }
    let jump;
    if (j < 0) { found.push(s); jump = s + m < n ? m - lastOf(T[s + m]) : 1; }
    else jump = Math.max(1, j - lastOf(T[s + j]));
    s += jump;
    shifts++;
  }
  return { found, cmp, shifts };
}

export function sieve({ n = 60 } = {}) {
  n = Math.max(10, Math.min(120, n | 0));
  const st = Array(n + 1).fill(null);
  st[0] = st[1] = false;
  let crossed = 0;
  for (let p = 2; p * p <= n; p++) {
    if (st[p] === false) continue;
    st[p] = true;
    for (let m = p * p; m <= n; m += p) if (st[m] !== false) { st[m] = false; crossed++; }
  }
  const primes = [];
  for (let k = 2; k <= n; k++) if (st[k] !== false) primes.push(k);
  return { primes, crossed };
}

export function makePoints(count = 12, seed = 4) {
  const r = new Rng(seed), pts = [];
  let guard = 0;
  while (pts.length < count && guard < 10000) {
    guard++;
    const p = [5 + r.below(91), 5 + r.below(91)];
    if (!pts.some((q) => q[0] === p[0] && q[1] === p[1])) pts.push(p);
  }
  return pts;
}

export function hull({ count = 12, seed = 4 } = {}) {
  const pts = makePoints(Math.max(3, Math.min(24, count | 0)), seed).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  let pops = 0;
  const chain = (seq) => {
    const st = [];
    for (const p of seq) {
      while (st.length >= 2 && cross(st[st.length - 2], st[st.length - 1], p) <= 0) { st.pop(); pops++; }
      st.push(p);
    }
    return st;
  };
  const lower = chain(pts), upper = chain([...pts].reverse());
  return { hull: [...lower.slice(0, -1), ...upper.slice(0, -1)], pops };
}

export const RUN = { bubble, selection, insertion, merge, quick, heap, radix, linear, binary, stackqueue, linkedlist,
                     bst, hashtable, bfs, dfs, dijkstra, astar, mst, topo, fib, knapsack, lcs, editdist, hanoi,
                     nqueens, kmp, shell, counting, avl, trie, unionfind, bellman, floyd, prim, coins, lis,
                     matrixchain, sudoku, rabinkarp, boyermoore, sieve, hull };

export function run(topic, params = {}) {
  const fn = RUN[topic];
  if (!fn) throw new Error(`unknown topic: ${topic}`);
  return fn(params);
}
