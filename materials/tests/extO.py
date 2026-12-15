#!/usr/bin/env python3
"""操作系统专项题核算。运行 python3 extO.py，使用 Python 3 标准库。

一、试探四进程的全部 24 种完成次序，实际模拟发放剩余需求和结束归还。
二、建立逐块寻址树，遍历每个待访问字节，模拟盘块首次读入和链接回收。
"""

from itertools import count, permutations

TOTAL = (5, 7, 5)
ALLOC = ((1, 0, 0), (2, 2, 0), (0, 2, 2), (1, 1, 2))
MAXIMUM = ((1, 3, 0), (5, 3, 2), (3, 3, 3), (1, 2, 3))


def plus(*vectors):
    return tuple(map(sum, zip(*vectors)))


def minus(x, y):
    return tuple(u - v for u, v in zip(x, y))


def enough(x, y):
    """逐项检验 x 是否足以满足 y。"""
    return all(u >= v for u, v in zip(x, y))


def simulate_grant(request, maxima=MAXIMUM):
    initial_available = minus(TOTAL, plus(*ALLOC))
    assert enough(initial_available, request)
    assert enough(minus(maxima[1], ALLOC[1]), request)
    alloc = list(ALLOC)
    alloc[1] = plus(alloc[1], request)
    free = minus(TOTAL, plus(*alloc))
    needs = [minus(m, a) for m, a in zip(maxima, alloc)]
    assert all(min(need) >= 0 for need in needs)
    orders = {}
    longest_prefix = {}
    largest = -1
    for order in permutations(range(4)):
        work = free
        path = [work]
        prefix = []
        for process in order:
            if not enough(work, needs[process]):
                break
            work = minus(work, needs[process])
            assert min(work) >= 0
            work = plus(work, maxima[process])
            prefix.append(process + 1)
            path.append(work)
        if len(prefix) == 4:
            assert work == TOTAL
            orders[tuple(prefix)] = path
        if len(prefix) > largest:
            longest_prefix.clear()
            largest = len(prefix)
        if len(prefix) == largest:
            longest_prefix[tuple(prefix)] = path
    return free, needs, orders, longest_prefix


def check_banker():
    free, needs, orders, _ = simulate_grant((0, 0, 0))
    assert free == (1, 2, 1)
    assert needs == [(0, 3, 0), (3, 1, 2), (3, 1, 1), (0, 1, 1)]
    assert set(orders) == {(4, 1, 2, 3), (4, 1, 3, 2)}
    print("初态可用量", free, "剩余需求", needs)
    print("全部安全序列与工作向量", orders)
    _, _, orders_a, _ = simulate_grant((1, 0, 0))
    assert set(orders_a) == {(4, 1, 2, 3)}
    print("申请 A 后的安全序列", orders_a)
    _, _, orders_b, partial = simulate_grant((0, 1, 0))
    assert not orders_b and partial == {(4,): [(1, 1, 1), (2, 2, 3)]}
    print("申请 B 后最长可完成前缀", partial)
    # 不安全与实际死锁不同。P1 的实际需求可小于上界。
    actual = ((1, 2, 0),) + MAXIMUM[1:]
    _, _, example, _ = simulate_grant((0, 1, 0), actual)
    assert (4, 1, 2, 3) in example
    print("P1 实际总需求为 (1, 2, 0) 时的可行顺序", tuple(example))


def check_file():
    block_size, ptr_size, inode_bytes = 1024, 4, 128
    inode_number, table_start = 73, 20
    fanout = block_size // ptr_size
    index, offset = divmod(inode_number * inode_bytes, block_size)
    inode_block = table_start + index
    assert (inode_block, offset) == (29, 128)
    length = 520 * block_size + 17
    # 分配互不重叠的模拟盘块。索引与数据使用同一编号空间。
    addresses = count(1000)
    indices = {}
    names = {}
    data = []

    def new_block(label, is_index=False):
        number = next(addresses)
        names[number] = label
        if is_index:
            indices[number] = []
        return number

    direct = []
    single = double = None
    for n, _ in enumerate(range(0, length, block_size)):
        block = new_block(f"数据{n}")
        data.append(block)
        if n < 4:
            direct.append(block)
        elif n < 4 + fanout:
            if single is None:
                single = new_block("一级间接", True)
            indices[single].append(block)
        else:
            if double is None:
                double = new_block("二级根", True)
            root = indices[double]
            if not root or len(indices[root[-1]]) == fanout:
                assert len(root) < fanout
                root.append(new_block(f"二级下层{len(root)}", True))
            indices[root[-1]].append(block)

    assert len(data) == 521 and len(indices) == 4
    assert len(indices[double]) == 2
    assert [len(indices[child]) for child in indices[double]] == [256, 5]
    print("结点所在块、块内偏移、数据块数、索引块数", inode_block, offset, len(data), len(indices))

    # 根目录及两目录的结点已驻留，只有目录数据块 a 初始已缓存。
    dir_blocks = {"a": 90, "b": 91}
    cache = {dir_blocks["a"]}
    names.update({90: "目录a", 91: "目录b", inode_block: "F的索引结点所在块"})
    directories = {("a", "f"): inode_number, ("b", "g"): inode_number}
    open_files = {}

    def touch(block, trace):
        if block not in cache:
            trace.append(names[block])
            cache.add(block)

    def data_address(logical, trace):
        if logical < len(direct):
            return direct[logical]
        logical -= len(direct)
        if logical < fanout:
            touch(single, trace)
            return indices[single][logical]
        index1, index2 = divmod(logical - fanout, fanout)
        touch(double, trace)
        child = indices[double][index1]
        touch(child, trace)
        return indices[child][index2]

    def open_read(fd, parent, filename, pos=528372, size=24):
        assert 0 <= pos < pos + size <= length
        trace = []
        touch(dir_blocks[parent], trace)
        number = directories[parent, filename]
        open_files[fd] = number
        touch(table_start + number * inode_bytes // block_size, trace)
        logic = []
        for address in range(pos, pos + size):
            logical = address // block_size
            actual_block = data_address(logical, trace)
            assert actual_block == data[logical]
            touch(actual_block, trace)
            logic.append(logical)
        assert logic == [515] * 12 + [516] * 12
        return trace

    first = open_read(1, "a", "f")
    second = open_read(2, "b", "g")
    assert first == ["F的索引结点所在块", "二级根", "二级下层0", "数据515", "二级下层1", "数据516"]
    assert second == ["目录b"]
    print("首次读盘", first, "再次读盘", second)

    def walk(block):
        yield block
        for child in indices.get(block, ()):
            yield from walk(child)

    references = []
    freed = set()
    for mapping, key in [
        (directories, ("a", "f")),
        (directories, ("b", "g")),
        (open_files, 1),
        (open_files, 2),
    ]:
        removed = mapping.pop(key)
        assert removed == inode_number
        refs = (len(directories), len(open_files))
        references.append(refs)
        if refs == (0, 0):
            for block in direct + [single, double]:
                freed.update(walk(block))
        else:
            assert not freed
    assert references == [(1, 2), (0, 2), (0, 1), (0, 0)]
    assert freed == set(data) | set(indices)
    assert len(freed) == 525 and inode_block not in freed
    print(
        "链接与打开引用", references, "最终回收盘块", len(freed), "另释放索引结点槽位", inode_number
    )


if __name__ == "__main__":
    check_banker()
    check_file()
