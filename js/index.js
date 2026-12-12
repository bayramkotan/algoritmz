// algoritmz for JavaScript: the same 26 algorithm runs as the Python desktop app.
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
  ["sort", ["bubble", "selection", "insertion", "merge", "quick", "heap", "radix"]],
  ["search", ["linear", "binary"]],
  ["ds", ["stackqueue", "linkedlist", "bst", "hashtable"]],
  ["graph", ["bfs", "dfs", "dijkstra", "astar", "mst", "topo"]],
  ["dp", ["fib", "knapsack", "lcs", "editdist"]],
  ["rec", ["hanoi", "nqueens", "kmp"]],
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

export const RUN = { bubble, selection, insertion, merge, quick, heap, radix, linear, binary, stackqueue, linkedlist,
                     bst, hashtable, bfs, dfs, dijkstra, astar, mst, topo, fib, knapsack, lcs, editdist, hanoi,
                     nqueens, kmp };

export function run(topic, params = {}) {
  const fn = RUN[topic];
  if (!fn) throw new Error(`unknown topic: ${topic}`);
  return fn(params);
}
