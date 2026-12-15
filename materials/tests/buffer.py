#!/usr/bin/env python3
"""双槽广播的有界状态检查，只依赖 Python 3 标准库。

运行 python3 buffer.py --rounds 10。每个进程循环同样多轮，从第 0 项开始。
写者每轮 P(free0), P(free1), 写, V(ready0), V(ready1)。
读者 i 每轮 P(ready_i), 读, V(free_i)。两个 free 初值均为 2，
两个 ready 初值均为 0。错误版本只将 ready 合并为初值 0 的单个信号量。
P 在计数为零时暂不可执行，V 立即增加计数。读写一次各算一个原子动作。
以状态去重的广度优先搜索检查错读、过早复用和所有进程未完成时的死锁。
有限轮次检查不构成无穷执行证明，不对任意调度器声称无饥饿。
"""

import argparse
from collections import deque
from typing import NamedTuple, Tuple


class State(NamedTuple):
    writer: int  # 已完成的写者原子动作数
    reader: Tuple[int, int]  # 两名读者各自已完成的原子动作数
    free: Tuple[int, int]
    ready: Tuple[int, int]  # 合并版只使用下标 0
    slots: Tuple[int, int]  # 最近写入的编号，-1 表示尚未写入


START = State(0, (0, 0), (2, 2), (0, 0), (-1, -1))


def put(pair, index, value):
    return (value, pair[1]) if index == 0 else (pair[0], value)


def change(pair, index, delta):
    assert pair[index] + delta >= 0
    return put(pair, index, pair[index] + delta)


class Violation(Exception):
    """到达某个不满足安全条件的动作。"""


def writer_step(state, rounds, merged):
    k, stage = divmod(state.writer, 5)
    if k == rounds:
        return None
    new = state._replace(writer=state.writer + 1)
    if stage < 2:
        if state.free[stage] == 0:
            return None
        new = new._replace(free=change(state.free, stage, -1))
        action = f"P(free{stage})"
    elif stage == 2:
        slot = k % 2
        # 读者的一轮三步。完成了其中的第二步就已读完该项。
        completed_reads = tuple((pc + 1) // 3 for pc in state.reader)
        if k >= 2 and min(completed_reads) < k - 1:
            raise Violation(f"写者第 {k} 轮过早覆盖编号 {k - 2} 的数据")
        new = new._replace(slots=put(state.slots, slot, k))
        action = f"写 B[{slot}] = {k}"
    else:
        channel = 0 if merged else stage - 3
        new = new._replace(ready=change(state.ready, channel, +1))
        action = "V(ready)" if merged else f"V(ready{channel})"
    return new, f"W 第 {k} 轮 {action}"


def reader_step(state, rounds, merged, i):
    k, stage = divmod(state.reader[i], 3)
    if k == rounds:
        return None
    new = state._replace(reader=change(state.reader, i, +1))
    if stage == 0:
        channel = 0 if merged else i
        if state.ready[channel] == 0:
            return None
        new = new._replace(ready=change(state.ready, channel, -1))
        action = "P(ready)" if merged else f"P(ready{channel})"
    elif stage == 1:
        slot = k % 2
        content = state.slots[slot]
        if content != k:
            actual = "尚未写入" if content == -1 else f"编号 {content}"
            raise Violation(f"R{i} 第 {k} 轮读 B[{slot}]，预期编号 {k}，实际{actual}")
        action = f"读 B[{slot}] = {content}"
    else:
        new = new._replace(free=change(state.free, i, +1))
        action = f"V(free{i})"
    return new, f"R{i} 第 {k} 轮 {action}"


def reconstruct(parent, state, last):
    result = [last]
    while parent[state] is not None:
        state, action = parent[state]
        result.append(action)
    return result[::-1]


def search(rounds, merged=False):
    """返回访问的状态数、非出错转移数、终点数和首条最短反例。"""
    if rounds < 1:
        raise ValueError("循环轮数须为正整数")
    queue = deque([START])
    parent = {START: None}
    edges = terminals = 0
    while queue:
        state = queue.popleft()
        if state.writer == 5 * rounds and state.reader == (3 * rounds, 3 * rounds):
            assert state.free == START.free and state.ready == START.ready
            terminals += 1
            continue
        progressed = False
        for actor in range(3):
            try:
                if actor == 0:
                    transition = writer_step(state, rounds, merged)
                else:
                    transition = reader_step(state, rounds, merged, actor - 1)
            except Violation as error:
                return len(parent), edges, terminals, reconstruct(parent, state, str(error))
            if transition is None:
                continue
            progressed = True
            nxt, action = transition
            assert min(*nxt.free, *nxt.ready) >= 0
            edges += 1
            if nxt not in parent:
                parent[nxt] = (state, action)
                queue.append(nxt)
        if not progressed:
            return len(parent), edges, terminals, reconstruct(parent, state, "非终态死锁")
    return len(parent), edges, terminals, []


def main():
    parser = argparse.ArgumentParser(description="穷举双槽广播程序的有界并发状态")
    parser.add_argument("--rounds", type=int, default=10, help="每个进程的循环轮数，至少 2")
    rounds = parser.parse_args().rounds
    if rounds < 2:
        parser.error("合并通知的反例需要至少 2 轮")
    states, edges, terminals, counterexample = search(rounds)
    if counterexample or terminals != 1:
        raise RuntimeError("原方案未通过检查", counterexample)
    print(
        f"原方案每进程 {rounds} 轮。{states} 个状态，{edges} 条转移，"
        f"{terminals} 个终点。未发现错读、过早覆写或死锁。"
    )
    _, _, _, bad = search(rounds, merged=True)
    if not bad:
        raise RuntimeError("尚未检出合并通知的错误")
    print("仅合并 ready 后的最短反例之一")
    for i, step in enumerate(bad, 1):
        print(f"{i:2d}. {step}")


if __name__ == "__main__":
    main()
