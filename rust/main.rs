//! algoritmz command line (crates.io): run any lesson's algorithm and print its result as JSON.
//! `algoritmz gui` opens the desktop app (pip install algoritmz).
use serde_json::{Map, Value};
use std::process::{exit, Command};

fn help() {
    println!(
        "algoritmz {}

  algoritmz topics                               list the 26 lessons
  algoritmz run bubble [--array \"5,1,4,2,8\"] [--size 10] [--order random|sorted|reversed|nearly|few] [--seed 7]
  algoritmz run quick --order sorted --pivot middle
  algoritmz run dijkstra --graph city --start A --target G
  algoritmz run lcs --a ABCBDAB --b BDCABA
  algoritmz run nqueens --board 6
  algoritmz gui                                  open the desktop app (needs: pip install algoritmz)
  algoritmz -v | -V | --version",
        algoritmz::VERSION
    );
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let flags = ["-v", "-V", "--version", "--Version", "-version", "--v", "--V"];
    if args.iter().any(|a| flags.contains(&a.as_str())) {
        println!("algoritmz {}", algoritmz::VERSION);
        return;
    }
    match args.first().map(String::as_str) {
        Some("topics") => {
            for (ch, keys) in algoritmz::CHAPTERS {
                println!("{:7} {}", ch, keys.join("  "));
            }
        }
        Some("run") if args.len() > 1 => {
            let mut params = Map::new();
            let mut i = 2;
            while i < args.len() {
                if let Some(k) = args[i].strip_prefix("--") {
                    let v = args.get(i + 1).cloned().unwrap_or_default();
                    let val = v.parse::<i64>().map(Value::from).unwrap_or(Value::String(v));
                    params.insert(k.to_string(), val);
                    i += 1;
                }
                i += 1;
            }
            match algoritmz::run(&args[1], &Value::Object(params)) {
                Ok(v) => println!("{}", serde_json::to_string_pretty(&v).unwrap()),
                Err(e) => {
                    eprintln!("error: {e}");
                    exit(2);
                }
            }
        }
        Some("gui") => {
            for py in ["python3", "python", "py"] {
                if let Ok(s) = Command::new(py).args(["-m", "algoritmz", "gui"]).status() {
                    exit(s.code().unwrap_or(0));
                }
            }
            eprintln!("algoritmz desktop app not found: pip install algoritmz");
            exit(1);
        }
        _ => help(),
    }
}
