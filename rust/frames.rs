//! Step-by-step recordings of the sorting chapter for the native window (`algoritmz-window`).
//!
//! Every frame holds the array and what is happening to it: which bars are compared or swapped,
//! which are already in place, and the running counts. The counts at the last frame equal the
//! lesson results of the desktop app (tests check this against `tests/golden.json`).

use crate::{make_array, P};

#[derive(Clone, Debug)]
pub struct Frame {
    pub a: Vec<i64>,
    pub cmp: Vec<usize>,
    pub swap: Vec<usize>,
    pub sorted: Vec<usize>,
    pub ncmp: i64,
    pub nswp: i64,
    pub phase: &'static str,
}

pub const SORTS: [&str; 8] = ["bubble", "selection", "insertion", "shell", "merge", "quick", "heap", "radix"];

struct Rec {
    frames: Vec<Frame>,
    sorted: Vec<usize>,
    ncmp: i64,
    nswp: i64,
}

impl Rec {
    fn new(a: &[i64]) -> Self {
        let mut r = Rec { frames: Vec::new(), sorted: Vec::new(), ncmp: 0, nswp: 0 };
        r.add(a, &[], &[], "start");
        r
    }
    fn add(&mut self, a: &[i64], cmp: &[usize], swap: &[usize], phase: &'static str) {
        self.frames.push(Frame {
            a: a.to_vec(),
            cmp: cmp.to_vec(),
            swap: swap.to_vec(),
            sorted: self.sorted.clone(),
            ncmp: self.ncmp,
            nswp: self.nswp,
            phase,
        });
    }
    fn done(mut self, a: &[i64]) -> Vec<Frame> {
        self.sorted = (0..a.len()).collect();
        self.add(a, &[], &[], "done");
        self.frames
    }
}

fn bubble(mut a: Vec<i64>) -> Vec<Frame> {
    let mut r = Rec::new(&a);
    let n = a.len();
    for p in 0..n - 1 {
        let mut swapped = false;
        for j in 0..n - 1 - p {
            r.ncmp += 1;
            r.add(&a, &[j, j + 1], &[], "compare");
            if a[j] > a[j + 1] {
                a.swap(j, j + 1);
                r.nswp += 1;
                swapped = true;
                r.add(&a, &[], &[j, j + 1], "swap");
            }
        }
        r.sorted.push(n - 1 - p);
        if !swapped {
            break;
        }
    }
    r.done(&a)
}

fn selection(mut a: Vec<i64>) -> Vec<Frame> {
    let mut r = Rec::new(&a);
    let n = a.len();
    for i in 0..n - 1 {
        let mut m = i;
        for j in i + 1..n {
            r.ncmp += 1;
            r.add(&a, &[j, m], &[], "compare");
            if a[j] < a[m] {
                m = j;
            }
        }
        if m != i {
            a.swap(i, m);
            r.nswp += 1;
            r.add(&a, &[], &[i, m], "swap");
        }
        r.sorted.push(i);
    }
    r.done(&a)
}

fn insertion(mut a: Vec<i64>) -> Vec<Frame> {
    let mut r = Rec::new(&a);
    for i in 1..a.len() {
        let key = a[i];
        let mut j = i as i64 - 1;
        while j >= 0 {
            r.ncmp += 1;
            r.add(&a, &[j as usize, j as usize + 1], &[], "compare");
            if a[j as usize] <= key {
                break;
            }
            a[j as usize + 1] = a[j as usize];
            r.nswp += 1;
            a[j as usize] = key;
            r.add(&a, &[], &[j as usize, j as usize + 1], "shift");
            j -= 1;
        }
        a[(j + 1) as usize] = key;
        r.nswp += 1;
    }
    r.done(&a)
}

fn shell(mut a: Vec<i64>) -> Vec<Frame> {
    let mut r = Rec::new(&a);
    let n = a.len();
    let mut gap = n / 2;
    while gap > 0 {
        for i in gap..n {
            let mut j = i;
            while j >= gap {
                r.ncmp += 1;
                r.add(&a, &[j - gap, j], &[], "compare");
                if a[j - gap] <= a[j] {
                    break;
                }
                a.swap(j - gap, j);
                r.nswp += 1;
                r.add(&a, &[], &[j - gap, j], "swap");
                j -= gap;
            }
        }
        gap /= 2;
    }
    r.done(&a)
}

fn merge(mut a: Vec<i64>) -> Vec<Frame> {
    let mut r = Rec::new(&a);
    fn sort(a: &mut Vec<i64>, lo: usize, hi: usize, r: &mut Rec) {
        if hi - lo <= 1 {
            return;
        }
        let mid = (lo + hi) / 2;
        sort(a, lo, mid, r);
        sort(a, mid, hi, r);
        let aux = a[lo..hi].to_vec();
        let (l, h) = (mid - lo, hi - lo);
        let (mut i, mut j, mut k) = (0, l, lo);
        while i < l && j < h {
            r.ncmp += 1;
            r.add(a, &[lo + i, lo + j], &[], "compare");
            if aux[i] <= aux[j] {
                a[k] = aux[i];
                i += 1;
            } else {
                a[k] = aux[j];
                j += 1;
            }
            r.nswp += 1;
            r.add(a, &[], &[k], "write");
            k += 1;
        }
        for &v in aux[i..l].iter().chain(aux[j..h].iter()) {
            a[k] = v;
            r.nswp += 1;
            k += 1;
        }
        r.add(a, &[], &(lo..hi).collect::<Vec<_>>(), "merged");
    }
    let n = a.len();
    sort(&mut a, 0, n, &mut r);
    r.done(&a)
}

fn quick(mut a: Vec<i64>, middle: bool) -> Vec<Frame> {
    let mut r = Rec::new(&a);
    fn sort(a: &mut Vec<i64>, lo: i64, hi: i64, middle: bool, r: &mut Rec) {
        if lo >= hi {
            if lo == hi {
                r.sorted.push(lo as usize);
            }
            return;
        }
        let (lu, hu) = (lo as usize, hi as usize);
        if middle {
            let m = (lu + hu) / 2;
            if m != hu {
                a.swap(m, hu);
                r.nswp += 1;
                r.add(a, &[], &[m, hu], "pivot");
            }
        }
        let pv = a[hu];
        let mut i = lo - 1;
        for j in lu..hu {
            r.ncmp += 1;
            r.add(a, &[j, hu], &[], "compare");
            if a[j] <= pv {
                i += 1;
                if i as usize != j {
                    a.swap(i as usize, j);
                    r.nswp += 1;
                    r.add(a, &[], &[i as usize, j], "swap");
                }
            }
        }
        let p = (i + 1) as usize;
        if p != hu {
            a.swap(p, hu);
            r.nswp += 1;
            r.add(a, &[], &[p, hu], "place");
        }
        r.sorted.push(p);
        sort(a, lo, p as i64 - 1, middle, r);
        sort(a, p as i64 + 1, hi, middle, r);
    }
    let n = a.len() as i64;
    sort(&mut a, 0, n - 1, middle, &mut r);
    r.done(&a)
}

fn heap(mut a: Vec<i64>) -> Vec<Frame> {
    let mut r = Rec::new(&a);
    fn sift(a: &mut [i64], mut i: usize, size: usize, r: &mut Rec) {
        loop {
            let (l, rr) = (2 * i + 1, 2 * i + 2);
            if l >= size {
                return;
            }
            let mut big = i;
            r.ncmp += 1;
            r.add(a, &[l, big], &[], "compare");
            if a[l] > a[big] {
                big = l;
            }
            if rr < size {
                r.ncmp += 1;
                r.add(a, &[rr, big], &[], "compare");
                if a[rr] > a[big] {
                    big = rr;
                }
            }
            if big == i {
                return;
            }
            a.swap(i, big);
            r.nswp += 1;
            r.add(a, &[], &[i, big], "swap");
            i = big;
        }
    }
    let n = a.len();
    for i in (0..n / 2).rev() {
        sift(&mut a, i, n, &mut r);
    }
    for end in (1..n).rev() {
        a.swap(0, end);
        r.nswp += 1;
        r.sorted.push(end);
        r.add(&a, &[], &[0, end], "extract");
        sift(&mut a, 0, end, &mut r);
    }
    r.done(&a)
}

fn radix(mut a: Vec<i64>) -> Vec<Frame> {
    let mut r = Rec::new(&a);
    let n = a.len();
    let digits = a.iter().max().map_or(1, |m| m.to_string().len());
    let mut place = 1;
    for _ in 0..digits {
        let mut b: Vec<Vec<i64>> = vec![Vec::new(); 10];
        for (k, &v) in a.iter().enumerate() {
            b[((v / place) % 10) as usize].push(v);
            r.nswp += 1;
            r.add(&a, &[k], &[], "put");
        }
        a = b.into_iter().flatten().collect();
        r.nswp += n as i64;
        r.add(&a, &[], &(0..n).collect::<Vec<_>>(), "collect");
        place *= 10;
    }
    r.done(&a)
}

/// The frames of one sorting lesson with settings given as JSON (`size`, `order`, `seed`, `array`, `pivot`).
pub fn record(topic: &str, params: &serde_json::Value) -> Result<Vec<Frame>, String> {
    let p = P(params);
    let a = make_array(&p, if topic == "shell" { 12 } else { 10 })?;
    Ok(match topic {
        "selection" => selection(a),
        "insertion" => insertion(a),
        "shell" => shell(a),
        "merge" => merge(a),
        "quick" => quick(a, p.str("pivot", "last") == "middle"),
        "heap" => heap(a),
        "radix" => radix(a),
        _ => bubble(a),
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn last_frame_matches_the_lessons() {
        let g: serde_json::Value = serde_json::from_str(include_str!("../tests/golden.json")).unwrap();
        for t in SORTS {
            for c in g["topics"][t].as_array().unwrap() {
                let f = record(t, &c["params"]).unwrap();
                let last = f.last().unwrap();
                assert_eq!(serde_json::json!(last.a), c["result"]["final"], "{t} {}", c["params"]);
                assert_eq!(last.ncmp, c["result"]["cmp"].as_i64().unwrap(), "{t} {}", c["params"]);
                assert_eq!(last.nswp, c["result"]["swp"].as_i64().unwrap(), "{t} {}", c["params"]);
            }
        }
    }
}
