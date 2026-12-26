//! algoritmz for Rust: the same 42 algorithm runs as the Python desktop app.
//!
//! Every function returns the result of the desktop lesson (comparisons, swaps, visit orders,
//! tables, paths) as JSON, so the Python, JavaScript and Rust packages can be checked against
//! each other with `tests/golden.json`. Random inputs come from the same tiny generator (mulberry32).

use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, HashMap, HashSet};

pub mod frames;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

pub const CHAPTERS: [(&str, &[&str]); 8] = [
    ("sort", &["bubble", "selection", "insertion", "shell", "merge", "quick", "heap", "counting", "radix"]),
    ("search", &["linear", "binary"]),
    ("ds", &["stackqueue", "linkedlist", "bst", "avl", "trie", "hashtable", "unionfind"]),
    ("graph", &["bfs", "dfs", "dijkstra", "bellman", "floyd", "astar", "mst", "prim", "topo"]),
    ("dp", &["fib", "coins", "lis", "knapsack", "lcs", "editdist", "matrixchain"]),
    ("rec", &["hanoi", "nqueens", "sudoku"]),
    ("str", &["kmp", "rabinkarp", "boyermoore"]),
    ("math", &["sieve", "hull"]),
];

pub fn topics() -> Vec<&'static str> {
    CHAPTERS.iter().flat_map(|(_, k)| k.iter().copied()).collect()
}

// ------------------------------------------------------------------ random numbers
pub struct Rng {
    state: u32,
}

impl Rng {
    pub fn new(seed: u32) -> Self {
        Rng { state: seed }
    }
    pub fn next_u32(&mut self) -> u32 {
        self.state = self.state.wrapping_add(0x6D2B_79F5);
        let mut t = self.state;
        t = (t ^ (t >> 15)).wrapping_mul(t | 1);
        t ^= t.wrapping_add((t ^ (t >> 7)).wrapping_mul(t | 61));
        t ^ (t >> 14)
    }
    pub fn below(&mut self, n: u32) -> u32 {
        self.next_u32() % n
    }
}

// ------------------------------------------------------------------ parameters
/// Settings of a run, read from JSON (`{"size": 10, "order": "sorted"}`); missing keys take defaults.
pub struct P<'a>(pub &'a Value);

impl<'a> P<'a> {
    pub fn int(&self, k: &str, d: i64) -> i64 {
        match self.0.get(k) {
            Some(Value::Number(n)) => n.as_i64().unwrap_or(d),
            Some(Value::String(s)) => s.trim().parse().unwrap_or(d),
            _ => d,
        }
    }
    pub fn str(&self, k: &str, d: &str) -> String {
        match self.0.get(k) {
            Some(Value::String(s)) => s.clone(),
            Some(Value::Number(n)) => n.to_string(),
            _ => d.to_string(),
        }
    }
}

fn clamp(v: i64, lo: i64, hi: i64) -> i64 {
    v.max(lo).min(hi)
}

// ------------------------------------------------------------------ inputs
pub fn parse_array(text: &str) -> Result<Vec<i64>, String> {
    let t = text.replace([';', ','], " ");
    let mut out = Vec::new();
    for p in t.split_whitespace() {
        match p.parse::<f64>() {
            Ok(v) if v.is_finite() => out.push(v.trunc() as i64),
            _ => return Err("arr_bad".into()),
        }
    }
    if out.len() < 2 || out.len() > 20 {
        return Err("arr_len".into());
    }
    if out.iter().any(|&v| !(0..=999).contains(&v)) {
        return Err("arr_range".into());
    }
    Ok(out)
}

pub fn make_array(p: &P, default_size: i64) -> Result<Vec<i64>, String> {
    let text = p.str("array", "");
    if !text.trim().is_empty() {
        return parse_array(&text);
    }
    let n = clamp(p.int("size", default_size), 2, 20) as usize;
    let mut r = Rng::new(p.int("seed", 7) as u32);
    let order = p.str("order", "random");
    if order == "few" {
        return Ok((0..n).map(|_| 15 * (1 + r.below(5) as i64)).collect());
    }
    let mut v: Vec<i64> = (0..n).map(|_| 10 + r.below(90) as i64).collect();
    match order.as_str() {
        "sorted" => v.sort(),
        "reversed" => v.sort_by(|a, b| b.cmp(a)),
        "nearly" => {
            v.sort();
            for _ in 0..(n / 6).max(1) {
                let i = r.below(n as u32) as usize;
                let j = r.below(n as u32) as usize;
                v.swap(i, j);
            }
        }
        _ => {}
    }
    Ok(v)
}

fn sorted_result(a: Vec<i64>, cmp: i64, swp: i64) -> Value {
    json!({"final": a, "cmp": cmp, "swp": swp})
}

// ------------------------------------------------------------------ sorting
pub fn bubble(p: &P) -> Result<Value, String> {
    let mut a = make_array(p, 10)?;
    let n = a.len();
    let (mut cmp, mut swp) = (0, 0);
    for pass in 0..n - 1 {
        let mut swapped = false;
        for j in 0..n - 1 - pass {
            cmp += 1;
            if a[j] > a[j + 1] {
                a.swap(j, j + 1);
                swp += 1;
                swapped = true;
            }
        }
        if !swapped {
            break;
        }
    }
    Ok(sorted_result(a, cmp, swp))
}

pub fn selection(p: &P) -> Result<Value, String> {
    let mut a = make_array(p, 10)?;
    let n = a.len();
    let (mut cmp, mut swp) = (0, 0);
    for i in 0..n - 1 {
        let mut m = i;
        for j in i + 1..n {
            cmp += 1;
            if a[j] < a[m] {
                m = j;
            }
        }
        if m != i {
            a.swap(i, m);
            swp += 1;
        }
    }
    Ok(sorted_result(a, cmp, swp))
}

pub fn insertion(p: &P) -> Result<Value, String> {
    let mut a = make_array(p, 10)?;
    let (mut cmp, mut swp) = (0, 0);
    for i in 1..a.len() {
        let key = a[i];
        let mut j = i as i64 - 1;
        while j >= 0 {
            cmp += 1;
            if a[j as usize] <= key {
                break;
            }
            a[(j + 1) as usize] = a[j as usize];
            swp += 1;
            j -= 1;
        }
        a[(j + 1) as usize] = key;
        swp += 1;
    }
    Ok(sorted_result(a, cmp, swp))
}

fn merge_sort(a: &mut Vec<i64>, lo: usize, hi: usize, cmp: &mut i64, swp: &mut i64) {
    if hi - lo <= 1 {
        return;
    }
    let mid = (lo + hi) / 2;
    merge_sort(a, lo, mid, cmp, swp);
    merge_sort(a, mid, hi, cmp, swp);
    let aux: Vec<i64> = a[lo..hi].to_vec();
    let (l, h) = (mid - lo, hi - lo);
    let (mut i, mut j, mut k) = (0, l, lo);
    while i < l && j < h {
        *cmp += 1;
        if aux[i] <= aux[j] {
            a[k] = aux[i];
            i += 1;
        } else {
            a[k] = aux[j];
            j += 1;
        }
        *swp += 1;
        k += 1;
    }
    while i < l {
        a[k] = aux[i];
        i += 1;
        k += 1;
        *swp += 1;
    }
    while j < h {
        a[k] = aux[j];
        j += 1;
        k += 1;
        *swp += 1;
    }
}

pub fn merge(p: &P) -> Result<Value, String> {
    let mut a = make_array(p, 10)?;
    let (mut cmp, mut swp) = (0, 0);
    let n = a.len();
    merge_sort(&mut a, 0, n, &mut cmp, &mut swp);
    Ok(sorted_result(a, cmp, swp))
}

fn quick_sort(a: &mut Vec<i64>, lo: i64, hi: i64, middle: bool, cmp: &mut i64, swp: &mut i64) {
    if lo >= hi {
        return;
    }
    let (lo_u, hi_u) = (lo as usize, hi as usize);
    if middle {
        let m = (lo_u + hi_u) / 2;
        if m != hi_u {
            a.swap(m, hi_u);
            *swp += 1;
        }
    }
    let pv = a[hi_u];
    let mut i = lo - 1;
    for j in lo_u..hi_u {
        *cmp += 1;
        if a[j] <= pv {
            i += 1;
            if i as usize != j {
                a.swap(i as usize, j);
                *swp += 1;
            }
        }
    }
    let pi = (i + 1) as usize;
    if pi != hi_u {
        a.swap(pi, hi_u);
        *swp += 1;
    }
    quick_sort(a, lo, pi as i64 - 1, middle, cmp, swp);
    quick_sort(a, pi as i64 + 1, hi, middle, cmp, swp);
}

pub fn quick(p: &P) -> Result<Value, String> {
    let mut a = make_array(p, 10)?;
    let (mut cmp, mut swp) = (0, 0);
    let n = a.len() as i64;
    let middle = p.str("pivot", "last") == "middle";
    quick_sort(&mut a, 0, n - 1, middle, &mut cmp, &mut swp);
    Ok(sorted_result(a, cmp, swp))
}

fn sift(a: &mut [i64], mut i: usize, size: usize, cmp: &mut i64, swp: &mut i64) {
    loop {
        let (l, r) = (2 * i + 1, 2 * i + 2);
        if l >= size {
            return;
        }
        let mut big = i;
        *cmp += 1;
        if a[l] > a[big] {
            big = l;
        }
        if r < size {
            *cmp += 1;
            if a[r] > a[big] {
                big = r;
            }
        }
        if big == i {
            return;
        }
        a.swap(i, big);
        *swp += 1;
        i = big;
    }
}

pub fn heap(p: &P) -> Result<Value, String> {
    let mut a = make_array(p, 10)?;
    let n = a.len();
    let (mut cmp, mut swp) = (0, 0);
    for i in (0..n / 2).rev() {
        sift(&mut a, i, n, &mut cmp, &mut swp);
    }
    for end in (1..n).rev() {
        a.swap(0, end);
        swp += 1;
        sift(&mut a, 0, end, &mut cmp, &mut swp);
    }
    Ok(sorted_result(a, cmp, swp))
}

pub fn radix(p: &P) -> Result<Value, String> {
    let mut a = make_array(p, 10)?;
    let n = a.len() as i64;
    let digits = a.iter().max().unwrap().to_string().len().max(1);
    let (mut swp, mut place) = (0, 1);
    for _ in 0..digits {
        let mut b: Vec<Vec<i64>> = vec![Vec::new(); 10];
        for &v in &a {
            b[((v / place) % 10) as usize].push(v);
            swp += 1;
        }
        a = b.into_iter().flatten().collect();
        swp += n;
        place *= 10;
    }
    Ok(sorted_result(a, 0, swp))
}

fn target(a: &[i64], p: &P) -> i64 {
    let t = p.int("target", 0);
    if t > 0 {
        return t;
    }
    a[Rng::new((p.int("seed", 7) + 101) as u32).below(a.len() as u32) as usize]
}

pub fn linear(p: &P) -> Result<Value, String> {
    let a = make_array(p, 10)?;
    let x = target(&a, p);
    let (mut cmp, mut index) = (0, -1i64);
    for (i, &v) in a.iter().enumerate() {
        cmp += 1;
        if v == x {
            index = i as i64;
            break;
        }
    }
    Ok(json!({"index": index, "cmp": cmp, "target": x}))
}

pub fn binary(p: &P) -> Result<Value, String> {
    let mut a = make_array(p, 12)?;
    a.sort();
    let x = target(&a, p);
    let (mut lo, mut hi, mut cmp, mut index) = (0i64, a.len() as i64 - 1, 0, -1i64);
    while lo <= hi {
        let mid = (lo + hi) / 2;
        cmp += 1;
        let v = a[mid as usize];
        if v == x {
            index = mid;
            break;
        }
        if v < x {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    Ok(json!({"index": index, "cmp": cmp, "target": x, "array": a}))
}

// ------------------------------------------------------------------ data structures
pub const STACK_OPS: &str = "push 5, push 8, push 3, peek, pop, push 7, push 1, pop, pop, pop, pop, pop";
pub const LIST_OPS: &str = "append 4, append 7, prepend 2, append 9, insert 2 5, find 9, delete 7, reverse";

fn word(w: &str) -> Option<&'static str> {
    Some(match w {
        "push" | "ekle" | "enqueue" | "add" | "put" => "push",
        "pop" | "çıkar" | "cikar" | "dequeue" | "al" | "remove" => "pop",
        "peek" | "bak" | "top" | "front" => "peek",
        "append" | "sona" => "append",
        "prepend" | "başa" | "basa" => "prepend",
        "insert" | "araya" => "insert",
        "find" | "bul" | "ara" => "find",
        "delete" | "sil" => "delete",
        "reverse" | "ters" | "çevir" => "reverse",
        _ => return None,
    })
}

pub fn parse_ops(text: &str, allowed: &[&str]) -> Result<Vec<(String, Vec<i64>)>, String> {
    let mut out = Vec::new();
    let t = text.replace([';', '\n'], ",");
    for chunk in t.split(',') {
        let lower = chunk.trim().to_lowercase();
        let words: Vec<&str> = lower.split_whitespace().collect();
        if words.is_empty() {
            continue;
        }
        let op = word(words[0]).filter(|o| allowed.contains(o)).ok_or("ops_bad")?;
        let mut nums = Vec::new();
        for w in &words[1..] {
            let v: f64 = w.parse().map_err(|_| "ops_bad".to_string())?;
            nums.push(v.trunc() as i64);
        }
        let need = match op {
            "push" | "append" | "prepend" | "find" | "delete" => 1,
            "insert" => 2,
            _ => 0,
        };
        if nums.len() != need || nums.iter().any(|v| v.abs() > 999) {
            return Err("ops_bad".into());
        }
        out.push((op.to_string(), nums));
    }
    if out.is_empty() {
        return Err("ops_bad".into());
    }
    out.truncate(30);
    Ok(out)
}

pub fn stackqueue(p: &P) -> Result<Value, String> {
    let ops = p.str("ops", "");
    let stack = p.str("mode", "stack") != "queue";
    let mut items: Vec<i64> = Vec::new();
    let mut out: Vec<i64> = Vec::new();
    for (op, nums) in parse_ops(if ops.trim().is_empty() { STACK_OPS } else { &ops }, &["push", "pop", "peek"])? {
        if op == "push" {
            items.push(nums[0]);
        } else if op == "pop" && !items.is_empty() {
            out.push(if stack { items.pop().unwrap() } else { items.remove(0) });
        }
    }
    Ok(json!({"items": items, "out": out}))
}

pub fn linkedlist(p: &P) -> Result<Value, String> {
    let ops = p.str("ops", "");
    let mut list: Vec<i64> = Vec::new();
    let allowed = ["append", "prepend", "insert", "find", "delete", "reverse"];
    for (op, n) in parse_ops(if ops.trim().is_empty() { LIST_OPS } else { &ops }, &allowed)? {
        match op.as_str() {
            "append" => list.push(n[0]),
            "prepend" => list.insert(0, n[0]),
            "insert" => {
                let at = clamp(n[0], 0, list.len() as i64) as usize;
                list.insert(at, n[1]);
            }
            "delete" => {
                if let Some(i) = list.iter().position(|&v| v == n[0]) {
                    list.remove(i);
                }
            }
            "reverse" => list.reverse(),
            _ => {}
        }
    }
    Ok(json!({"values": list}))
}

pub fn distinct_keys(n: usize, seed: u32) -> Vec<i64> {
    let mut r = Rng::new(seed);
    let mut out: Vec<i64> = Vec::new();
    let mut guard = 0;
    while out.len() < n && guard < 10000 {
        let v = 10 + r.below(90) as i64;
        guard += 1;
        if !out.contains(&v) {
            out.push(v);
        }
    }
    out
}

fn keys_of(p: &P, size: i64, seed: i64, max: i64) -> Result<Vec<i64>, String> {
    let text = p.str("array", "");
    if !text.trim().is_empty() {
        let mut out: Vec<i64> = Vec::new();
        for v in parse_array(&text)? {
            if !out.contains(&v) {
                out.push(v);
            }
        }
        return Ok(out);
    }
    Ok(distinct_keys(clamp(p.int("size", size), 2, max) as usize, p.int("seed", seed) as u32))
}

#[derive(Clone, Copy)]
struct Node {
    l: Option<i64>,
    r: Option<i64>,
}

pub fn bst(p: &P) -> Result<Value, String> {
    let keys = keys_of(p, 9, 5, 15)?;
    let mut t: HashMap<i64, Node> = HashMap::new();
    let mut root: Option<i64> = None;
    for &key in &keys {
        match root {
            None => {
                root = Some(key);
                t.insert(key, Node { l: None, r: None });
            }
            Some(mut c) => loop {
                let left = key < c;
                let next = if left { t[&c].l } else { t[&c].r };
                match next {
                    Some(x) => c = x,
                    None => {
                        let n = t.get_mut(&c).unwrap();
                        if left {
                            n.l = Some(key)
                        } else {
                            n.r = Some(key)
                        }
                        t.insert(key, Node { l: None, r: None });
                        break;
                    }
                }
            },
        }
    }
    let remove = p.int("remove", 0);
    let gone = if remove > 0 {
        remove
    } else {
        keys.iter().copied().find(|k| t[k].l.is_some() && t[k].r.is_some()).unwrap_or(root.unwrap())
    };
    let (mut parent, mut c) = (None::<i64>, root);
    while let Some(x) = c {
        if x == gone {
            break;
        }
        parent = Some(x);
        c = if gone < x { t[&x].l } else { t[&x].r };
    }
    if let Some(c) = c {
        let node = t[&c];
        let relink = |t: &mut HashMap<i64, Node>, root: &mut Option<i64>, p: Option<i64>, old: i64, new: Option<i64>| {
            match p {
                None => *root = new,
                Some(pp) => {
                    let n = t.get_mut(&pp).unwrap();
                    if n.l == Some(old) {
                        n.l = new
                    } else {
                        n.r = new
                    }
                }
            }
        };
        if let (Some(_), Some(right)) = (node.l, node.r) {
            let (mut sp, mut s) = (c, right);
            while let Some(l) = t[&s].l {
                sp = s;
                s = l;
            }
            let sr = t[&s].r;
            if sp == c {
                t.get_mut(&sp).unwrap().r = sr;
            } else {
                t.get_mut(&sp).unwrap().l = sr;
            }
            let (cl, cr) = (t[&c].l, t[&c].r);
            t.insert(s, Node { l: cl, r: cr });
            relink(&mut t, &mut root, parent, c, Some(s));
            t.remove(&c);
        } else {
            let child = if node.l.is_some() { node.l } else { node.r };
            relink(&mut t, &mut root, parent, c, child);
            t.remove(&c);
        }
    }
    fn walk(t: &HashMap<i64, Node>, x: Option<i64>, out: &mut Vec<i64>) {
        if let Some(x) = x {
            walk(t, t[&x].l, out);
            out.push(x);
            walk(t, t[&x].r, out);
        }
    }
    fn height(t: &HashMap<i64, Node>, x: Option<i64>) -> i64 {
        match x {
            None => 0,
            Some(x) => 1 + height(t, t[&x].l).max(height(t, t[&x].r)),
        }
    }
    let mut ino = Vec::new();
    walk(&t, root, &mut ino);
    Ok(json!({"inorder": ino, "height": height(&t, root), "root": root}))
}

pub fn hashtable(p: &P) -> Result<Value, String> {
    let mut keys = keys_of(p, 8, 11, 14)?;
    let m = clamp(p.int("buckets", 7), 3, 13) as usize;
    let (mut collisions, mut probes) = (0, 0);
    if p.str("method", "chain") == "probe" {
        keys.truncate(m);
        let mut table: Vec<Option<i64>> = vec![None; m];
        for &k in &keys {
            let mut b = (k as usize) % m;
            while table[b].is_some() {
                collisions += 1;
                probes += 1;
                b = (b + 1) % m;
            }
            table[b] = Some(k);
        }
        Ok(json!({"table": table, "collisions": collisions, "probes": probes}))
    } else {
        let mut table: Vec<Vec<i64>> = vec![Vec::new(); m];
        for &k in &keys {
            let b = (k as usize) % m;
            if !table[b].is_empty() {
                collisions += 1;
            }
            table[b].push(k);
        }
        Ok(json!({"table": table, "collisions": collisions, "probes": probes}))
    }
}

// ------------------------------------------------------------------ graphs
type Edge = (&'static str, &'static str, i64);

pub fn edges(name: &str, directed: bool) -> Vec<Edge> {
    if directed {
        match name {
            "dress" => vec![("B", "E", 1), ("A", "E", 1), ("A", "C", 1), ("E", "H", 1), ("E", "D", 1), ("C", "F", 1),
                            ("H", "G", 1), ("D", "G", 1), ("D", "F", 1)],
            "cycle" => vec![("A", "B", 1), ("A", "C", 1), ("B", "D", 1), ("D", "E", 1), ("E", "B", 1), ("C", "F", 1)],
            _ => vec![("D", "F", 1), ("D", "B", 1), ("A", "B", 1), ("A", "H", 1), ("F", "C", 1), ("B", "C", 1),
                      ("B", "G", 1), ("H", "G", 1), ("C", "E", 1), ("G", "E", 1)],
        }
    } else {
        match name {
            "tree" => vec![("A", "B", 3), ("A", "C", 2), ("B", "D", 4), ("B", "E", 1), ("C", "F", 5), ("C", "G", 2),
                           ("E", "H", 2), ("E", "I", 6), ("F", "I", 1)],
            "web" => vec![("A", "B", 7), ("A", "E", 3), ("B", "C", 2), ("B", "F", 6), ("C", "D", 4), ("C", "F", 3),
                          ("D", "G", 5), ("E", "F", 4), ("E", "H", 6), ("F", "G", 2), ("F", "I", 5), ("G", "J", 3),
                          ("H", "I", 2), ("I", "J", 8), ("A", "F", 9), ("D", "J", 12)],
            _ => vec![("A", "B", 4), ("A", "C", 2), ("B", "C", 1), ("B", "D", 5), ("C", "D", 8), ("C", "H", 10),
                      ("D", "E", 3), ("D", "F", 6), ("D", "H", 2), ("E", "G", 4), ("F", "G", 1), ("H", "F", 3),
                      ("B", "E", 11)],
        }
    }
}

pub struct Graph {
    pub nodes: Vec<String>,
    pub adj: BTreeMap<String, Vec<(String, i64)>>,
    pub edges: Vec<Edge>,
}

pub fn graph(name: &str, directed: bool) -> Graph {
    let es = edges(name, directed);
    let mut nodes: Vec<String> = es.iter().flat_map(|e| [e.0.to_string(), e.1.to_string()]).collect();
    nodes.sort();
    nodes.dedup();
    let mut adj: BTreeMap<String, Vec<(String, i64)>> = nodes.iter().map(|u| (u.clone(), Vec::new())).collect();
    for &(u, v, w) in &es {
        adj.get_mut(u).unwrap().push((v.to_string(), w));
        if !directed {
            adj.get_mut(v).unwrap().push((u.to_string(), w));
        }
    }
    for l in adj.values_mut() {
        l.sort();
    }
    Graph { nodes, adj, edges: es }
}

fn start_of(g: &Graph, p: &P, key: &str, d: &str) -> String {
    let s = p.str(key, d);
    if g.nodes.contains(&s) {
        s
    } else {
        g.nodes[0].clone()
    }
}

pub fn bfs(p: &P) -> Result<Value, String> {
    let g = graph(&p.str("graph", "tree"), false);
    let s = start_of(&g, p, "start", "A");
    let mut seen: HashSet<String> = HashSet::from([s.clone()]);
    let mut q = std::collections::VecDeque::from([s.clone()]);
    let mut dist = Map::new();
    let mut d: HashMap<String, i64> = HashMap::from([(s.clone(), 0)]);
    dist.insert(s.clone(), json!(0));
    let mut order = Vec::new();
    while let Some(u) = q.pop_front() {
        order.push(u.clone());
        for (v, _) in &g.adj[&u] {
            if seen.insert(v.clone()) {
                q.push_back(v.clone());
                let dv = d[&u] + 1;
                d.insert(v.clone(), dv);
                dist.insert(v.clone(), json!(dv));
            }
        }
    }
    Ok(json!({"order": order, "dist": dist}))
}

pub fn dfs(p: &P) -> Result<Value, String> {
    let g = graph(&p.str("graph", "tree"), false);
    let s = start_of(&g, p, "start", "A");
    fn visit(g: &Graph, u: &str, seen: &mut HashSet<String>, order: &mut Vec<String>, finish: &mut Vec<String>) {
        seen.insert(u.to_string());
        order.push(u.to_string());
        for (v, _) in &g.adj[u] {
            if !seen.contains(v) {
                visit(g, v, seen, order, finish);
            }
        }
        finish.push(u.to_string());
    }
    let (mut seen, mut order, mut finish) = (HashSet::new(), Vec::new(), Vec::new());
    visit(&g, &s, &mut seen, &mut order, &mut finish);
    Ok(json!({"order": order, "finish": finish}))
}

pub fn dijkstra(p: &P) -> Result<Value, String> {
    let g = graph(&p.str("graph", "city"), false);
    let s = start_of(&g, p, "start", "A");
    let t = {
        let t = p.str("target", "G");
        if g.nodes.contains(&t) {
            t
        } else {
            g.nodes.last().unwrap().clone()
        }
    };
    const INF: i64 = 1_000_000_000;
    let mut dist: BTreeMap<String, i64> = g.nodes.iter().map(|u| (u.clone(), INF)).collect();
    let mut prev: HashMap<String, Option<String>> = HashMap::from([(s.clone(), None)]);
    let mut done: HashSet<String> = HashSet::new();
    dist.insert(s.clone(), 0);
    loop {
        let u = g.nodes.iter().filter(|u| !done.contains(*u) && dist[*u] < INF).min_by(|a, b| {
            dist[*a].cmp(&dist[*b]).then(a.cmp(b))
        });
        let u = match u {
            Some(u) => u.clone(),
            None => break,
        };
        for (v, w) in &g.adj[&u] {
            if done.contains(v) {
                continue;
            }
            if dist[&u] + w < dist[v] {
                let nd = dist[&u] + w;
                dist.insert(v.clone(), nd);
                prev.insert(v.clone(), Some(u.clone()));
            }
        }
        done.insert(u);
    }
    let mut path: Vec<String> = Vec::new();
    if dist[&t] < INF {
        let mut x = Some(t.clone());
        while let Some(n) = x {
            x = prev.get(&n).cloned().flatten();
            path.insert(0, n);
        }
    }
    let d: Map<String, Value> =
        dist.iter().map(|(k, &v)| (k.clone(), if v < INF { json!(v) } else { Value::Null })).collect();
    Ok(json!({"dist": d, "path": path}))
}

pub fn mst(p: &P) -> Result<Value, String> {
    let g = graph(&p.str("graph", "city"), false);
    let mut parent: HashMap<&str, &str> = g.edges.iter().flat_map(|e| [(e.0, e.0), (e.1, e.1)]).collect();
    fn find<'a>(parent: &HashMap<&'a str, &'a str>, mut x: &'a str) -> &'a str {
        while parent[x] != x {
            x = parent[x];
        }
        x
    }
    let mut es = g.edges.clone();
    es.sort_by(|a, b| a.2.cmp(&b.2).then(a.0.cmp(b.0)).then(a.1.cmp(b.1)));
    let (mut tree, mut total) = (Vec::new(), 0);
    for (u, v, w) in es {
        let (ru, rv) = (find(&parent, u), find(&parent, v));
        if ru == rv {
            continue;
        }
        parent.insert(rv, ru);
        total += w;
        tree.push(vec![u, v]);
        if tree.len() == g.nodes.len() - 1 {
            break;
        }
    }
    Ok(json!({"tree": tree, "total": total}))
}

pub fn topo(p: &P) -> Result<Value, String> {
    let g = graph(&p.str("graph", "courses"), true);
    let mut indeg: HashMap<String, i64> = g.nodes.iter().map(|u| (u.clone(), 0)).collect();
    for e in &g.edges {
        *indeg.get_mut(e.1).unwrap() += 1;
    }
    let mut q: std::collections::VecDeque<String> = g.nodes.iter().filter(|u| indeg[*u] == 0).cloned().collect();
    let mut order = Vec::new();
    while let Some(u) = q.pop_front() {
        order.push(u.clone());
        for (v, _) in &g.adj[&u] {
            let d = indeg.get_mut(v).unwrap();
            *d -= 1;
            if *d == 0 {
                q.push_back(v.clone());
            }
        }
    }
    Ok(json!({"order": order}))
}

pub const COLS: i64 = 14;
pub const ROWS: i64 = 9;

pub fn maze(name: &str) -> Vec<(i64, i64)> {
    match name {
        "open" => vec![],
        "maze" => {
            let mut v: Vec<(i64, i64)> = (0..6).map(|y| (3, y)).collect();
            v.extend((3..9).map(|y| (6, y)));
            v.extend((0..6).map(|y| (9, y)));
            v.extend((4..9).map(|y| (11, y)));
            v.extend([(4, 7), (5, 7)]);
            v
        }
        "rooms" => {
            let mut v: Vec<(i64, i64)> = (0..14).filter(|&x| x != 2 && x != 10).map(|x| (x, 4)).collect();
            v.extend((0..9).filter(|&y| y != 2 && y != 6).map(|y| (7, y)));
            v
        }
        _ => {
            let mut v: Vec<(i64, i64)> = (0..7).map(|y| (6, y)).collect();
            v.extend((2..9).map(|y| (9, y)));
            v
        }
    }
}

pub fn astar(p: &P) -> Result<Value, String> {
    let (s, goal) = ((1i64, 4i64), (12i64, 4i64));
    let mut walls: HashSet<(i64, i64)> = maze(&p.str("maze", "wall")).into_iter().collect();
    walls.remove(&s);
    walls.remove(&goal);
    let manhattan = p.str("heuristic", "manhattan") == "manhattan";
    let h = |c: (i64, i64)| if manhattan { (c.0 - goal.0).abs() + (c.1 - goal.1).abs() } else { 0 };
    let mut g: HashMap<(i64, i64), i64> = HashMap::from([(s, 0)]);
    let mut prev: HashMap<(i64, i64), Option<(i64, i64)>> = HashMap::from([(s, None)]);
    let mut closed: HashSet<(i64, i64)> = HashSet::new();
    let mut open: Vec<(i64, i64, i64, (i64, i64))> = vec![(h(s), h(s), 0, s)];
    let mut cnt = 1;
    let mut found = false;
    while !open.is_empty() {
        let bi = (0..open.len()).min_by_key(|&i| (open[i].0, open[i].1, open[i].2)).unwrap();
        let (_, _, _, c) = open.remove(bi);
        if closed.contains(&c) {
            continue;
        }
        closed.insert(c);
        if c == goal {
            found = true;
            break;
        }
        for (dx, dy) in [(1, 0), (0, 1), (-1, 0), (0, -1)] {
            let n = (c.0 + dx, c.1 + dy);
            if n.0 < 0 || n.0 >= COLS || n.1 < 0 || n.1 >= ROWS || walls.contains(&n) || closed.contains(&n) {
                continue;
            }
            let ng = g[&c] + 1;
            if ng < *g.get(&n).unwrap_or(&i64::MAX) {
                g.insert(n, ng);
                prev.insert(n, Some(c));
                open.push((ng + h(n), h(n), cnt, n));
                cnt += 1;
            }
        }
    }
    let mut length = -1;
    if found {
        length = 0;
        let mut x = goal;
        while let Some(Some(q)) = prev.get(&x) {
            length += 1;
            x = *q;
        }
    }
    Ok(json!({"length": length, "expanded": closed.len()}))
}

// ------------------------------------------------------------------ dynamic programming
pub fn fib(p: &P) -> Result<Value, String> {
    let method = p.str("method", "memo");
    let mut n = clamp(p.int("n", 6), 2, 12);
    if method == "naive" {
        n = n.min(7);
    }
    if method == "table" {
        let mut t = vec![0i64, 1];
        for i in 2..=n as usize {
            let v = t[i - 1] + t[i - 2];
            t.push(v);
        }
        return Ok(json!({"value": t[n as usize], "calls": 0}));
    }
    fn f(k: i64, memo: &mut Option<HashMap<i64, i64>>, calls: &mut i64) -> i64 {
        *calls += 1;
        if let Some(m) = memo.as_ref() {
            if let Some(&v) = m.get(&k) {
                return v;
            }
        }
        if k < 2 {
            if let Some(m) = memo.as_mut() {
                m.insert(k, k);
            }
            return k;
        }
        let v = f(k - 1, memo, calls) + f(k - 2, memo, calls);
        if let Some(m) = memo.as_mut() {
            m.insert(k, v);
        }
        v
    }
    let mut memo = if method == "memo" { Some(HashMap::new()) } else { None };
    let mut calls = 0;
    let value = f(n, &mut memo, &mut calls);
    Ok(json!({"value": value, "calls": calls}))
}

pub fn items(name: &str) -> Vec<(i64, i64)> {
    match name {
        "gold" => vec![(2, 3), (3, 4), (4, 5), (5, 8), (9, 10)],
        "small" => vec![(2, 3), (3, 4), (4, 6)],
        _ => vec![(1, 1), (3, 4), (4, 5), (5, 7)],
    }
}

pub fn knapsack(p: &P) -> Result<Value, String> {
    let it = items(&p.str("items", "camp"));
    let w_cap = clamp(p.int("capacity", 7), 1, 12) as usize;
    let n = it.len();
    let mut t = vec![vec![0i64; w_cap + 1]; n + 1];
    for i in 1..=n {
        let (wi, vi) = (it[i - 1].0 as usize, it[i - 1].1);
        for w in 1..=w_cap {
            t[i][w] = if wi > w { t[i - 1][w] } else { t[i - 1][w].max(t[i - 1][w - wi] + vi) };
        }
    }
    let mut take = Vec::new();
    let mut w = w_cap;
    for i in (1..=n).rev() {
        if t[i][w] != t[i - 1][w] {
            take.push(i);
            w -= it[i - 1].0 as usize;
        }
    }
    take.sort();
    Ok(json!({"value": t[n][w_cap], "take": take}))
}

fn clean(text: &str, def: &str) -> Vec<char> {
    let t: Vec<char> = text.trim().chars().filter(|c| !c.is_whitespace()).collect();
    let src: Vec<char> = if t.is_empty() { def.chars().collect() } else { t };
    src.into_iter().take(12).collect()
}

pub fn lcs(p: &P) -> Result<Value, String> {
    let a = clean(&p.str("a", "ABCBDAB"), "ABCBDAB");
    let b = clean(&p.str("b", "BDCABA"), "BDCABA");
    let (n, m) = (a.len(), b.len());
    let mut t = vec![vec![0i64; m + 1]; n + 1];
    for i in 1..=n {
        for j in 1..=m {
            t[i][j] = if a[i - 1] == b[j - 1] { t[i - 1][j - 1] + 1 } else { t[i - 1][j].max(t[i][j - 1]) };
        }
    }
    let (mut i, mut j, mut out) = (n, m, Vec::new());
    while i > 0 && j > 0 {
        if a[i - 1] == b[j - 1] {
            out.push(a[i - 1]);
            i -= 1;
            j -= 1;
        } else if t[i - 1][j] >= t[i][j - 1] {
            i -= 1;
        } else {
            j -= 1;
        }
    }
    out.reverse();
    Ok(json!({"lcs": out.into_iter().collect::<String>(), "length": t[n][m]}))
}

pub fn editdist(p: &P) -> Result<Value, String> {
    let a = clean(&p.str("a", "kitten"), "kitten");
    let b = clean(&p.str("b", "sitting"), "sitting");
    let (n, m) = (a.len(), b.len());
    let mut t = vec![vec![0i64; m + 1]; n + 1];
    for (j, c) in t[0].iter_mut().enumerate() {
        *c = j as i64;
    }
    for (i, row) in t.iter_mut().enumerate() {
        row[0] = i as i64;
    }
    for i in 1..=n {
        for j in 1..=m {
            let cost = if a[i - 1] == b[j - 1] { 0 } else { 1 };
            t[i][j] = (t[i - 1][j] + 1).min(t[i][j - 1] + 1).min(t[i - 1][j - 1] + cost);
        }
    }
    let (mut i, mut j, mut ops) = (n, m, Vec::new());
    while i > 0 || j > 0 {
        if i > 0 && j > 0 && a[i - 1] == b[j - 1] && t[i][j] == t[i - 1][j - 1] {
            i -= 1;
            j -= 1;
            continue;
        }
        if i > 0 && j > 0 && t[i][j] == t[i - 1][j - 1] + 1 {
            ops.push(format!("{}→{}", a[i - 1], b[j - 1]));
            i -= 1;
            j -= 1;
        } else if i > 0 && t[i][j] == t[i - 1][j] + 1 {
            ops.push(format!("−{}", a[i - 1]));
            i -= 1;
        } else {
            ops.push(format!("+{}", b[j - 1]));
            j -= 1;
        }
    }
    ops.reverse();
    Ok(json!({"distance": t[n][m], "ops": ops}))
}

// ------------------------------------------------------------------ recursion, backtracking, strings
pub fn hanoi(p: &P) -> Result<Value, String> {
    let n = clamp(p.int("disks", 3), 1, 6);
    fn solve(k: i64, moves: &mut i64) {
        if k == 0 {
            return;
        }
        solve(k - 1, moves);
        *moves += 1;
        solve(k - 1, moves);
    }
    let mut moves = 0;
    solve(n, &mut moves);
    Ok(json!({"moves": moves}))
}

pub fn nqueens(p: &P) -> Result<Value, String> {
    let n = clamp(p.int("board", 4), 4, 8) as usize;
    let mut b = vec![-1i64; n];
    let (mut tries, mut backs) = (0, 0);
    fn place(r: usize, n: usize, b: &mut Vec<i64>, tries: &mut i64, backs: &mut i64) -> bool {
        if r == n {
            return true;
        }
        for c in 0..n as i64 {
            *tries += 1;
            let ok = (0..r).all(|rr| b[rr] != c && (b[rr] - c).abs() != (r - rr) as i64);
            if !ok {
                continue;
            }
            b[r] = c;
            if place(r + 1, n, b, tries, backs) {
                return true;
            }
            b[r] = -1;
            *backs += 1;
        }
        false
    }
    place(0, n, &mut b, &mut tries, &mut backs);
    Ok(json!({"board": b, "tries": tries, "backs": backs}))
}

pub fn kmp(p: &P) -> Result<Value, String> {
    let mut text: Vec<char> = p.str("text", "ABABDABACDABABCABAB").chars().filter(|c| !c.is_whitespace()).take(30).collect();
    if text.is_empty() {
        text = "ABABDABACDABABCABAB".chars().collect();
    }
    let pat = clean(&p.str("pattern", "ABABCABAB"), "ABABCABAB");
    let m = pat.len();
    let mut lps = vec![0usize; m];
    let (mut cmp, mut k, mut q) = (0, 0usize, 1usize);
    while q < m {
        cmp += 1;
        if pat[q] == pat[k] {
            k += 1;
            lps[q] = k;
            q += 1;
        } else if k > 0 {
            k = lps[k - 1];
        } else {
            lps[q] = 0;
            q += 1;
        }
    }
    let (mut i, mut j, mut found) = (0usize, 0usize, Vec::new());
    while i < text.len() {
        cmp += 1;
        if text[i] == pat[j] {
            i += 1;
            j += 1;
            if j == m {
                found.push(i - m);
                j = lps[m - 1];
            }
        } else if j > 0 {
            j = lps[j - 1];
        } else {
            i += 1;
        }
    }
    Ok(json!({"lps": lps, "found": found, "cmp": cmp}))
}

// ------------------------------------------------------------------ v0.0.2: sixteen more algorithms
pub fn shell(p: &P) -> Result<Value, String> {
    let mut a = make_array(p, 12)?;
    let n = a.len();
    let (mut cmp, mut swp) = (0, 0);
    let mut gap = n / 2;
    while gap > 0 {
        for i in gap..n {
            let mut j = i;
            while j >= gap {
                cmp += 1;
                if a[j - gap] <= a[j] {
                    break;
                }
                a.swap(j - gap, j);
                swp += 1;
                j -= gap;
            }
        }
        gap /= 2;
    }
    Ok(sorted_result(a, cmp, swp))
}

pub fn make_small_array(p: &P) -> Result<Vec<i64>, String> {
    let text = p.str("array", "");
    if !text.trim().is_empty() {
        let a = parse_array(&text)?;
        if a.iter().max().unwrap() - a.iter().min().unwrap() > 20 {
            return Err("arr_span".into());
        }
        return Ok(a);
    }
    let n = clamp(p.int("size", 10), 2, 20) as usize;
    let mut r = Rng::new(p.int("seed", 7) as u32);
    let mut a: Vec<i64> = (0..n).map(|_| r.below(10) as i64).collect();
    match p.str("order", "random").as_str() {
        "sorted" => a.sort(),
        "reversed" => a.sort_by(|x, y| y.cmp(x)),
        _ => {}
    }
    Ok(a)
}

pub fn counting(p: &P) -> Result<Value, String> {
    let a = make_small_array(p)?;
    let n = a.len();
    let lo = *a.iter().min().unwrap();
    let k = (a.iter().max().unwrap() - lo + 1) as usize;
    let mut c = vec![0usize; k];
    let mut out = vec![0i64; n];
    let mut swp = 0;
    for &v in &a {
        c[(v - lo) as usize] += 1;
        swp += 1;
    }
    for j in 1..k {
        c[j] += c[j - 1];
    }
    for i in (0..n).rev() {
        let b = (a[i] - lo) as usize;
        c[b] -= 1;
        out[c[b]] = a[i];
        swp += 1;
    }
    Ok(sorted_result(out, 0, swp))
}

#[derive(Clone, Copy)]
struct Avl {
    l: Option<i64>,
    r: Option<i64>,
    h: i64,
}

pub fn avl(p: &P) -> Result<Value, String> {
    let text = p.str("array", "");
    let mut keys = keys_of(p, 9, 5, 15)?;
    if text.trim().is_empty() && p.str("order", "sorted") == "sorted" {
        keys.sort();
    }
    let mut t: HashMap<i64, Avl> = HashMap::new();
    let mut root: Option<i64> = None;
    let mut rot = 0;
    fn h(t: &HashMap<i64, Avl>, x: Option<i64>) -> i64 {
        x.map_or(0, |k| t[&k].h)
    }
    fn fix(t: &mut HashMap<i64, Avl>, x: i64) {
        let n = t[&x];
        t.get_mut(&x).unwrap().h = 1 + h(t, n.l).max(h(t, n.r));
    }
    fn rot_r(t: &mut HashMap<i64, Avl>, y: i64) -> i64 {
        let x = t[&y].l.unwrap();
        t.get_mut(&y).unwrap().l = t[&x].r;
        t.get_mut(&x).unwrap().r = Some(y);
        fix(t, y);
        fix(t, x);
        x
    }
    fn rot_l(t: &mut HashMap<i64, Avl>, x: i64) -> i64 {
        let y = t[&x].r.unwrap();
        t.get_mut(&x).unwrap().r = t[&y].l;
        t.get_mut(&y).unwrap().l = Some(x);
        fix(t, x);
        fix(t, y);
        y
    }
    for &key in &keys {
        let mut path = Vec::new();
        let mut c = root;
        while let Some(k) = c {
            path.push(k);
            c = if key < k { t[&k].l } else { t[&k].r };
        }
        t.insert(key, Avl { l: None, r: None, h: 1 });
        match path.last() {
            None => root = Some(key),
            Some(&last) => {
                if key < last {
                    t.get_mut(&last).unwrap().l = Some(key);
                } else {
                    t.get_mut(&last).unwrap().r = Some(key);
                }
            }
        }
        for d in (0..path.len()).rev() {
            let x = path[d];
            let parent = if d > 0 { Some(path[d - 1]) } else { None };
            fix(&mut t, x);
            let b = h(&t, t[&x].l) - h(&t, t[&x].r);
            if b.abs() <= 1 {
                continue;
            }
            rot += 1;
            let top = if b > 1 && key < t[&x].l.unwrap() {
                rot_r(&mut t, x)
            } else if b < -1 && key > t[&x].r.unwrap() {
                rot_l(&mut t, x)
            } else if b > 1 {
                let xl = t[&x].l.unwrap();
                let l = rot_l(&mut t, xl);
                t.get_mut(&x).unwrap().l = Some(l);
                rot_r(&mut t, x)
            } else {
                let xr = t[&x].r.unwrap();
                let r = rot_r(&mut t, xr);
                t.get_mut(&x).unwrap().r = Some(r);
                rot_l(&mut t, x)
            };
            match parent {
                None => root = Some(top),
                Some(pk) => {
                    if t[&pk].l == Some(x) {
                        t.get_mut(&pk).unwrap().l = Some(top);
                    } else {
                        t.get_mut(&pk).unwrap().r = Some(top);
                    }
                }
            }
            break;
        }
    }
    fn walk(t: &HashMap<i64, Avl>, x: Option<i64>, out: &mut Vec<i64>) {
        if let Some(k) = x {
            walk(t, t[&k].l, out);
            out.push(k);
            walk(t, t[&k].r, out);
        }
    }
    let mut ino = Vec::new();
    walk(&t, root, &mut ino);
    Ok(json!({"inorder": ino, "height": h(&t, root), "root": root, "rotations": rot}))
}

pub fn parse_words(text: &str, def: &str) -> Result<Vec<String>, String> {
    let src = if text.is_empty() { def } else { text };
    let words: Vec<String> =
        src.replace(';', ",").split(',').map(|w| w.trim().to_lowercase()).filter(|w| !w.is_empty()).collect();
    if words.is_empty() || words.iter().any(|w| w.chars().count() > 12 || !w.chars().all(char::is_alphabetic)) {
        return Err("words_bad".into());
    }
    Ok(words.into_iter().take(12).collect())
}

pub fn trie(p: &P) -> Result<Value, String> {
    let ws = parse_words(&p.str("words", ""), "car, cat, cart, care, dog, do, dot")?;
    let qs = parse_words(&p.str("find", ""), "cat, ca, cow, dot")?;
    let mut kids: Vec<HashMap<char, usize>> = vec![HashMap::new()];
    let mut end = vec![false];
    for w in &ws {
        let mut c = 0;
        for ch in w.chars() {
            c = match kids[c].get(&ch) {
                Some(&k) => k,
                None => {
                    kids.push(HashMap::new());
                    end.push(false);
                    let k = kids.len() - 1;
                    kids[c].insert(ch, k);
                    k
                }
            };
        }
        end[c] = true;
    }
    let results: Vec<&str> = qs
        .iter()
        .map(|q| {
            let mut c = 0;
            for ch in q.chars() {
                match kids[c].get(&ch) {
                    Some(&k) => c = k,
                    None => return "none",
                }
            }
            if end[c] {
                "word"
            } else {
                "prefix"
            }
        })
        .collect();
    Ok(json!({"nodes": kids.len() - 1, "results": results}))
}

pub const UF_OPS: &str =
    "union 0 1, union 2 3, union 1 3, find 3, union 4 5, union 6 7, union 5 7, find 7, union 3 7, find 6";

pub fn parse_uf(text: &str, n: i64) -> Result<Vec<(bool, Vec<usize>)>, String> {
    let src = if text.is_empty() { UF_OPS } else { text };
    let mut out = Vec::new();
    for chunk in src.replace(';', ",").split(',') {
        let low = chunk.trim().to_lowercase();
        let words: Vec<&str> = low.split_whitespace().collect();
        if words.is_empty() {
            continue;
        }
        let union = match words[0] {
            "union" | "birleştir" | "birlestir" => true,
            "find" | "bul" => false,
            _ => return Err("ops_bad".into()),
        };
        let mut nums = Vec::new();
        for w in &words[1..] {
            nums.push(w.parse::<i64>().map_err(|_| "ops_bad".to_string())?);
        }
        if nums.len() != if union { 2 } else { 1 } || nums.iter().any(|&v| v < 0 || v >= n) {
            return Err("ops_bad".into());
        }
        out.push((union, nums.into_iter().map(|v| v as usize).collect()));
    }
    if out.is_empty() {
        return Err("ops_bad".into());
    }
    out.truncate(20);
    Ok(out)
}

pub fn unionfind(p: &P) -> Result<Value, String> {
    let n = clamp(p.int("n", 8), 2, 12);
    let seq = parse_uf(&p.str("ops", ""), n)?;
    let n = n as usize;
    let mut parent: Vec<usize> = (0..n).collect();
    let mut rank = vec![0; n];
    let mut finds = Vec::new();
    fn find(parent: &mut [usize], x: usize) -> usize {
        let mut path = vec![x];
        while parent[*path.last().unwrap()] != *path.last().unwrap() {
            path.push(parent[*path.last().unwrap()]);
        }
        let r = *path.last().unwrap();
        for &v in &path[..path.len() - 1] {
            parent[v] = r;
        }
        r
    }
    for (union, nums) in seq {
        if !union {
            finds.push(find(&mut parent, nums[0]));
            continue;
        }
        let (mut ra, mut rb) = (find(&mut parent, nums[0]), find(&mut parent, nums[1]));
        if ra == rb {
            continue;
        }
        if rank[ra] < rank[rb] {
            std::mem::swap(&mut ra, &mut rb);
        }
        parent[rb] = ra;
        if rank[ra] == rank[rb] {
            rank[ra] += 1;
        }
    }
    let sets = (0..n).filter(|&i| parent[i] == i).count();
    Ok(json!({"parent": parent, "sets": sets, "finds": finds}))
}

const INF: i64 = 1_000_000_000;

pub fn wd_edges(name: &str) -> Vec<Edge> {
    match name {
        "negcycle" => vec![("S", "A", 4), ("S", "B", 5), ("A", "C", 2), ("C", "B", -6), ("B", "A", 3), ("C", "D", 1)],
        "five" => vec![("A", "B", 3), ("A", "C", 8), ("A", "E", -4), ("B", "D", 1), ("B", "E", 7), ("C", "B", 4),
                       ("D", "A", 2), ("D", "C", -5), ("E", "D", 6)],
        _ => vec![("S", "A", 6), ("S", "B", 7), ("A", "C", 5), ("A", "D", -4), ("A", "B", 8), ("B", "C", -3),
                  ("B", "D", 9), ("C", "A", -2), ("D", "E", 7), ("C", "E", 3), ("D", "S", 2)],
    }
}

fn wd_nodes(es: &[Edge]) -> Vec<String> {
    let mut nodes: Vec<String> = es.iter().flat_map(|e| [e.0.to_string(), e.1.to_string()]).collect();
    nodes.sort();
    nodes.dedup();
    nodes
}

pub fn bellman(p: &P) -> Result<Value, String> {
    let mut es = wd_edges(&p.str("graph", "neg"));
    let nodes = wd_nodes(&es);
    let s = p.str("start", "S");
    let s = if nodes.contains(&s) { s } else { nodes[0].clone() };
    es.sort_by(|a, b| (a.0, a.1).cmp(&(b.0, b.1)));
    let mut dist: BTreeMap<String, i64> = nodes.iter().map(|u| (u.clone(), INF)).collect();
    dist.insert(s, 0);
    let mut rounds = 0;
    for r in 1..nodes.len() {
        rounds = r;
        let mut changed = false;
        for &(u, v, w) in &es {
            if dist[u] >= INF {
                continue;
            }
            if dist[u] + w < dist[v] {
                let nd = dist[u] + w;
                dist.insert(v.to_string(), nd);
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    let bad = es.iter().any(|&(u, v, w)| dist[u] < INF && dist[u] + w < dist[v]);
    let mut show = Map::new();
    for (u, &d) in &dist {
        show.insert(u.clone(), if d < INF { json!(d) } else { Value::Null });
    }
    Ok(json!({"dist": show, "neg_cycle": bad, "rounds": rounds}))
}

pub fn floyd(p: &P) -> Result<Value, String> {
    let es = wd_edges(&p.str("graph", "five"));
    let nodes = wd_nodes(&es);
    let n = nodes.len();
    let ix = |u: &str| nodes.iter().position(|x| x == u).unwrap();
    let mut d = vec![vec![INF; n]; n];
    for (i, row) in d.iter_mut().enumerate() {
        row[i] = 0;
    }
    for &(u, v, w) in &es {
        let (a, b) = (ix(u), ix(v));
        d[a][b] = d[a][b].min(w);
    }
    for k in 0..n {
        for i in 0..n {
            for j in 0..n {
                if i == j || i == k || j == k || d[i][k] >= INF || d[k][j] >= INF {
                    continue;
                }
                if d[i][k] + d[k][j] < d[i][j] {
                    d[i][j] = d[i][k] + d[k][j];
                }
            }
        }
    }
    let show: Vec<Vec<Value>> =
        d.iter().map(|row| row.iter().map(|&x| if x >= INF { Value::Null } else { json!(x) }).collect()).collect();
    Ok(json!({ "dist": show }))
}

pub fn prim(p: &P) -> Result<Value, String> {
    let g = graph(&p.str("graph", "city"), false);
    let s = start_of(&g, p, "start", "A");
    let mut key: BTreeMap<String, i64> = g.nodes.iter().map(|u| (u.clone(), INF)).collect();
    let mut par: HashMap<String, String> = HashMap::new();
    let mut intree: HashSet<String> = HashSet::new();
    let mut tree: Vec<[String; 2]> = Vec::new();
    key.insert(s, 0);
    let mut total = 0;
    while let Some(u) =
        g.nodes.iter().filter(|u| !intree.contains(*u) && key[*u] < INF).min_by_key(|u| (key[*u], (*u).clone())).cloned()
    {
        intree.insert(u.clone());
        total += key[&u];
        if let Some(pu) = par.get(&u) {
            tree.push([pu.clone(), u.clone()]);
        }
        for (v, w) in &g.adj[&u] {
            if intree.contains(v) {
                continue;
            }
            if *w < key[v] {
                key.insert(v.clone(), *w);
                par.insert(v.clone(), u.clone());
            }
        }
    }
    Ok(json!({"tree": tree, "total": total}))
}

pub fn coin_set(name: &str) -> Vec<i64> {
    match name {
        "euro" => vec![1, 2, 5, 10],
        "odd" => vec![2, 5],
        "lira" => vec![1, 5, 10, 25],
        _ => vec![1, 3, 4],
    }
}

pub fn coins(p: &P) -> Result<Value, String> {
    let cs = coin_set(&p.str("coins", "tricky"));
    let a = clamp(p.int("amount", 6), 1, 30) as usize;
    let mut t = vec![0i64; a + 1];
    let mut used = vec![0i64; a + 1];
    for x in 1..=a {
        let mut best = INF;
        for &c in &cs {
            let c = c as usize;
            if c > x {
                continue;
            }
            let cand = if t[x - c] >= INF { INF } else { t[x - c] + 1 };
            if cand < best {
                best = cand;
                used[x] = c as i64;
            }
        }
        t[x] = best;
    }
    let mut pick = Vec::new();
    if t[a] < INF {
        let mut x = a;
        while x > 0 {
            pick.push(used[x]);
            x -= used[x] as usize;
        }
    }
    pick.sort_by(|x, y| y.cmp(x));
    let mut desc = cs.clone();
    desc.sort_by(|x, y| y.cmp(x));
    let (mut g, mut rest) = (0, a as i64);
    for c in desc {
        g += rest / c;
        rest %= c;
    }
    Ok(json!({"min": if t[a] < INF { t[a] } else { -1 }, "use": pick, "greedy": if rest == 0 { g } else { -1 }}))
}

pub fn lis(p: &P) -> Result<Value, String> {
    let text = p.str("array", "");
    let a = if !text.trim().is_empty() {
        parse_array(&text)?
    } else {
        let mut o = p.0.clone();
        if let Value::Object(m) = &mut o {
            m.insert("order".into(), json!("random"));
        }
        make_array(&P(&o), 10)?
    };
    let n = a.len();
    let mut l = vec![1i64; n];
    let mut pr = vec![-1i64; n];
    for i in 0..n {
        for j in 0..i {
            if a[j] < a[i] && l[j] + 1 > l[i] {
                l[i] = l[j] + 1;
                pr[i] = j as i64;
            }
        }
    }
    let mut best = 0;
    for k in 1..n {
        if l[k] > l[best] {
            best = k;
        }
    }
    let mut seq = Vec::new();
    let mut k = best as i64;
    while k != -1 {
        seq.push(a[k as usize]);
        k = pr[k as usize];
    }
    seq.reverse();
    Ok(json!({"length": l[best], "seq": seq}))
}

pub fn chain(name: &str) -> Vec<i64> {
    match name {
        "five" => vec![40, 20, 30, 10, 30, 15],
        "clrs" => vec![30, 35, 15, 5, 10, 20, 25],
        _ => vec![10, 30, 5, 60, 10],
    }
}

pub fn matrixchain(p: &P) -> Result<Value, String> {
    let d = chain(&p.str("dims", "four"));
    let n = d.len() - 1;
    let mut m = vec![vec![0i64; n]; n];
    let mut s = vec![vec![0usize; n]; n];
    for len in 2..=n {
        for i in 0..=n - len {
            let j = i + len - 1;
            let mut best: Option<i64> = None;
            for k in i..j {
                let cost = m[i][k] + m[k + 1][j] + d[i] * d[k + 1] * d[j + 1];
                if best.map_or(true, |b| cost < b) {
                    best = Some(cost);
                    m[i][j] = cost;
                    s[i][j] = k;
                }
            }
        }
    }
    fn paren(s: &[Vec<usize>], i: usize, j: usize) -> String {
        if i == j {
            format!("A{}", i + 1)
        } else {
            format!("({}{})", paren(s, i, s[i][j]), paren(s, s[i][j] + 1, j))
        }
    }
    Ok(json!({"cost": m[0][n - 1], "order": paren(&s, 0, n - 1)}))
}

pub fn puzzle(name: &str) -> (&'static str, usize, usize, usize) {
    match name {
        "six" => ("..3.5.4..1.3......56...13..6.564..1.", 6, 2, 3),
        "classic" => (".34.7.912.7...534....342..7..9.6...34268537.17.3.2..56.61537...28741..3.3452.....", 9, 3, 3),
        _ => (".....412.2.44..1", 4, 2, 2),
    }
}

pub fn sudoku(p: &P) -> Result<Value, String> {
    let (text, n, bh, bw) = puzzle(&p.str("puzzle", "mini"));
    let cells: Vec<i64> = text.chars().map(|c| c.to_digit(10).map_or(0, |d| d as i64)).collect();
    let mut g: Vec<Vec<i64>> = (0..n).map(|r| cells[r * n..(r + 1) * n].to_vec()).collect();
    let empties: Vec<(usize, usize)> =
        (0..n).flat_map(|r| (0..n).map(move |c| (r, c))).filter(|&(r, c)| g[r][c] == 0).collect();
    let (mut tries, mut backs) = (0, 0);
    struct S<'a> {
        n: usize,
        bh: usize,
        bw: usize,
        e: &'a [(usize, usize)],
    }
    fn clash(g: &[Vec<i64>], s: &S, r: usize, c: usize, v: i64) -> bool {
        if (0..s.n).any(|k| g[r][k] == v || g[k][c] == v) {
            return true;
        }
        let (r0, c0) = (r / s.bh * s.bh, c / s.bw * s.bw);
        (r0..r0 + s.bh).any(|rr| (c0..c0 + s.bw).any(|cc| g[rr][cc] == v))
    }
    fn solve(g: &mut Vec<Vec<i64>>, s: &S, idx: usize, tries: &mut i64, backs: &mut i64) -> bool {
        if idx == s.e.len() {
            return true;
        }
        let (r, c) = s.e[idx];
        for v in 1..=s.n as i64 {
            *tries += 1;
            if clash(g, s, r, c, v) {
                continue;
            }
            g[r][c] = v;
            if solve(g, s, idx + 1, tries, backs) {
                return true;
            }
            g[r][c] = 0;
            *backs += 1;
        }
        false
    }
    let st = S { n, bh, bw, e: &empties };
    solve(&mut g, &st, 0, &mut tries, &mut backs);
    Ok(json!({"grid": g, "tries": tries, "backs": backs}))
}

fn text_of(text: &str, def: &str, limit: usize) -> Vec<char> {
    let t: Vec<char> = text.chars().filter(|c| !c.is_whitespace()).take(limit).collect();
    if t.is_empty() {
        def.chars().collect()
    } else {
        t
    }
}

pub fn rabinkarp(p: &P) -> Result<Value, String> {
    let t = text_of(&p.str("text", "2359023141526739921"), "2359023141526739921", 30);
    let pat = text_of(&p.str("pattern", "31415"), "31415", 12);
    let q = p.int("q", 13);
    let digits = t.iter().chain(pat.iter()).all(|c| c.is_ascii_digit());
    let d: i64 = if digits { 10 } else { 256 };
    let code = |c: char| -> i64 {
        if digits {
            c.to_digit(10).unwrap() as i64
        } else {
            (c as i64) % 256
        }
    };
    let (n, m) = (t.len(), pat.len());
    if m > n {
        return Ok(json!({"found": [], "hits": 0, "spurious": 0}));
    }
    let mut h = 1 % q;
    for _ in 0..m - 1 {
        h = h * d % q;
    }
    let (mut ph, mut th) = (0i64, 0i64);
    for k in 0..m {
        ph = (d * ph + code(pat[k])) % q;
        th = (d * th + code(t[k])) % q;
    }
    let mut found = Vec::new();
    let (mut hits, mut spurious) = (0, 0);
    for s in 0..=n - m {
        if th == ph {
            hits += 1;
            if (0..m).all(|k| t[s + k] == pat[k]) {
                found.push(s);
            } else {
                spurious += 1;
            }
        }
        if s < n - m {
            th = (d * (th - code(t[s]) * h) + code(t[s + m])).rem_euclid(q);
        }
    }
    Ok(json!({"found": found, "hits": hits, "spurious": spurious}))
}

pub fn boyermoore(p: &P) -> Result<Value, String> {
    let t = text_of(&p.str("text", "HEREISASIMPLEEXAMPLE"), "HEREISASIMPLEEXAMPLE", 30);
    let pat = text_of(&p.str("pattern", "EXAMPLE"), "EXAMPLE", 12);
    let (n, m) = (t.len() as i64, pat.len() as i64);
    let mut last: HashMap<char, i64> = HashMap::new();
    for (k, &c) in pat.iter().enumerate() {
        last.insert(c, k as i64);
    }
    let last_of = |c: char| *last.get(&c).unwrap_or(&-1);
    let (mut s, mut cmp, mut shifts) = (0i64, 0, 0);
    let mut found = Vec::new();
    while s <= n - m {
        let mut j = m - 1;
        while j >= 0 {
            cmp += 1;
            if pat[j as usize] != t[(s + j) as usize] {
                break;
            }
            j -= 1;
        }
        let jump = if j < 0 {
            found.push(s);
            if s + m < n {
                m - last_of(t[(s + m) as usize])
            } else {
                1
            }
        } else {
            1.max(j - last_of(t[(s + j) as usize]))
        };
        s += jump;
        shifts += 1;
    }
    Ok(json!({"found": found, "cmp": cmp, "shifts": shifts}))
}

pub fn sieve(p: &P) -> Result<Value, String> {
    let n = clamp(p.int("n", 60), 10, 120) as usize;
    let mut st: Vec<Option<bool>> = vec![None; n + 1];
    st[0] = Some(false);
    st[1] = Some(false);
    let mut crossed = 0;
    let mut q = 2;
    while q * q <= n {
        if st[q] != Some(false) {
            st[q] = Some(true);
            let mut m = q * q;
            while m <= n {
                if st[m] != Some(false) {
                    st[m] = Some(false);
                    crossed += 1;
                }
                m += q;
            }
        }
        q += 1;
    }
    let primes: Vec<usize> = (2..=n).filter(|&k| st[k] != Some(false)).collect();
    Ok(json!({"primes": primes, "crossed": crossed}))
}

pub fn make_points(count: usize, seed: u32) -> Vec<[i64; 2]> {
    let mut r = Rng::new(seed);
    let mut pts: Vec<[i64; 2]> = Vec::new();
    let mut guard = 0;
    while pts.len() < count && guard < 10000 {
        guard += 1;
        let q = [5 + r.below(91) as i64, 5 + r.below(91) as i64];
        if !pts.contains(&q) {
            pts.push(q);
        }
    }
    pts
}

pub fn hull(p: &P) -> Result<Value, String> {
    let mut pts = make_points(clamp(p.int("count", 12), 3, 24) as usize, p.int("seed", 4) as u32);
    pts.sort();
    let cross = |o: [i64; 2], a: [i64; 2], b: [i64; 2]| (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    let mut pops = 0;
    let mut chain = |seq: &[[i64; 2]]| {
        let mut st: Vec<[i64; 2]> = Vec::new();
        for &q in seq {
            while st.len() >= 2 && cross(st[st.len() - 2], st[st.len() - 1], q) <= 0 {
                st.pop();
                pops += 1;
            }
            st.push(q);
        }
        st
    };
    let lower = chain(&pts);
    let rev: Vec<[i64; 2]> = pts.iter().rev().copied().collect();
    let upper = chain(&rev);
    let mut out: Vec<[i64; 2]> = lower[..lower.len() - 1].to_vec();
    out.extend_from_slice(&upper[..upper.len() - 1]);
    Ok(json!({"hull": out, "pops": pops}))
}

/// Run a lesson's algorithm with settings given as JSON.
pub fn run(topic: &str, params: &Value) -> Result<Value, String> {
    let p = P(params);
    match topic {
        "bubble" => bubble(&p),
        "selection" => selection(&p),
        "insertion" => insertion(&p),
        "merge" => merge(&p),
        "quick" => quick(&p),
        "heap" => heap(&p),
        "radix" => radix(&p),
        "linear" => linear(&p),
        "binary" => binary(&p),
        "stackqueue" => stackqueue(&p),
        "linkedlist" => linkedlist(&p),
        "bst" => bst(&p),
        "hashtable" => hashtable(&p),
        "bfs" => bfs(&p),
        "dfs" => dfs(&p),
        "dijkstra" => dijkstra(&p),
        "astar" => astar(&p),
        "mst" => mst(&p),
        "topo" => topo(&p),
        "fib" => fib(&p),
        "knapsack" => knapsack(&p),
        "lcs" => lcs(&p),
        "editdist" => editdist(&p),
        "hanoi" => hanoi(&p),
        "nqueens" => nqueens(&p),
        "kmp" => kmp(&p),
        "shell" => shell(&p),
        "counting" => counting(&p),
        "avl" => avl(&p),
        "trie" => trie(&p),
        "unionfind" => unionfind(&p),
        "bellman" => bellman(&p),
        "floyd" => floyd(&p),
        "prim" => prim(&p),
        "coins" => coins(&p),
        "lis" => lis(&p),
        "matrixchain" => matrixchain(&p),
        "sudoku" => sudoku(&p),
        "rabinkarp" => rabinkarp(&p),
        "boyermoore" => boyermoore(&p),
        "sieve" => sieve(&p),
        "hull" => hull(&p),
        _ => Err(format!("unknown topic: {topic}")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn golden() -> Value {
        serde_json::from_str(include_str!("../tests/golden.json")).unwrap()
    }

    #[test]
    fn random_numbers_match_python() {
        let g = golden();
        let mut r = Rng::new(g["rng"]["seed"].as_u64().unwrap() as u32);
        for v in g["rng"]["values"].as_array().unwrap() {
            assert_eq!(r.next_u32() as u64, v.as_u64().unwrap());
        }
        let arr: Vec<i64> = g["array"].as_array().unwrap().iter().map(|v| v.as_i64().unwrap()).collect();
        assert_eq!(make_array(&P(&json!({})), 10).unwrap(), arr);
    }

    #[test]
    fn every_lesson_matches_the_desktop_app() {
        let g = golden();
        let cases = g["topics"].as_object().unwrap();
        let mut names: Vec<&str> = cases.keys().map(|k| k.as_str()).collect();
        names.sort();
        let mut mine = topics();
        mine.sort();
        assert_eq!(names, mine);
        for (topic, list) in cases {
            for c in list.as_array().unwrap() {
                let got = run(topic, &c["params"]).unwrap();
                assert_eq!(got, c["result"], "{topic} {}", c["params"]);
            }
        }
    }

    #[test]
    fn bad_input_is_refused() {
        assert_eq!(parse_array("a, b").unwrap_err(), "arr_bad");
        assert_eq!(parse_array("5").unwrap_err(), "arr_len");
        assert_eq!(parse_array("5, 1000").unwrap_err(), "arr_range");
        assert!(parse_ops("jump 3", &["push"]).is_err());
    }
}
