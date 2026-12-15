"""Independently verify numerical answers, all main long items and the printed algorithm."""

import ctypes
import heapq
import ipaddress
import itertools
import math
import random
import struct
import subprocess
import sys
import tempfile
import unittest
from collections import Counter, OrderedDict, defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from buffer import search
from buffer_intervals import check as interval_check
from content import LONG, MC, code41, ctrlrows


def f32(x):
    return struct.unpack("!f", struct.pack("!f", x))[0]


def hex32(x):
    return struct.pack("!f", x).hex().upper()


def memory(c, seed):
    arrays = [0x00400FC0, 0x00500FC0, c]
    frames = {}
    rng = random.Random(seed)
    distinct = iter(rng.sample(range(1, 2**19), 6))
    tlb = OrderedDict()
    sets = [OrderedDict() for _ in range(32)]
    trans = miss = wb = 0
    for i in range(32):
        for j, start in enumerate(arrays):
            write = j == 2
            addr = start + 4 * i
            vp, off = divmod(addr, 4096)
            if vp not in frames:
                frames[vp] = next(distinct)
            if vp not in tlb:
                trans += 1
                if len(tlb) == 4:
                    tlb.popitem(last=False)
                tlb[vp] = frames[vp]
            tlb.move_to_end(vp)
            pa = tlb[vp] * 4096 + off
            tag, group = divmod(pa // 64, 32)
            cache = sets[group]
            if tag not in cache:
                miss += 1
                if len(cache) == 2:
                    wb += int(cache.popitem(last=False)[1])
                cache[tag] = False
            cache[tag] |= write
            cache.move_to_end(tag)
    return trans, miss, wb, (miss + wb) * 64


def split(start, n, mtu):
    length = (mtu - 20) // 8 * 8
    while n > mtu - 20:
        yield start, length
        n -= length
        start += length
    yield start, n


class Paper(unittest.TestCase):
    def test_01_structure(self):
        self.assertEqual([r["n"] for r in MC + LONG], list(range(1, 48)))
        self.assertEqual("".join(r["ans"] for r in MC), "BBACCDDADBADCCDBABCABADCABCCDBDCACADCABB")
        pts = Counter()
        for r in MC + LONG:
            if r["n"] <= 40:
                self.assertEqual(len(set(r["opts"])), 4)
                pts[r["tag"][0]] += 2
            else:
                self.assertEqual(len(r["parts"]), len(r["solutions"]))
                self.assertEqual(sum(x for x, t in r["parts"]), r["pts"])
                pts[r["tag"][0]] += r["pts"]
        self.assertEqual(pts, Counter(D=45, C=45, O=35, N=25))

    def test_02_stack_and_trees(self):
        outputs = set()

        def visit(n, stack, out):
            if out[:3] != (3, 2, 5)[: min(3, len(out))]:
                return
            if len(out) == 7:
                outputs.add(out[3:5])
                return
            if n <= 7 and len(stack) < 3:
                visit(n + 1, stack + (n,), out)
            if stack:
                visit(n, stack[:-1], out + stack[-1:])

        visit(1, (), ())
        self.assertEqual(outputs & {(1, 4), (4, 7), (6, 1), (7, 6)}, {(4, 7)})

        def post(pre, ino):
            if not pre:
                return []
            t = ino.index(pre[0])
            return post(pre[1 : 1 + t], ino[:t]) + post(pre[1 + t :], ino[t + 1 :]) + [pre[0]]

        self.assertEqual(
            post([1, 2, 4, 5, 8, 3, 6, 7], [4, 2, 5, 8, 1, 6, 3, 7]), [4, 8, 5, 2, 6, 7, 3, 1]
        )
        self.assertEqual(
            next(h for h in range(1, 10) if sum(min(2**j, 8) for j in range(h)) >= 24), 6
        )
        heap = [2, 3, 5, 7, 8, 9]
        cost = 0
        while len(heap) > 1:
            p = heapq.heappop(heap) + heapq.heappop(heap)
            cost += p
            heapq.heappush(heap, p)
        self.assertEqual(34 * 3 - cost, 19)

        def topo(P):
            return all(P.index(a) < P.index(b) for a, b in ["AC", "AD", "BD", "CE", "DE", "DF", "EF"])

        self.assertEqual(sum(map(topo, itertools.permutations("ABCDEF"))), 5)
        self.assertEqual((2**3 - 1, sum(2**k for k in (1, 3, 5))), (7, 42))
        self.assertEqual(4 + 4 + 4 * 2, 16)

    def test_09_hash_and_performance(self):
        a = [None] * 7
        for k in (19, 14, 5, 21, 12):
            j = k % 7
            while a[j] is not None:
                j = (j + 1) % 7
            a[j] = k
        self.assertEqual(
            sum(next(n + 1 for n in range(7) if a[(k + n) % 7] is None) for k in range(7)), 22
        )
        self.assertEqual(math.ceil(math.log(100, 5)) * 2000, 6000)
        self.assertAlmostEqual(0.8 * 1.8 / 1.5, 0.96)
        self.assertEqual((-3 < 65535, ctypes.c_uint(-3).value < 65535), (True, False))
        x = f32(2**24)
        self.assertEqual((hex32(f32(f32(x + 1) + 1)), hex32(f32(x + 2))), ("4B800000", "4B800001"))
        self.assertEqual((512 * (32 - 5 - 8 + 2) + 256) // 8, 1376)
        self.assertEqual(
            int.from_bytes(bytes([0x80, 0xF1]), "little", signed=True) & 0xFFFFFFFF, 0xFFFFF180
        )
        self.assertEqual(round(64 * 100 / 12), 533)

    def test_26_process_and_memory(self):
        todo = [5, 3, 1]
        arrive = [0, 1, 2]
        time = 0
        work = deque([0])
        done = {}
        while work:
            p = work.popleft()
            amount = min(2, todo[p])
            for j in range(3):
                if time < arrive[j] <= time + amount:
                    work.append(j)
            time += amount
            todo[p] -= amount
            if todo[p]:
                work.append(p)
            else:
                done[p] = time
        self.assertEqual(sum(done.values()) - sum(arrive) - 9, 10)
        frames = [3, 1, 4]
        bits = [1, 0, 1]
        hand = 0
        replaced = []
        for v in [2, 3, 5, 1]:
            if v in frames:
                bits[frames.index(v)] = 1
                continue
            while bits[hand]:
                bits[hand] = 0
                hand = (hand + 1) % 3
            replaced.append(frames[hand])
            frames[hand] = v
            bits[hand] = 1
            hand = (hand + 1) % 3
        self.assertEqual(replaced, [1, 4, 3])
        path = (80, 85, 125, 161, 190, 199, 0, 36, 43, 75)
        self.assertEqual(sum(abs(a - b) for a, b in zip(path, path[1:])), 393)

    def test_34_network_mc(self):
        self.assertEqual(3 * math.log2(64), 18)
        self.assertEqual(2 ** (18 / (2 * 3)), 8)
        self.assertEqual(set((7 + i) % 8 for i in range(4)) - {7, 0, 1}, {2})
        self.assertEqual(32 + 320 + 32 + 16 * 3, 432)
        got = set()
        expected = 1001
        acks = []
        for start, n in [(1501, 300), (1001, 600)]:
            got.update(range(start, start + n))
            while expected in got:
                expected += 1
            acks.append(expected)
        self.assertEqual(acks, [1001, 1801])
        self.assertEqual(min(5000, 4500) - (8701 - 6001), 1800)

    def test_41_as_printed(self):
        with tempfile.TemporaryDirectory() as t:
            c = Path(t) / "q41.c"
            c.write_text(code41)
            so = Path(t) / "q41.so"
            subprocess.run(
                [
                    "cc",
                    "-std=c11",
                    "-O2",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    "-pedantic",
                    "-fPIC",
                    "-shared",
                    str(c),
                    "-o",
                    str(so),
                ],
                check=True,
            )
            fn = ctypes.CDLL(str(so)).countPairs
            I = ctypes.c_int
            P = ctypes.POINTER(I)
            fn.argtypes = P, I, P, I, I
            fn.restype = ctypes.c_longlong
            vals = (-(2**31), -2, -1, 0, 1, 2, 2**31 - 1)
            arrays = [
                (v, (I * n)(*v))
                for n in range(1, 5)
                for v in itertools.combinations_with_replacement(vals, n)
            ]
            for A, a in arrays:
                for B, b in arrays:
                    for d in [0, 1, 2, 2**31 - 1]:
                        result = fn(a, len(A), b, len(B), d)
                        self.assertEqual(result, sum(0 <= y - x <= d for x in A for y in B))
                self.assertEqual(tuple(a), A)
            v = (I * 1000000)()
            self.assertEqual(fn(v, len(v), v, len(v), 0), 10**12)
            print(
                "C11 full-domain boundary combinations tested:",
                len(arrays) ** 2 * 4,
                "+ one million equal keys",
            )

    def test_42_graph_independent(self):
        u = [0, 2, 4, 6, 7, 8, 9]
        v = [1, 2, 2, 3, 3, 4, 5, 5, 2]
        paths = defaultdict(list)

        def dfs(p):
            i = p[-1]
            paths[i].append(len(p) - 1)
            for k in v[u[i] : u[i + 1]]:
                if k not in p:
                    dfs(p + [k])

        dfs([0])
        self.assertEqual([min(paths[i]) for i in range(6)], [0, 1, 1, 2, 2, 3])
        self.assertEqual([paths[i].count(min(paths[i])) for i in range(6)], [1, 1, 1, 2, 1, 3])
        self.assertEqual((4 * (len(u) + len(v)), 6**2), (64, 36))

    def test_43_branch_and_memory(self):
        target = 0x00402000
        pc = target + 8 * 4
        code = (5 << 26) | (4 << 21) | (((target - (pc + 4)) // 4) & 0xFFFF)
        self.assertEqual(code, 0x1480FFF7)
        self.assertEqual(
            [r[1:] for r in ctrlrows],
            [[1, 0, 0, 1, 1], [0, 0, 0, 1, 0], [1, 0, 1, 0, "×"], [0, 1, 0, 0, "×"]],
        )
        for seed in range(500):
            self.assertEqual(memory(0x00600FC0, seed), (6, 96, 30, 8064))
            self.assertEqual(memory(0x00601000, seed), (5, 6, 1, 448))

    def test_45_broadcast(self):
        for n in [2, 3, 4, 6, 10, 16, 32, 100]:
            states, edges, end, bad = search(n)
            self.assertFalse(bad)
            self.assertEqual(end, 1)
            if n == 16:
                self.assertEqual((states, edges), (2067, 4892))
            self.assertTrue(interval_check(n)[0])
        self.assertTrue(search(2, merged=True)[3])
        self.assertEqual(interval_check(16), (True, 3705, 9088, 1))
        self.assertFalse(interval_check(2, True)[0])

    def test_46_paging(self):
        for address, d, t, a, b in [
            (0x40323A, 0x100000, 0x312000, 0x100004, 0x31200C),
            (0x80723A, 0x200000, 0x456000, 0x200008, 0x45601C),
        ]:
            self.assertEqual((d + 4 * (address >> 22), t + 4 * ((address >> 12) & 1023)), (a, b))
            self.assertEqual((0xABC << 12) | (address & 4095), 0x00ABC23A)

    def test_47_network(self):
        pools = list(ipaddress.ip_network("172.20.8.0/24").subnets(prefixlen_diff=3))
        for start, n, needed in [(0, 4, 120), (4, 2, 60), (6, 1, 28), (7, 1, 28)]:
            c = list(ipaddress.collapse_addresses(pools[start : start + n]))
            self.assertEqual(len(c), 1)
            self.assertTrue(c[0].num_addresses - 2 >= needed > c[0].num_addresses // 2 - 2)
        self.assertEqual(str(next(ipaddress.collapse_addresses(pools[6:]))), "172.20.8.192/26")
        self.assertIn(ipaddress.ip_address("172.20.8.230"), pools[7])
        pieces = [
            (n + 20, off // 8, int(off + n < 1000), 64 - 2)
            for a, z in split(0, 1000, 620)
            for off, n in split(a, z, 460)
        ]
        self.assertEqual(pieces, [(460, 0, 1, 62), (180, 55, 1, 62), (420, 75, 0, 62)])

    def test_supplementary(self):
        # Final shape under left-to-right three-way key comparisons.
        rt = [30, 45]
        leaves = [[15, 18, 20, 25], [35, 40], [60, 70]]
        total = 0
        for target in rt + sum(leaves, []):
            for i, x in enumerate(rt):
                total += 1
                if x >= target:
                    break
            if target not in rt:
                c = sum(z < target for z in rt)
                total += leaves[c].index(target) + 1
        self.assertEqual(total, 31)
        with tempfile.TemporaryDirectory() as t:
            exe = Path(t) / "extD"
            subprocess.run(
                [
                    "cc",
                    "-std=c11",
                    "-O2",
                    "-pedantic",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    str(HERE / "extD.c"),
                    "-o",
                    str(exe),
                ],
                check=True,
            )
            subprocess.run([str(exe)], check=True)
        for s in ("extC.py", "extO.py", "extN.py"):
            subprocess.run([sys.executable, str(HERE / s)], check=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
