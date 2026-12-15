/*
 * 数据结构专项训练（不计入预测）—— 告警日志前移
 * 编译并运行测试
 *   cc -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror extD.c -o testD
 *   ./testD
 * 只需题解时，编译选项加 -DPROMOTE_ONLY 并配合 -c 使用。
 */
#include <limits.h>
#include <stddef.h>

typedef struct LNode {
    int id;                 /* 记录标识，允许重复 */
    int alarm;              /* 数据结点取 0 或 1 */
    struct LNode *next;
} LNode, *LinkList;

/* 只读原有数据域，不新建、释放或复制结点。 */
int promote(LinkList L, int k)
{
    LNode *p = L->next, *q = p;
    LNode *tail = L, *first = NULL, *last = NULL;
    int count = 0, total = 0;
    L->next = NULL;

    /* 预读至多 k 条，不计算可能溢出的 k + 1。 */
    for (int i = 0; i < k && q != NULL; ++i) {
        count += q->alarm;
        q = q->next;
    }

    while (p != NULL) {
        /* 补足右端。count 覆盖 p 和原链中紧随其后的至多 k 条。 */
        if (q != NULL) {
            count += q->alarm;
            q = q->next;
        }
        LNode *next = p->next;
        p->next = NULL;
        if (count > 0) {
            tail->next = p;
            tail = p;
            ++total;
        } else {
            if (last == NULL) first = p;
            else last->next = p;
            last = p;
        }
        count -= p->alarm;  /* 左端离开，仍保留其余告警 */
        p = next;
    }

    tail->next = first;
    return total;
}

#ifndef PROMOTE_ONLY
/* 下列数组仅在测试端使用。测试按每次告警向前标记，独立于题解的前瞻计数。 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { LIMIT = 100003 };
static LNode pool[LIMIT], *original[LIMIT];
static int ids[LIMIT], flags[LIMIT];
static unsigned char priority[LIMIT];
static unsigned long cases, small_cases;
static uint32_t seed = UINT32_C(0x0468ade3);

static uint32_t draw(void)
{
    seed ^= seed << 13;
    seed ^= seed >> 17;
    seed ^= seed << 5;
    return seed;
}

static void fail(const char *why, int n, int k, int pos)
{
    fprintf(stderr, "FAIL test=%lu n=%d k=%d output_index=%d %s\n",
            cases + 1, n, k, pos, why);
    if (n <= 80) {
        for (int i = 0; i < n; ++i) fprintf(stderr, "%d", flags[i]);
        fputc('\n', stderr);
    }
    exit(EXIT_FAILURE);
}

/* expected_order 非空时，提供手算的 1 起始原位置序列，额外核验样例。 */
static void check(int n, int k, const int *expected_order, int expected_total)
{
    if (n < 0 || n > LIMIT || k < 0) fail("invalid test input", n, k, -1);
    LNode head = { INT_MIN, INT_MAX, NULL };
    for (int i = 0; i < n; ++i) original[i] = &pool[i];

    /* 原链次序与物理地址无关。 */
    for (int i = n - 1; i > 0; --i) {
        int j = (int)(draw() % (uint32_t)(i + 1));
        LNode *tmp = original[j];
        original[j] = original[i];
        original[i] = tmp;
    }
    if (n > 0) head.next = original[0];
    for (int i = 0; i < n; ++i) {
        /* 除样例外使用重复编号和 int 边界值，防止按数据而非指针比对。 */
        ids[i] = expected_order ? i + 1 :
                 i % 5 == 0 ? INT_MIN : i % 5 == 1 ? INT_MAX : i % 3;
        original[i]->id = ids[i];
        original[i]->alarm = flags[i];
        original[i]->next = (i + 1 == n) ? NULL : original[i + 1];
        priority[i] = 0;
    }

    /* 直接按原题定义将闭区间 [max(0,j-k),j] 做并集。 */
    for (int j = 0; j < n; ++j)
        if (flags[j] == 1)
            for (int i = j > k ? j - k : 0; i <= j; ++i)
                priority[i] = 1;
    int want = 0;
    for (int i = 0; i < n; ++i) want += priority[i];
    if (expected_total >= 0 && want != expected_total)
        fail("manual priority count mismatch", n, k, -1);

    int got = promote(&head, k);
    if (head.id != INT_MIN || head.alarm != INT_MAX)
        fail("head fields changed", n, k, -1);
    if (got != want) fail("incorrect priority count", n, k, -1);

    /*
     * 两轮按原下标递增枚举所有优先、普通结点，生成恰含 n 个原地址的排列。
     * 每一步先校验地址，再解引用。逐地址相等且末尾为 NULL 同时保证
     * 没有增删、重复、丢失或环，且两组内部相对次序不变。
     */
    LNode *p = head.next;
    int pos = 0;
    for (int group = 1; group >= 0; --group)
        for (int i = 0; i < n; ++i) {
            if (priority[i] != group) continue;
            if (expected_order != NULL && expected_order[pos] != i + 1)
                fail("manual order disagrees with reference", n, k, pos);
            if (p == NULL) fail("missing node", n, k, pos);
            if (p != original[i])
                fail("wrong address, stability or membership", n, k, pos);
            if (p->id != ids[i] || p->alarm != flags[i])
                fail("data modified", n, k, pos);
            p = p->next;
            ++pos;
        }
    if (pos != n || p != NULL) fail("extra nodes or cycle", n, k, pos);
    ++cases;
}

static void named(const char *bits, int k, int want)
{
    int n = (int)strlen(bits);
    for (int i = 0; i < n; ++i) flags[i] = bits[i] - '0';
    check(n, k, NULL, want);
}

int main(void)
{
    static const int sample[] = {2, 3, 4, 5, 6, 9, 10, 11, 1, 7, 8, 12};
    const char *bits = "000101000010";
    for (int i = 0; i < 12; ++i) flags[i] = bits[i] - '0';
    check(12, 2, sample, 8);
    named("", 0, 0);
    named("", INT_MAX, 0);
    named("0", INT_MAX, 0);
    named("1", 0, 1);
    named("111111", 3, 6);
    named("000000", 3, 0);
    named("010101", 0, 3);
    named("00111001", 2, 8);
    named("0001000", INT_MAX, 4);
    named("1000000", 5, 1);
    named("0000001", 2, 3);
    unsigned long named_cases = cases;

    /* 穷举长度不超过 12 的告警标志串，含两个超出长度的窗口测试。 */
    for (int n = 0; n <= 12; ++n) {
        for (unsigned mask = 0; mask < (1u << n); ++mask) {
            for (int i = 0; i < n; ++i) flags[i] = (int)((mask >> i) & 1u);
            for (int k = 0; k <= n + 1; ++k) check(n, k, NULL, -1);
            check(n, INT_MAX, NULL, -1);
        }
    }
    small_cases = cases - named_cases;

    for (int test = 0; test < 5000; ++test) {
        int n = 13 + (int)(draw() % 244u);
        int interval = test % 3 == 0 ? 2 : test % 3 == 1 ? 11 : 71;
        for (int i = 0; i < n; ++i) flags[i] = draw() % (unsigned)interval == 0;
        int k = test % 10 == 0 ? INT_MAX : (int)(draw() % (unsigned)(n + 3));
        check(n, k, NULL, -1);
    }

    /* 大样本仅放少量告警，按定义进行的独立核验也能快速完成。 */
    memset(flags, 0, sizeof flags);
    check(LIMIT, INT_MAX, NULL, 0);
    flags[LIMIT / 2] = flags[LIMIT - 3] = 1;
    check(LIMIT, INT_MAX, NULL, LIMIT - 2);
    check(LIMIT, 1, NULL, 4);
    check(LIMIT, 40000, NULL, 80002);
    printf("PASS %lu cases (named=%lu, exhaustive=%lu, random=5000, long=4)\n",
           cases, named_cases, small_cases);
    return EXIT_SUCCESS;
}
#endif
