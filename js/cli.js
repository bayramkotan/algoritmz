#!/usr/bin/env node
// algoritmz command line (npm): run any lesson's algorithm and print its result;
// `algoritmz gui` opens the desktop app (pip install algoritmz).
import { spawnSync } from "node:child_process";
import { CHAPTERS, TOPICS, run, version } from "./index.js";

const args = process.argv.slice(2);
const VERSION_FLAGS = ["-v", "-V", "--version", "--Version", "-version", "--v", "--V"];
const help = () =>
  console.log(`algoritmz ${version}

  algoritmz topics                               list the 26 lessons
  algoritmz run bubble [--array "5,1,4,2,8"] [--size 10] [--order random|sorted|reversed|nearly|few] [--seed 7]
  algoritmz run quick --order sorted --pivot middle
  algoritmz run dijkstra --graph city --start A --target G
  algoritmz run lcs --a ABCBDAB --b BDCABA
  algoritmz run nqueens --board 6
  algoritmz gui                                  open the desktop app (needs: pip install algoritmz)
  algoritmz -v | -V | --version`);

function options(rest) {
  const o = {};
  for (let i = 0; i < rest.length; i++) {
    if (!rest[i].startsWith("--")) continue;
    const k = rest[i].slice(2), v = rest[i + 1];
    i++;
    o[k] = v !== undefined && /^-?\d+$/.test(v) ? Number(v) : v;
  }
  return o;
}

if (args.some((a) => VERSION_FLAGS.includes(a))) {
  console.log(`algoritmz ${version}`);
} else if (args[0] === "topics") {
  for (const [ch, keys] of CHAPTERS) console.log(`${ch.padEnd(7)} ${keys.join("  ")}`);
} else if (args[0] === "run" && TOPICS.includes(args[1])) {
  try {
    console.log(JSON.stringify(run(args[1], options(args.slice(2))), null, 1));
  } catch (e) {
    console.error(`error: ${e.message}`);
    process.exit(2);
  }
} else if (args[0] === "gui") {
  for (const py of ["python3", "python", "py"]) {
    const r = spawnSync(py, ["-m", "algoritmz", "gui"], { stdio: "inherit" });
    if (!r.error) process.exit(r.status ?? 0);
  }
  console.error("algoritmz desktop app not found: pip install algoritmz");
  process.exit(1);
} else {
  help();
}
