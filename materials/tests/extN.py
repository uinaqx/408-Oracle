"""可独立运行的 TCP 专项题复核。仅依赖 Python 3 标准库。

运行 python3 extN.py。按题设的批处理与窗口规则模拟，不模拟通用 TCP 实现。
先逐段模拟客户端和服务端的事件，再用独立的轮次与窗口计数复查。
"""

import unittest
from collections import namedtuple
from fractions import Fraction
from heapq import heappop, heappush
from itertools import count

Segment = namedtuple("Segment", "number seq size")
Step = namedtuple("Step", "time acks sent repair threshold cwnd flight available")
Result = namedtuple("Result", "steps segments replies duplicates finish")


def simulate(*, loss=True, mss=1000, rtt=12, isn=3000, total=10500):
    """事件队列中逐段收数据、逐段回 ACK，时间单位 ms，窗口以 MSS 计。"""
    if mss <= 0 or rtt <= 0 or total <= 0:
        raise ValueError("窗口单位、往返时间与文件长度须为正")
    if loss and total < 7 * mss:
        raise ValueError("该丢包练习要求首发的 7 段均为整段，以产生三个重复确认")
    half = Fraction(rtt, 2)
    rwnd = 4 * mss
    snd_una = snd_nxt = rcv_nxt = isn + 1
    stop = snd_una + total
    cwnd, ssthresh = 1, 8
    out_of_order = {}
    sent = {}
    repairs = 0
    duplicates = 0
    dup_log, steps, replies = [], [], []
    pending = []
    seqnum = count()
    in_recovery = False

    def event(time, kind, payload=None):
        heappush(pending, (time, next(seqnum), kind, payload))

    event(0, "SYN")
    while pending:
        t = pending[0][0]
        batch = []
        while pending and pending[0][0] == t:
            _, _, kind, item = heappop(pending)
            batch.append((kind, item))
        # 本题只有正向数据与反向纯 ACK，非零单向时延下两种事件不会同刻相遇。
        kind = batch[0][0]
        assert all(k == kind for k, _ in batch)
        if kind == "SYN":
            event(t + half, "at_S_SYN")
            continue
        if kind == "at_S_SYN":
            event(t + half, "at_C_SYN_ACK")
            continue
        if kind == "at_S_data":
            for _, seg in batch:
                assert rcv_nxt <= seg.seq and seg.seq + seg.size <= rcv_nxt + rwnd
                out_of_order[seg.seq] = seg.size
                while rcv_nxt in out_of_order:
                    rcv_nxt += out_of_order.pop(rcv_nxt)
                replies.append((t, seg.number, rcv_nxt))
                event(t + half, "at_C_ACK", rcv_nxt)
            continue
        # 客户端收到 SYN+ACK 的同一时刻可发纯 ACK 和首批数据。
        assert kind in {"at_C_SYN_ACK", "at_C_ACK"}
        acks = tuple(x for _, x in batch) if kind == "at_C_ACK" else ()
        repair = None
        avoidance = not in_recovery and cwnd >= ssthresh
        advanced = False
        for ack in acks:
            assert snd_una <= ack <= snd_nxt
            if ack == snd_una:
                duplicates += 1
                outstanding = snd_nxt - snd_una
                dup_log.append((t, ack, outstanding, min(cwnd * mss, rwnd) - outstanding))
                if duplicates == 3:
                    assert outstanding % (2 * mss) == 0
                    ssthresh = outstanding // (2 * mss)
                    in_recovery = True
                    repair = sent[snd_una]
                continue
            snd_una, duplicates = ack, 0
            advanced = True
            if in_recovery:
                assert ack == snd_nxt
                cwnd = ssthresh
                in_recovery = False
            elif cwnd < ssthresh:
                cwnd += 1
        if avoidance and advanced and snd_una == snd_nxt:
            cwnd += 1
        outstanding = snd_nxt - snd_una
        available = 0 if in_recovery else min(cwnd * mss, rwnd) - outstanding
        assert available >= 0
        new = []
        if repair:
            repairs += 1
            event(t + half, "at_S_data", repair)
        room = available
        while snd_nxt < stop:
            length = min(mss, stop - snd_nxt)
            if length > room:
                break
            segment = Segment(len(sent) + 1, snd_nxt, length)
            sent[snd_nxt] = segment
            new.append(segment.number)
            room -= length
            snd_nxt += length
            if not (loss and segment.number == 4):
                event(t + half, "at_S_data", segment)
        steps.append(
            Step(
                t,
                acks,
                tuple(new),
                repair.number if repair else None,
                ssthresh,
                cwnd,
                outstanding,
                available,
            )
        )
    assert snd_una == snd_nxt == rcv_nxt == stop
    assert not out_of_order and repairs == int(loss)
    return Result(steps, list(sent.values()), replies, dup_log, steps[-1].time)


def completion_by_rounds(total, mss, rtt, loss):
    """不同算法的交叉核验。前 1、2、4 段确认后，按剩余窗口容量扣减。"""
    if total < 7 * mss:
        raise ValueError("轮次对照式要求已发送三轮完整数据")
    rounds = 1 + 3 + int(loss)  # 建连、三轮、必要时一轮修复
    remaining = total - 7 * mss
    cap = 2 if loss else 4
    while remaining > 0:
        remaining -= cap * mss
        rounds += 1
        cap = min(4, cap + 1)
    return rounds * rtt


class CheckTCP(unittest.TestCase):
    def test_segment_boundaries_and_clocks(self):
        r = simulate()
        self.assertEqual(r.segments[3], Segment(4, 6001, 1000))
        self.assertEqual(r.segments[-1], Segment(11, 13001, 500))
        self.assertEqual(
            [(s.time, s.sent) for s in r.steps],
            [
                (12, (1,)),
                (24, (2, 3)),
                (36, (4, 5, 6, 7)),
                (48, ()),
                (60, (8, 9)),
                (72, (10, 11)),
                (84, ()),
            ],
        )
        self.assertEqual(r.steps[2].available, 4000)
        self.assertEqual(r.steps[-1].acks, (13001, 13501))

    def test_gap_and_recovery(self):
        r = simulate()
        self.assertEqual(
            r.replies[3:7], [(42, 5, 6001), (42, 6, 6001), (42, 7, 6001), (54, 4, 10001)]
        )
        self.assertEqual(r.duplicates, [(48, 6001, 4000, 0)] * 3)
        self.assertEqual([(s.time, s.repair) for s in r.steps if s.repair], [(48, 4)])
        self.assertEqual(r.steps[4], Step(60, (10001,), (8, 9), None, 2, 2, 0, 2000))
        self.assertEqual(r.steps[5].available, 3000)

    def test_lossless_baseline(self):
        normal = simulate(loss=False)
        self.assertEqual(normal.duplicates, [])
        self.assertEqual(normal.steps[3].sent, (8, 9, 10, 11))
        self.assertEqual((normal.steps[3].cwnd, normal.steps[3].available), (8, 4000))
        self.assertEqual(normal.finish, 60)
        self.assertEqual(simulate().finish - normal.finish, 24)

    def test_parametric_oracle(self):
        for size in (256, 600, 1000, 1460):
            for rtt in (3, 12, 21):
                for length in (
                    7 * size,
                    9 * size,
                    9 * size + 1,
                    21 * size // 2,
                    11 * size,
                    12 * size,
                    12 * size + 1,
                    40 * size + 13,
                ):
                    for loss in (False, True):
                        r = simulate(mss=size, rtt=rtt, total=length, loss=loss, isn=500)
                        self.assertEqual(r.finish, completion_by_rounds(length, size, rtt, loss))
                        self.assertEqual(r.steps[-1].acks[-1], 501 + length)
                        self.assertEqual(sum(s.size for s in r.segments), length)


if __name__ == "__main__":
    for lost in (True, False):
        answer = simulate(loss=lost)
        print("第 4 段首次丢失" if lost else "对照组无丢失")
        for step in answer.steps:
            print(f"{str(step.time):>3} ms  ACK {step.acks}  新发 {step.sent}  重传 {step.repair}")
    unittest.main(verbosity=2)
