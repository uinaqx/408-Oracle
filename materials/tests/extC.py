"""核验计组专项训练 C1、C2。只需 Python 3.8+ 标准库，运行 python3 extC.py。"""

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from random import Random

MASK = (1 << 32) - 1
BASE = 0x1000
ORIGINAL = (1, 2, 3, 4, 5, 6)
MOVE_POINTER = (1, 4, 2, 3, 5, 6)
MOVE_COUNTER = (1, 5, 2, 3, 4, 6)
# 指令序号 -> 目的寄存器、源寄存器。I6 无写回目标。
OPS = {
    1: (5, (1,)),
    2: (3, (3, 5)),
    3: (2, (2, 3)),
    4: (1, (1,)),
    5: (4, (4,)),
    6: (None, (4, 0)),
}


@dataclass(frozen=True)
class Stage:
    label: int
    values: tuple = ()  # ID/EX 读到的源操作数
    value: int = 0  # EX/MEM 为地址或 ALU 值，MEM/WB 为写回值


def destination(stage):
    return OPS[stage.label][0] if stage else None


def reference(words):
    """独立的顺序语义，不经过流水线。"""
    r2 = r3 = 0
    for word in words:
        r3 = (r3 + word) & MASK
        r2 = (r2 + r3) & MASK
    return [0, BASE + 4 * len(words), r2, r3, 0, words[-1]]


def pipeline(order, words):
    """逐拍更新四个级间寄存器，时钟数由最后一个 WB 得出。"""
    assert len(words) > 0 and sorted(order) == list(ORIGINAL)
    mem = {BASE + 4 * i: v for i, v in enumerate(words)}
    regs = [0, BASE, 0, 0, len(words), 0]
    pc = cycles = stalls = branches = retired = 0
    fetch_times, execute_times = defaultdict(list), defaultdict(list)
    controls = defaultdict(list)
    decode = execute = memory = writeback = None
    # 循环之后的顺序指令与题目无关，以空槽跟踪；转移时清空 IF、ID。
    while pc < len(order) or any((decode, execute, memory, writeback)):
        cycles += 1
        assert cycles <= 30 * len(words) + 10, "未按预期结束"
        fetched = Stage(order[pc]) if pc < len(order) else None
        if fetched:
            fetch_times[fetched.label].append(cycles)
        if writeback:
            retired += 1
            dst = destination(writeback)
            if dst is not None:
                regs[dst] = writeback.value

        # MEM 本拍末才产生读数，不能用于本拍 EX。
        next_wb = memory
        if memory and memory.label == 1:
            next_wb = Stage(1, value=mem[memory.value])

        taken, next_mem = False, None
        if execute:
            op = execute.label
            execute_times[op].append(cycles)
            source_values = []
            for reg, read in zip(OPS[op][1], execute.values):
                if destination(memory) == reg:
                    assert memory.label != 1, "漏掉了紧邻取数指令的停顿"
                    sel, v = "01", memory.value
                elif destination(writeback) == reg:
                    sel, v = "10", writeback.value
                else:
                    sel, v = "00", read
                controls[op, reg].append(sel)
                source_values.append(v)
            a = source_values[0]
            if op == 1:
                result = a
            elif op in (2, 3):
                result = a + source_values[1]
            elif op == 4:
                result = a + 4
            elif op == 5:
                result = a - 1
            else:
                taken = a != source_values[1]
                result = 0
            next_mem = Stage(op, value=result & MASK)

        hazard = (
            execute and execute.label == 1 and decode and destination(execute) in OPS[decode.label][1]
        )
        if taken:
            pc, next_id, next_ex = 0, None, None
            branches += 1
        elif hazard:
            next_id, next_ex = decode, None
            stalls += 1
        else:
            next_ex = (
                Stage(decode.label, tuple(regs[k] for k in OPS[decode.label][1])) if decode else None
            )
            next_id = fetched
            pc += 1
        decode, execute, memory, writeback = next_id, next_ex, next_mem, next_wb

    assert regs == reference(words)
    assert retired == len(words) * len(order)
    assert branches == len(words) - 1
    return cycles, stalls, fetch_times, execute_times, controls


def check_pipeline():
    data = list(range(1, 9))
    cycles, stalls, fetch, ex, controls = pipeline(ORIGINAL, data)
    assert (cycles, stalls) == (74, 8)
    assert [ex[i][0] for i in (2, 3, 6)] == [5, 6, 9]
    assert fetch[1][1] == 10
    assert controls[2, 5] == ["10"] * 8
    assert controls[3, 3] == ["01"] * 8
    assert controls[6, 4] == ["01"] * 8
    for order in (MOVE_POINTER, MOVE_COUNTER):
        assert pipeline(order, data)[:2] == (66, 0)
    # 不同轮数、极端值与回绕，验证两种调度保持全部寄存器结果。
    rng = Random(408)
    for n in range(1, 33):
        for words in ([MASK] * n, [rng.getrandbits(32) for _ in range(n)]):
            for order in (ORIGINAL, MOVE_POINTER, MOVE_COUNTER):
                t, h = pipeline(order, words)[:2]
                assert h == (n if order == ORIGINAL else 0)
                assert t == 6 * n + 4 + h + 2 * (n - 1)
    print(
        "C1 通过。首轮 EX 为 5、6、9，下一轮 IF 为 10。"
        "旁路码 10、01、01。原序列 74 拍，两种调整均为 66 拍。"
    )


def check_io():
    """由每个字的到达时刻与每块总线事务累计忙时，用精确有理数核验。"""
    cpu, bus, rate, word = 400_000_000, 100_000_000, 16_000_000, 4
    block = 4096
    requests = block // word
    interval = Fraction(word, rate)
    service = Fraction(24 + 44 * 2, cpu)
    assert interval * cpu == 100
    assert service / interval == Fraction(112, 100)
    end = busy = Fraction(0)
    for i in range(requests):
        arrival = i * interval
        end = max(arrival, end) + service
        busy += Fraction(2, bus)
    duration = Fraction(block, rate)
    assert end > duration
    assert requests == 1024 and busy * 10**6 == Fraction(2048, 100)
    assert busy / duration == Fraction(8, 100)

    def cpu_fraction(b):
        return Fraction(512, cpu) / Fraction(b, rate)

    assert cpu_fraction(block) == Fraction(1, 200)
    # 从最小合法倍数起逐项检查，不依赖预先算好的向上取整。
    least = next(b for b in range(word, block + 1, word) if cpu_fraction(b) <= Fraction(1, 100))
    assert least == 2048
    free = Fraction(6, 100)
    assert busy / duration > free
    least_mhz = next(
        m for m in range(1, 1001) if Fraction(2 * requests, m * 10**6) <= free * duration
    )
    assert least_mhz == 134
    print(
        "C2 通过。中断间隔 100 周期，需 112 周期。DMA 每块 1 024 次，"
        "累计 20.48 μs，总线 8%，CPU 0.5%，最短块 2 048 B，最低 134 MHz。"
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("请使用普通 Python 模式，避免 -O 跳过断言。")
    check_pipeline()
    check_io()
