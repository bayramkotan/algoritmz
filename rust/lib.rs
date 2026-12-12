//! algoritmz for Rust: the same 26 algorithm runs as the Python desktop app.
//!
//! Every function returns the result of the desktop lesson (comparisons, swaps, visit orders,
//! tables, paths) as JSON, so the Python, JavaScript and Rust packages can be checked against
//! each other with `tests/golden.json`. Random inputs come from the same tiny generator (mulberry32).

use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, HashMap, HashSet};

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

pub const CHAPTERS: [(&str, &[&str]); 6] = [
    ("sort", &["bubble", "selection", "insertion", "merge", "quick", "heap", "radix"]),
    ("search", &["linear", "binary"]),
    ("ds", &["stackqueue", "linkedlist", "bst", "hashtable"]),
    ("graph", &["bfs", "dfs", "dijkstra", "astar", "mst", "topo"]),
    ("dp", &["fib", "knapsack", "lcs", "editdist"]),
    ("rec", &["hanoi", "nqueens", "kmp"]),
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
