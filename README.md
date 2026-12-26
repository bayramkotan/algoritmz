# algoritmz

**Learn algorithms by watching them run: sorting, searching, data structures, graphs, dynamic programming, recursion and backtracking, string search, numbers and geometry, one operation at a time.**

algoritmz is an educational desktop app. Every lesson runs a real algorithm, records every
comparison, swap, visit and table cell, and lets you play, pause, step and scrub through it like
a video. Every value on screen is a value the algorithm actually produced; every bar, node, cell
and pointer can be clicked for an explanation in plain language, in detail or as a formula.

It belongs with [qubitz](https://github.com/bayramkotan/qubitz) (quantum computing),
[neurz](https://github.com/bayramkotan/neurz) (RNN, LSTM, GRU and CNN) and
[mindz](https://github.com/bayramkotan/mindz) (machine learning, NLP and Transformers).

![Quick sort](docs/quick.png)

## What you can watch

Forty-two lessons in eight chapters.

| Chapter | Lesson | What is animated |
|---|---|---|
| **Sorting** | **Bubble sort** | neighbours compared and swapped, the largest floating to the end every pass, early exit |
| | **Selection sort** | the smallest of the rest searched, one swap per pass |
| | **Insertion sort** | the key lifted out, larger ones shifting right, the key dropped into the gap |
| | **Shell sort** | insertion sort over far-apart elements, the gap halving down to 1 |
| | **Merge sort** | the array split in halves, the helper array, two sorted halves merged front by front |
| | **Quick sort** | the pivot, the small zone growing (Lomuto), the pivot landing in its final place; last or middle pivot |
| | **Heap sort** | the array drawn as a tree, sift-down, the max-heap, the largest pulled to the end |
| | **Counting sort** | the count array, prefix sums, a stable placement from the back, no comparisons |
| | **Radix sort** | ten buckets, digit by digit, no comparisons at all |
| **Searching** | **Linear search** | every element in turn, against the target line |
| | **Binary search** | lo, mid and hi on a sorted array, half of the range dropped every step |
| **Data structures** | **Stack and queue** | push, pop, peek, LIFO against FIFO, underflow |
| | **Linked list** | nodes and next pointers, walking with cur, insert, delete, reversing in place |
| | **Binary search tree** | insert, search, delete with the successor, the height of the tree |
| | **AVL tree** | balance factors, LL / RR / LR / RL rotations, a tree that stays O(log n) tall |
| | **Trie** | words letter by letter, shared prefixes, word ends, word / prefix / missing look-ups |
| | **Hash table** | k mod m, collisions, chaining or linear probing, the load factor |
| | **Disjoint sets** | union by rank, find with path compression, the forest and parent[] |
| **Graphs** | **Breadth-first search** | the queue, levels from the start, the BFS tree |
| | **Depth-first search** | the call stack, going deep and backing up, discovery and finish order |
| | **Dijkstra** | the distance table, the priority queue, relaxation, the shortest path |
| | **Bellman-Ford** | rounds of relaxation with negative weights, early exit, negative cycle detection |
| | **Floyd-Warshall** | the distance matrix, every node tried as a stopover |
| | **A\* search** | f = g + h on a grid, the open and closed lists, Manhattan against zero heuristic |
| | **Minimum spanning tree** | Kruskal: sorted edges, union-find components, rejected cycles |
| | **Prim** | the tree growing from one node, the keys, the cheapest edge across the cut |
| | **Topological sort** | Kahn: in-degrees, the ready queue, cycle detection |
| **Dynamic programming** | **Fibonacci** | the call tree of plain recursion, the memo, the bottom-up table |
| | **Coin change** | the fewest coins for every amount, greedy against the true best |
| | **Longest increasing subsequence** | L[i] and prev[i], the run traced back |
| | **Knapsack** | the 0/1 table cell by cell, take or leave, the traceback |
| | **Longest common subsequence** | the table, matches on the diagonal, the shared letters traced back |
| | **Edit distance** | delete, insert or replace, the cheapest of three, the edits traced back |
| | **Matrix chain** | the cost table by chain length, the best split, the parenthesisation |
| **Recursion · backtracking** | **Towers of Hanoi** | every move with the call stack, 2ⁿ − 1 |
| | **N queens** | queens placed row by row, conflicts, backtracking |
| | **Sudoku** | 4×4, 6×6 and 9×9 puzzles, clashes in row, column and box, backtracking |
| **String search** | **KMP** | the prefix table π, the pattern sliding without stepping back in the text |
| | **Rabin-Karp** | the rolling hash, hash hits, spurious hits checked letter by letter |
| | **Boyer-Moore** | right-to-left comparison, the bad-character rule, long jumps |
| **Numbers · geometry** | **Sieve of Eratosthenes** | primes crossing out their multiples from p², stopping at √n |
| | **Convex hull** | Andrew's monotone chain, left and right turns, the stack of the hull |

![Dijkstra](docs/dijkstra.png)

- **Playback:** play / pause, step forward and back, jump to start or end, loop, speed 0.25×–8×, a timeline grouped by pass, node or row that you can click or drag. Swaps, moving disks and new nodes are animated.
- **Click to learn:** every element opens a short bubble; the right panel explains it at three levels (Simple · Detailed · Math) with links to related concepts. 147 concepts in all.
- **Code panel:** pseudo-code and Python of every algorithm next to the diagram, the line of the current step lit up (Ctrl+K).
- **Lessons:** a guided lesson per algorithm, each step jumping to the moment it talks about, and three questions with an explanation of the right answer.
- **Race and complexity lab** (Ctrl+J): up to four sorting algorithms side by side on the same array, and comparisons or writes against n up to 400 as a chart next to the n²/2 and n log n curves.
- **Your own data** (Ctrl+D): drag bars to change values, add and remove them; draw your own graph (nodes, edges, weights) for BFS, DFS, Dijkstra, Bellman-Ford, Floyd-Warshall, Kruskal, Prim and the topological sort; paint walls and move start and goal for A*; import and export as CSV or JSON.
- **Change everything:** your own array, its size, its starting order (random, sorted, reversed, nearly sorted, few distinct values), the pivot, the value to find, your own stack, queue and list operations, keys for the tree and the hash table, buckets and collision handling, three graphs and three DAGs, start and target nodes, four maps and two heuristics for A*, Fibonacci's method, knapsack items and capacity, your own texts for LCS, edit distance and KMP, disks, board size. The run is recomputed at once.
- **Counters:** comparisons, swaps and writes, expanded cells, tries and backtracks, filled cells, calls and memo hits are counted live next to the complexity.
- **Ten interface languages:** Turkish and English in full (the narration of every step, every concept at three levels, every lesson and question); Azerbaijani, German, French, Spanish, Russian, Arabic, Persian and Chinese for the interface, with right-to-left layout for Arabic and Persian (narration and lessons in English for now).
- **Export:** a PDF report of the lesson (cover with the settings, one page per step with the vector diagram, the narration, the operation and the concept, the question with its answer), PNG and SVG pictures, GIF and MP4 animations.
- **Sessions:** save the lessons' settings in a `.algoritmz` file and open it again; recent sessions in the File menu.
- **Settings:** language, theme, fonts with a preview, text and diagram size, playback, export sizes, start-up behaviour, updates (a daily check and one-click update) and the list of shortcuts.
- **10 themes** (Ember, Mint, Night, Paper, Dusk, Fjord, OLED, Sepia, Forest, High contrast).

![Heap sort](docs/heap.png)

![A* search](docs/astar.png)

![Knapsack](docs/knapsack.png)

![Binary search tree](docs/bst.png)

![KMP string search](docs/kmp.png)

![Hash table](docs/hashtable.png)

![N queens](docs/nqueens.png)

![Merge sort (Turkish)](docs/merge.png)

![Bellman-Ford with the code panel](docs/bellman.png)

![Floyd-Warshall](docs/floyd.png)

![AVL tree](docs/avl.png)

![Trie](docs/trie.png)

![Sudoku](docs/sudoku.png)

![Convex hull with the code panel](docs/hull.png)

![Sieve of Eratosthenes (German interface)](docs/sieve.png)

![Race lab](docs/lab_race.png)

![Complexity lab](docs/lab_curves.png)

## Download (portable, nothing to install)

Every release on the [Releases page](https://github.com/bayramkotan/algoritmz/releases) carries ready-to-run builds:

| System | File | How to start |
|---|---|---|
| Windows 10/11 | `algoritmz-<version>-windows-x64.exe` | double-click (SmartScreen: *More info → Run anyway*) |
| Linux x86-64 | `algoritmz-<version>-linux-x86_64.AppImage` | `chmod +x algoritmz-*.AppImage && ./algoritmz-*.AppImage` |
| macOS (Apple silicon) | `algoritmz-<version>-macos-arm64.zip` | unzip, then right-click `algoritmz.app` → *Open* (the app is not notarised) |

## Install

The desktop app (Python, PyPI):

```bash
pip install algoritmz
algoritmz        # or: alz
```

Python 3.10+ with PySide6; runs on Windows, Linux and macOS.

Every one of the 42 algorithms also runs in JavaScript and Rust, with exactly the same results as
the desktop lessons (the same comparisons, swaps, orders, tables and paths; the test suites check
all three against `tests/golden.json`):

```bash
npm install -g algoritmz              # JavaScript (npm)
algoritmz run quick --order sorted --pivot middle

cargo install algoritmz               # Rust (crates.io)
algoritmz run dijkstra --graph city --start A --target G
```

```js
import { run, bubble, dijkstra } from "algoritmz";
bubble({ array: "5, 1, 4, 2, 8" });               // { final, cmp, swp }
dijkstra({ graph: "city", start: "A", target: "G" });  // { dist, path }
run("nqueens", { board: 6 });                      // { board, tries, backs }
```

```rust
let r = algoritmz::run("lcs", &serde_json::json!({"a": "ABCBDAB", "b": "BDCABA"})).unwrap();
// {"lcs": "BCBA", "length": 4}
```

`algoritmz gui` in the npm and Rust versions opens the Python desktop app if it is installed.

A native Rust window for the sorting chapter (egui) comes with every release as `algoritmz-window-linux`, `algoritmz-window-windows.exe` and `algoritmz-window-macos`, or from source:

```bash
cargo install algoritmz --features gui    # then: algoritmz-window
```

## Command line

```bash
alz topics                                   # the 42 lessons
alz run bubble --array "5,1,4,2,8"           # every step with its operation
alz run quick --order sorted --pivot middle
alz run binary --size 20 --target 55
alz run bst --array "50,30,70,20,40,60,80" --remove 50
alz run hashtable --method probe --buckets 11
alz run dijkstra --graph web --start A --target J
alz run astar --maze maze --heuristic zero
alz run fib --n 7 --method naive
alz run editdist --a sunday --b saturday
alz run nqueens --board 6
alz concepts                                 # every concept key
alz explain pivot --level math               # simple | detail | math
alz update                                   # upgrade with this Python's pip
alz -v
```

`--lang tr`, `--lang en` (or az, de, fr, es, ru, ar, fa, zh) may stand anywhere on the line; without it the system language is used.

## Keyboard

| Key | Action |
|---|---|
| Space | play / pause |
| ← / → | step back / forward |
| Home / End | start / end |
| + / − | faster / slower |
| L | loop |
| 1 … 9 | the first nine lessons |
| Ctrl+PgUp / Ctrl+PgDown | previous / next lesson |
| F1 / F2 / F3 | Simple / Detailed / Math explanations |
| Ctrl+B / Ctrl+E | left / right panel |
| Ctrl+L | lesson |
| Ctrl+K | code panel |
| Ctrl+J | race and complexity lab |
| Ctrl+D | draw your own data |
| Ctrl+N / Ctrl+O / Ctrl+S | new / open / save session |
| Ctrl+P | PDF report |
| Ctrl+Shift+E | PNG of this step |
| Ctrl+R | reset the lesson's settings |
| F11 | full screen |
| Ctrl+, | settings |

## How it works

`src/algoritmz/core/` runs each algorithm once and records every operation as a frame (phase,
the whole state of the algorithm, the operation written out with its own values, the concept it
explains). The window only moves through these frames, so pausing, stepping back and scrubbing
never recompute anything. Random arrays and keys come from a tiny 32-bit generator (mulberry32)
that gives the same numbers in Python, JavaScript and Rust.

## Development

```bash
git clone https://github.com/bayramkotan/algoritmz && cd algoritmz
pip install -e .[dev]
pytest -q                     # Python
npm test                      # JavaScript
cargo test                    # Rust
python tools/make_golden.py   # after changing an algorithm: the contract with the ports
python tools/shot.py quick 20 out.png --lang tr   # render one step of a lesson to PNG
python packaging/build.py     # portable build for this system
```

## License

MIT © 2026 Bayram Kotan. Bundled fonts: Inter and JetBrains Mono (SIL Open Font License).
