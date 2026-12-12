"""Data structures: stack and queue, linked list, binary search tree, hash table.
Every operation is carried out for real and recorded step by step."""
from __future__ import annotations

from .rng import Rng
from .trace import Recorder, Trace


class OpsError(ValueError):
    """The operation list cannot be read; the message is a key of the interface texts."""


WORDS = {
    "push": "push", "ekle": "push", "enqueue": "push", "add": "push", "put": "push",
    "pop": "pop", "çıkar": "pop", "cikar": "pop", "dequeue": "pop", "al": "pop", "remove": "pop",
    "peek": "peek", "bak": "peek", "top": "peek", "front": "peek",
    "append": "append", "sona": "append", "prepend": "prepend", "başa": "prepend", "basa": "prepend",
    "insert": "insert", "araya": "insert", "find": "find", "bul": "find", "ara": "find",
    "delete": "delete", "sil": "delete", "reverse": "reverse", "ters": "reverse", "çevir": "reverse",
}


def parse_ops(text: str, allowed: set[str]) -> list[tuple]:
    """'push 5, pop, insert 1 9' → [("push", 5), ("pop",), ("insert", 1, 9)]"""
    out = []
    for chunk in text.replace(";", ",").replace("\n", ",").split(","):
        words = chunk.strip().lower().split()
        if not words:
            continue
        op = WORDS.get(words[0])
        if op is None or op not in allowed:
            raise OpsError("ops_bad")
        try:
            nums = [int(float(w)) for w in words[1:]]
        except ValueError:
            raise OpsError("ops_bad") from None
        need = {"push": 1, "append": 1, "prepend": 1, "find": 1, "delete": 1, "insert": 2}.get(op, 0)
        if len(nums) != need or any(abs(v) > 999 for v in nums):
            raise OpsError("ops_bad")
        out.append((op, *nums))
    if not out:
        raise OpsError("ops_bad")
    return out[:30]


def distinct_keys(n: int, seed: int, lo: int = 10, span: int = 90) -> list[int]:
    """n different whole numbers from integer draws (same in every language)."""
    r = Rng(int(seed))
    out: list[int] = []
    guard = 0
    while len(out) < n and guard < 10000:
        v = lo + r.below(span)
        guard += 1
        if v not in out:
            out.append(v)
    return out


# ====================================================================== stack and queue
STACK_OPS = "push 5, push 8, push 3, peek, pop, push 7, push 1, pop, pop, pop, pop, pop"


def build_stackqueue(mode="stack", ops="") -> Trace:
    seq = parse_ops(ops or STACK_OPS, {"push", "pop", "peek"})
    rec = Recorder(items=[], op=None, val=None, mode=mode, out=[], hl=-1)
    rec.add("sq_start", "LIFO" if mode == "stack" else "FIFO", "stack" if mode == "stack" else "queue", mode=mode)
    for k, op in enumerate(seq):
        rec.t = k
        items = rec.state["items"]
        if op[0] == "push":
            items.append(op[1])
            rec.set(op="push", val=op[1], hl=len(items) - 1)
            rec.add("sq_push", f"{'push' if mode == 'stack' else 'enqueue'}({op[1]})   ·   size = {len(items)}",
                    "push_pop", active=[f"item:{len(items) - 1}"], v=op[1], n=len(items))
        elif not items:
            rec.set(op=op[0], val=None, hl=-1)
            rec.add("sq_empty", f"{op[0]}() on ∅", "underflow", op=op[0])
        elif op[0] == "peek":
            i = len(items) - 1 if mode == "stack" else 0
            rec.set(op="peek", val=items[i], hl=i)
            rec.add("sq_peek", f"peek() = {items[i]}", "push_pop", active=[f"item:{i}"], v=items[i])
        else:
            i = len(items) - 1 if mode == "stack" else 0
            v = items.pop(i)
            rec.state["out"].append(v)
            rec.set(op="pop", val=v, hl=-1)
            rec.add("sq_pop", f"{'pop' if mode == 'stack' else 'dequeue'}() = {v}   ·   size = {len(items)}",
                    "lifo" if mode == "stack" else "fifo", v=v, n=len(items))
    rec.t = len(seq)
    rec.set(op=None, val=None, hl=-1)
    out = rec.state["out"]
    rec.add("sq_done", f"out = [{', '.join(map(str, out))}]", "stack" if mode == "stack" else "queue",
            out=", ".join(map(str, out)) or "—", mode=mode)
    return rec.trace("stackqueue", result={"items": list(rec.state["items"]), "out": list(out)})


# ====================================================================== linked list
LIST_OPS = "append 4, append 7, prepend 2, append 9, insert 2 5, find 9, delete 7, reverse"


def build_linkedlist(ops="") -> Trace:
    seq = parse_ops(ops or LIST_OPS, {"append", "prepend", "insert", "find", "delete", "reverse"})
    nodes: dict[int, int] = {}       # id → value
    nxt: dict[int, int | None] = {}  # id → next id
    head: list[int | None] = [None]
    ids = [0]
    rec = Recorder(nodes={}, next={}, head=None, slots=[], cur=None, prev=None, new=None, gone=None)

    def order() -> list[int]:
        out, x = [], head[0]
        while x is not None and len(out) <= len(nodes):
            out.append(x)
            x = nxt[x]
        return out

    def snap(**kv) -> None:
        rec.set(nodes={str(k): v for k, v in nodes.items()}, next={str(k): v for k, v in nxt.items()}, head=head[0],
                **kv)

    def new_node(v: int) -> int:
        ids[0] += 1
        nodes[ids[0]] = v
        nxt[ids[0]] = None
        return ids[0]

    snap(slots=[])
    rec.add("ll_start", "head = null", "linked_list")
    for k, op in enumerate(seq):
        rec.t = k
        if op[0] == "prepend":
            x = new_node(op[1])
            nxt[x] = head[0]
            head[0] = x
            snap(slots=order(), cur=None, prev=None, new=x, gone=None)
            rec.add("ll_prepend", f"new({op[1]}).next = head;  head = new", "pointer", active=[f"node:{x}"], v=op[1])
        elif op[0] == "append":
            x = new_node(op[1])
            if head[0] is None:
                head[0] = x
            else:
                c = head[0]
                while True:
                    snap(slots=order() + [x], cur=c, prev=None, new=x, gone=None)
                    rec.add("ll_walk", f"cur = {nodes[c]}" + ("   ·   cur.next = null" if nxt[c] is None else ""),
                            "traversal", active=[f"node:{c}"], v=nodes[c])
                    if nxt[c] is None:
                        break
                    c = nxt[c]
                nxt[c] = x
            snap(slots=order(), cur=None, prev=None, new=x, gone=None)
            rec.add("ll_append", f"last.next = new({op[1]})", "pointer", active=[f"node:{x}"], v=op[1])
        elif op[0] == "insert":
            pos, v = op[1], op[2]
            o = order()
            pos = max(0, min(pos, len(o)))
            x = new_node(v)
            if pos == 0:
                nxt[x] = head[0]
                head[0] = x
            else:
                c = head[0]
                for step in range(pos):
                    snap(slots=o[:pos] + [x] + o[pos:], cur=c, prev=None, new=x, gone=None)
                    rec.add("ll_walk", f"cur = {nodes[c]}   ·   {step + 1} / {pos}", "traversal", active=[f"node:{c}"],
                            v=nodes[c])
                    if step < pos - 1:
                        c = nxt[c]
                nxt[x] = nxt[c]
                nxt[c] = x
            snap(slots=order(), cur=None, prev=None, new=x, gone=None)
            rec.add("ll_insert", f"new({v}).next = cur.next;  cur.next = new", "pointer", active=[f"node:{x}"], v=v,
                    p=pos)
        elif op[0] == "find":
            c, i, hit = head[0], 0, None
            while c is not None:
                snap(slots=order(), cur=c, prev=None, new=None, gone=None)
                eq = nodes[c] == op[1]
                rec.add("ll_walk", f"cur = {nodes[c]} {'=' if eq else '≠'} {op[1]}", "traversal", active=[f"node:{c}"],
                        v=nodes[c])
                if eq:
                    hit = c
                    break
                c = nxt[c]
                i += 1
            snap(slots=order(), cur=hit, prev=None, new=None, gone=None)
            if hit is not None:
                rec.add("ll_found", f"find({op[1]}) → index {i}   ·   O(n)", "linear_access", active=[f"node:{hit}"],
                        v=op[1], i=i)
            else:
                rec.add("ll_none", f"find({op[1]}) → null", "linear_access", v=op[1])
        elif op[0] == "delete":
            c, p = head[0], None
            while c is not None and nodes[c] != op[1]:
                snap(slots=order(), cur=c, prev=p, new=None, gone=None)
                rec.add("ll_walk", f"cur = {nodes[c]} ≠ {op[1]}", "traversal", active=[f"node:{c}"], v=nodes[c])
                p, c = c, nxt[c]
            if c is None:
                snap(slots=order(), cur=None, prev=None, new=None, gone=None)
                rec.add("ll_none", f"delete({op[1]}) → null", "linear_access", v=op[1])
                continue
            snap(slots=order(), cur=c, prev=p, new=None, gone=c)
            rec.add("ll_unlink", ("head = cur.next" if p is None else f"prev({nodes[p]}).next = cur.next"), "pointer",
                    active=[f"node:{c}"], v=op[1])
            if p is None:
                head[0] = nxt[c]
            else:
                nxt[p] = nxt[c]
            del nodes[c]
            del nxt[c]
            snap(slots=order(), cur=None, prev=None, new=None, gone=None)
            rec.add("ll_delete", f"delete({op[1]})   ·   n = {len(nodes)}", "pointer", v=op[1], n=len(nodes))
        elif op[0] == "reverse":
            slots = order()
            prev, c = None, head[0]
            while c is not None:
                n = nxt[c]
                nxt[c] = prev
                snap(slots=slots, cur=c, prev=prev, new=None, gone=None)
                rec.add("ll_rev", f"{nodes[c]}.next = {nodes[prev] if prev is not None else 'null'}", "reverse_list",
                        active=[f"node:{c}"], v=nodes[c], p=nodes[prev] if prev is not None else "null")
                prev, c = c, n
            head[0] = prev
            snap(slots=order(), cur=None, prev=None, new=None, gone=None)
            rec.add("ll_reversed", "head = " + (str(nodes[prev]) if prev is not None else "null"), "reverse_list")
    rec.t = len(seq)
    vals = [nodes[x] for x in order()]
    snap(slots=order(), cur=None, prev=None, new=None, gone=None)
    rec.add("ll_done", " → ".join(map(str, vals)) + " → null", "linked_list", n=len(vals))
    return rec.trace("linkedlist", result={"values": vals})


# ====================================================================== binary search tree
def build_bst(size=9, seed=5, array="", find=0, remove=0) -> Trace:
    if array and array.strip():
        from .sorting import parse_array
        keys = []
        for v in parse_array(array):
            if v not in keys:
                keys.append(v)
    else:
        keys = distinct_keys(max(2, min(15, int(size))), seed)
    tree: dict[int, dict] = {}
    root: list[int | None] = [None]
    rec = Recorder(tree={}, root=None, cur=None, path=[], new=None, gone=None, succ=None, keys=list(keys), done=0)

    def snap(**kv) -> None:
        rec.set(tree={str(k): dict(v) for k, v in tree.items()}, root=root[0], **kv)

    snap()
    rec.add("bs_start", "keys = [" + ", ".join(map(str, keys)) + "]", "bst_property", n=len(keys))
    step = 0
    for k, key in enumerate(keys):
        rec.t = step
        step += 1
        if root[0] is None:
            tree[key] = {"l": None, "r": None}
            root[0] = key
            snap(cur=None, path=[], new=key, done=k + 1)
            rec.add("bs_root", f"root = {key}", "bst_property", active=[f"node:{key}"], v=key)
            continue
        c, path = root[0], []
        while True:
            path.append(c)
            go = "l" if key < c else "r"
            snap(cur=c, path=list(path), new=None, done=k)
            rec.add("bs_cmp", f"{key} {'<' if go == 'l' else '>'} {c}   →   {'left' if go == 'l' else 'right'}",
                    "bst_property", active=[f"node:{c}"], v=key, c=c, side=go)
            if tree[c][go] is None:
                tree[c][go] = key
                tree[key] = {"l": None, "r": None}
                break
            c = tree[c][go]
        snap(cur=None, path=path + [key], new=key, done=k + 1)
        rec.add("bs_insert", f"{c}.{'left' if key < c else 'right'} = {key}   ·   depth {len(path)}", "tree_height",
                active=[f"node:{key}"], v=key, p=c, d=len(path))

    def height(x) -> int:
        return 0 if x is None else 1 + max(height(tree[x]["l"]), height(tree[x]["r"]))

    target = int(find) if find and int(find) > 0 else keys[Rng(int(seed) + 7).below(len(keys))]
    rec.t = step
    step += 1
    c, path = root[0], []
    while c is not None:
        path.append(c)
        snap(cur=c, path=list(path), new=None)
        if target == c:
            break
        rec.add("bs_find", f"{target} {'<' if target < c else '>'} {c}", "bst_search", active=[f"node:{c}"], v=target,
                c=c, side="l" if target < c else "r")
        c = tree[c]["l"] if target < c else tree[c]["r"]
    if c is not None:
        rec.add("bs_found", f"find({target}): {len(path)} cmp   ·   h = {height(root[0])}", "bst_search",
                active=[f"node:{c}"], v=target, k=len(path), h=height(root[0]))
    else:
        snap(cur=None, path=path)
        rec.add("bs_none", f"find({target}) → null   ·   {len(path)} cmp", "bst_search", v=target, k=len(path))

    # delete: by default a node with two children, which shows the successor
    if remove and int(remove) > 0:
        gone = int(remove)
    else:   # the first key with two children: the most interesting case
        gone = next((k for k in keys if tree[k]["l"] is not None and tree[k]["r"] is not None), root[0])
    rec.t = step
    parent, c = None, root[0]
    path = []
    while c is not None and c != gone:
        path.append(c)
        snap(cur=c, path=list(path), new=None)
        rec.add("bs_find", f"{gone} {'<' if gone < c else '>'} {c}", "bst_search", active=[f"node:{c}"], v=gone, c=c,
                side="l" if gone < c else "r")
        parent, c = c, (tree[c]["l"] if gone < c else tree[c]["r"])
    if c is None:
        snap(cur=None, path=path)
        rec.add("bs_none", f"delete({gone}) → null", "bst_search", v=gone, k=len(path))
    else:
        node = tree[c]

        def relink(p, old, new) -> None:
            if p is None:
                root[0] = new
            elif tree[p]["l"] == old:
                tree[p]["l"] = new
            else:
                tree[p]["r"] = new

        if node["l"] is not None and node["r"] is not None:
            sp, s = c, node["r"]
            while tree[s]["l"] is not None:
                snap(cur=s, path=path + [c, s], gone=c, succ=None)
                rec.add("bs_succ_walk", f"{s}.left ≠ null", "successor", active=[f"node:{s}"], v=s)
                sp, s = s, tree[s]["l"]
            snap(cur=s, path=path + [c, s], gone=c, succ=s)
            rec.add("bs_succ", f"successor({c}) = min(right subtree) = {s}", "successor", active=[f"node:{s}"], v=c, s=s)
            # unlink the successor, then put it in c's place
            if sp == c:
                tree[sp]["r"] = tree[s]["r"]
            else:
                tree[sp]["l"] = tree[s]["r"]
            tree[s] = {"l": tree[c]["l"], "r": tree[c]["r"]}
            relink(parent, c, s)
            del tree[c]
            snap(cur=None, path=[], gone=None, succ=s, new=None)
            rec.add("bs_del2", f"delete({c}):  {c} ← {s}", "successor", active=[f"node:{s}"], v=c, s=s)
        else:
            child = node["l"] if node["l"] is not None else node["r"]
            snap(cur=c, path=path + [c], gone=c)
            rec.add("bs_del_mark", f"delete({c}):  children = {0 if child is None else 1}", "bst_delete",
                    active=[f"node:{c}"], v=c, k=0 if child is None else 1)
            relink(parent, c, child)
            del tree[c]
            snap(cur=None, path=[], gone=None, succ=None, new=None)
            rec.add("bs_del1", f"delete({c})   ·   {'leaf' if child is None else f'↑ {child}'}", "bst_delete", v=c,
                    k=0 if child is None else 1)
    rec.t = step + 1

    def inorder(x, out):
        if x is not None:
            inorder(tree[x]["l"], out)
            out.append(x)
            inorder(tree[x]["r"], out)
        return out

    ino = inorder(root[0], [])
    snap(cur=None, path=[], new=None, gone=None, succ=None)
    rec.add("bs_done", "inorder = [" + ", ".join(map(str, ino)) + "]", "inorder", h=height(root[0]), n=len(ino))
    return rec.trace("bst", result={"inorder": ino, "height": height(root[0]), "root": root[0]})


# ====================================================================== hash table
def build_hashtable(size=8, seed=11, array="", buckets=7, method="chain") -> Trace:
    if array and array.strip():
        from .sorting import parse_array
        keys = []
        for v in parse_array(array):
            if v not in keys:
                keys.append(v)
    else:
        keys = distinct_keys(max(2, min(14, int(size))), seed)
    m = max(3, min(13, int(buckets)))
    if method == "probe":
        keys = keys[:m]
        table: list = [None] * m
    else:
        table = [[] for _ in range(m)]
    rec = Recorder(table=table, m=m, method=method, key=None, bucket=-1, probe=[], keys=list(keys), done=0)
    rec.add("ht_start", f"h(k) = k mod {m}", "hash_function", m=m, n=len(keys))
    collisions = 0
    probes = 0
    for k, key in enumerate(keys):
        rec.t = k
        b = key % m
        rec.set(key=key, bucket=b, probe=[], done=k)
        rec.add("ht_hash", f"h({key}) = {key} mod {m} = {b}", "hash_function", active=[f"bucket:{b}"], v=key, b=b, m=m)
        if method == "probe":
            seen = []
            while table[b] is not None:
                collisions += 1
                probes += 1
                seen.append(b)
                rec.set(probe=list(seen), bucket=b)
                rec.add("ht_probe", f"T[{b}] = {table[b]}  ≠ ∅   →   ({b} + 1) mod {m} = {(b + 1) % m}",
                        "linear_probing", active=[f"bucket:{b}"], v=key, b=b, o=table[b], nb=(b + 1) % m)
                b = (b + 1) % m
            table[b] = key
            rec.set(table=list(table), bucket=b, probe=seen, done=k + 1)
            rec.add("ht_put", f"T[{b}] ← {key}", "hash_table", active=[f"bucket:{b}"], v=key, b=b)
        else:
            if table[b]:
                collisions += 1
                rec.add("ht_collide", f"T[{b}] = [{', '.join(map(str, table[b]))}]  ≠ ∅", "collision",
                        active=[f"bucket:{b}"], v=key, b=b, c=len(table[b]))
            table[b].append(key)
            rec.set(table=[list(x) for x in table], done=k + 1)
            rec.add("ht_chain", f"T[{b}].append({key})   ·   len = {len(table[b])}", "chaining", active=[f"bucket:{b}"],
                    v=key, b=b, c=len(table[b]))
    # one lookup at the end: the last key inserted (it had the most competition)
    rec.t = len(keys)
    x = keys[-1]
    b = x % m
    rec.set(key=x, bucket=b, probe=[])
    steps = 1
    if method == "probe":
        seen = []
        while table[b] != x:
            seen.append(b)
            b = (b + 1) % m
            steps += 1
        rec.set(probe=seen, bucket=b)
    else:
        steps = table[b].index(x) + 1
    load = len(keys) / m
    rec.add("ht_lookup", f"get({x}):  h = {x % m}   ·   {steps} cmp", "hash_lookup", active=[f"bucket:{b}"], v=x,
            b=x % m, k=steps)
    rec.t = len(keys) + 1
    rec.set(key=None, bucket=-1, probe=[])
    rec.add("ht_done", f"α = n / m = {len(keys)} / {m} = {load:.2f}   ·   collisions = {collisions}", "load_factor",
            n=len(keys), m=m, a=f"{load:.2f}", c=collisions)
    return rec.trace("hashtable", result={"table": table, "collisions": collisions, "probes": probes})
