# 6-1 内存函数题

| 分值   | 单位   | 代码长度限制 | 时间限制   |
| ---- | ---- | ------ | ------ |
| 50 分 | 浙江大学 | 16 KB  | 400 ms |

## 题目背景

某操作系统采用 RISC-V Sv32 二级分页机制。虚拟地址为 32 位，物理地址最多为 34 位。每张页表包含 1024 个 4 字节页表项，占 4 KB。

请补全 `starter.c` 中的 `translate()` 函数，将 32 位虚拟地址 `va` 转换为物理地址。主函数已处理输入输出。

## 虚拟地址格式

| 第 31～22 位 | 第 21～12 位 | 第 11～0 位 |
| --- | --- | --- |
| 一级索引 `VPN[1]`（10 位） | 二级索引 `VPN[0]`（10 位） | 页内偏移（12 位） |

## 页表项（PTE）格式

每张页表有 1024 个 32 位页表项（PTE）。物理页号 PPN 共 22 位，标志位共 10 位。第 9～4 位不参与本题的判定。

| 第 31～10 位 | 第 9～4 位 | 第 3 位 | 第 2 位 | 第 1 位 | 第 0 位 |
| --- | --- | --- | --- | --- | --- |
| 物理页号 PPN（22 位） | 本题忽略 | 执行 X | 写 W | 读 R | 有效 V |

V 表示有效位，R、W、X 分别表示读、写、执行权限。

## 查表步骤

`mem[4][1024]` 仅存页表。第 `p` 行即 `mem[p]` 对应物理页 `p`。根页表物理地址 `root` 按 4096 字节对齐。

| 步骤 | 查表方法 | 通过条件及处理方法 |
| --- | --- | --- |
| 一级查表 | 用 `root ÷ 4096` 定位根页表，按 `VPN[1]` 查表。 | 要求 `V = 1` 且 `R = W = X = 0`。该项的 PPN 是二级页表所在的物理页号，保证在 0～3 内。 |
| 二级查表 | 按 `VPN[0]` 查二级页表。 | 要求 `V = 1`，且 R 或 X 至少一位为 1。若 `R = 0` 且 `W = 1`，无论 X 为何值都失败。最终 PPN 可为 0，也可大于 3。 |

- **失败时**，任一步查表失败，`translate()` 均返回 `UINT64_MAX`。
- **成功时**，返回 `PPN × 4096 + 页内偏移`。结果最多占 34 位，请用 `uint64_t` 计算。

无需检查实际访问权限或更新页表项里的 A、D 位。

## 标准输入

1. 首行输入根页表物理地址 `root` 和非零页表项数 `n`（0～4096）。
2. 随后 `n` 行各输入 `p idx pte`，表示 `mem[p][idx] = pte`。`p` 取 0～3，`idx` 取 0～1023。各项位置不重复，未给出的项为 0。到此页表设置完毕。
3. 再输入查询个数 `q`（1～16）。
4. 随后 `q` 行各输入一个虚拟地址。

`root`、`pte` 和虚拟地址用十六进制，其余数用十进制。**输入虚拟地址时需要包含 `0x`。**

## 标准输出

每次查询输出一行。

- 成功时输出小写十六进制物理地址，省略 `0x` 和多余的前导零。
- 失败时输出 `FAULT`。

## 学生代码框架（starter.c）

只需实现 `translate()` 函数。主函数从标准输入读取页表和查询，每次调用 `translate()` 处理一个虚拟地址。未补全时，程序会提示并退出。

```c
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <inttypes.h>

/* mem[p][i] 存放物理页 p 中下标为 i 的页表项。 */
uint32_t mem[4][1024];

uint64_t translate(uint64_t root, uint32_t va) {
    /* TODO  请替换函数体内的全部占位代码。
       提取两级索引和页内偏移，依次查表。失败时返回 UINT64_MAX。 */
    (void)root;
    (void)va;
    fputs("请先补全 translate()。\n", stderr);
    exit(EXIT_FAILURE);
}

int main(void) {
    uint64_t root;
    int n;
    if (scanf("%" SCNx64 "%d", &root, &n) != 2) return 1;
    if ((root & 0xfffULL) != 0 || (root >> 12) >= 4 || n < 0 || n > 4096) return 1;

    for (int k = 0; k < n; ++k) {
        int p, idx;
        uint32_t pte;
        if (scanf("%d%d%" SCNx32, &p, &idx, &pte) != 3) return 1;
        if (p < 0 || p >= 4 || idx < 0 || idx >= 1024) return 1;
        mem[p][idx] = pte;
    }

    int q;
    if (scanf("%d", &q) != 1 || q < 1 || q > 16) return 1;
    for (int k = 0; k < q; ++k) {
        uint32_t va;
        if (scanf("%" SCNx32, &va) != 1) return 1;
        uint64_t pa = translate(root, va);
        if (pa == UINT64_MAX)
            puts("FAULT");
        else
            printf("%" PRIx64 "\n", pa);
    }
    return 0;
}
```

## 样例 1　有效映射与无效页表项

### 输入

```text
0x1000 2
1 1 0x00000801
2 3 0x00002443
2
0x00403123
0x00404123
```

### 输出

```text
9123
FAULT
```

### 说明

前 3 行设定页表，后 3 行输入 2 个查询请求。两次查询的一级索引均为 1，指向表 2。

- 第一次查询的二级索引为 3，物理页号为 9，保留偏移 `0x123`。
- 第二次查询的二级索引为 4，该下标处的页表项无效。

## 样例 2　仅可执行页与非法页表项

### 输入

```text
0x2000 3
2 5 0x00000c01
3 10 0x0000a8d9
3 11 0x0000100d
2
0x0140a456
0x0140b789
```

### 输出

```text
2a456
FAULT
```

### 说明

前 4 行设定页表，后 3 行输入 2 个查询请求。

- 第一次查询命中仅可执行页，翻译成功。
- 第二次查询命中 `R = 0`、`W = 1`、`X = 1` 的非法项。

---

# 6-2 线程调度函数题

| 分值 | 单位 | 代码长度限制 | 时间限制 | 内存限制 |
| --- | --- | --- | --- | --- |
| 100 分 | 浙江大学 | 16 KB | 400 ms | 64 MB |

## 任务

根据题目提供的 `proc.c` 代码框架，在答案中填写以下两个函数的实现。

- `void round_robin(void)` 实现固定时间片轮转调度（RR）。
- `void priority(void)` 实现优先级调度（Priority）。

程序直接在 Linux 上用 GCC 编译，无需 RISC-V 工具链、汇编或 QEMU。

## 标准输入

第一行输入 `policy n quantum`。策略名必须放在这一行最开头，必须显式输入，不设默认策略。

接下来输入 `n` 行，每行两个整数 `priority state`，依次对应 P1 至 Pn。

| 参数 | 取值及含义 |
| --- | --- |
| `policy` | `rr` 表示第一问的轮转调度，`priority` 表示第二问的优先级调度。 |
| `n` | 普通线程总数，范围为 1 至 100。包括睡眠线程，不含 `idle`。 |
| `quantum` | RR 每个时间片的 tick 数，范围为 1 至 10000。优先级调度读取但不使用它。 |
| `priority` | 优先级，范围为 1 至 10。数值越大，优先级越高，10 最高，1 最低。 |
| `state` | 0 表示就绪（`TASK_RUNNING`），1 表示睡眠（`TASK_SLEEPING`）。模拟期间状态不变。 |

本题中，`TASK_RUNNING` 表示就绪（Ready），即线程可以被调度。多个普通线程可以同时处于就绪状态。当前正在 CPU 上运行的线程由 `current` 指向，运行期间它的状态仍为 `TASK_RUNNING`。

## 模拟规则

### 线程的时间片长度

框架自动运行**两轮**，无需输入模拟总时长。每轮中，每个可运行的普通线程用完一个完整时间片。

| 调度算法 | 每个线程的时间片长度 |
| --- | --- |
| RR | 统一为 `quantum` 个 tick |
| 优先级调度 | 等于该线程的 `priority` 值，单位为 tick |

若所有普通线程都在睡眠，框架只调度一次。

### 实验接口

| 实验接口 | 机试中的作用 |
| --- | --- |
| `task_init()` | 初始化线程表。优先级从输入读取，所有线程的 `counter` 初始为 0。 |
| `task[0]`、`idle` | 指向同一个空闲线程。它的优先级和时间片始终为 0。 |
| `task[1]` 至 `task[n]` | 普通线程，PID 等于数组下标，所有指针均已初始化。 |
| `current` | 当前线程指针，初始指向 `idle`。 |
| `do_timer()` | 模拟实验中时钟中断后的时间片处理，时间片用完才调用所选的调度函数。 |
| `switch_to(next)` | 接收 `struct task_struct *`，模拟切换到该线程。即使选中原线程也可以调用。 |

### tick 与时间片

一个 tick 是模拟时钟的基本时间单位。每个 tick 调用一次 `do_timer()`，输出一次运行结果。

`counter` 表示当前时间片还剩多少个 tick。例如，第二问重新分配时间片时，`priority` 为 8 的线程将获得 8 个 tick。第一问若 `quantum = 2`，同一线程每次只获得 2 个 tick。

第一个 tick 从 `idle` 开始调度。每个 tick 开始时，`do_timer()` 按以下规则处理。

- 若当前线程的 `counter` 已为 0，直接触发调度。
- 否则，先扣除上一个 tick 用掉的时间，减到 0 时才触发调度。

新分配的时间片从下一个 tick 开始扣减。

### 编程要求

**两问都只需选出 `next`。** 框架负责分配时间片和调用 `switch_to(next)`。

- 不要直接给 `current` 赋值。
- 不要在调度函数中扣减时间片、修改优先级或状态、读写输入输出。
- 遍历普通线程时使用下标 1 至 `n`。`NR_TASKS` 仅表示数组容量。

## 第一问　补全固定时间片轮转

在 `round_robin()` 的循环中补全两处 TODO。从当前 PID 的下一个开始，按 PID 递增顺序循环查找，选中第一个状态为 `TASK_RUNNING` 的普通线程就停止。查到 Pn 后回绕到 P1。

```c
void round_robin(void) {
  struct task_struct *next = idle;
  int i = current->pid;

  for (int checked = 0; checked < n; checked++) {
    i++;
    // TODO 1: 处理 PID 回绕。
    // TODO 2: 找到第一个状态为 TASK_RUNNING 的线程，更新 next 并结束循环。
  }

  if (next != idle)
    next->counter = quantum;
  switch_to(next);
}
```

### 提示 1　从哪里开始找？

`current->pid` 就是当前线程的下标，无需再遍历数组查找它。框架已经执行了 `i++`。如果 `i` 超过 `n`，先回到 1，再访问 `task[i]`。从 `idle` 开始时，第一次检查 P1。

### 提示 2　何时停止？

只要线程状态为 `TASK_RUNNING` 就可以选中它，即使它的 `counter` 为 0。选中后让 `next` 指向该线程，用 `break` 退出循环。不要用 `return`，否则会跳过循环后的时间片分配和线程切换。

### 提示 3　为什么要检查一整圈？

假设 `n = 4`，当前是 P3，检查顺序为 P4 → P1 → P2 → P3。

- 如果 P4 睡眠、P1 就绪，查到 P1 就停止，不再检查 P2 和 P3。
- 若只有 P3 就绪，最后仍会选中它并获得完整时间片。
- 若全部睡眠，`next` 保持为 `idle`。

### 运行示例

输入第一行为 `rr 4 2`，4 个普通线程中只有 P2 和 P4 可运行。每个时间片长 2 个 tick，每轮有 2 个时间片，两轮共 8 个 tick。

| tick 编号 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 运行线程 | P2 | P2 | P4 | P4 | P2 | P2 | P4 | P4 |
| 开始运行时的 `counter` | 2 | 1 | 2 | 1 | 2 | 1 | 2 | 1 |

## 第二问　为优先级调度算法选择下一个线程

每轮开始时，框架将各就绪线程的时间片长度设为该线程的 `priority` 值。每次调度时，选择剩余时间片（`counter`）最大的就绪线程。

**只需在 TODO 处补充不超过 10 行 C 代码。保留框架已有的三条语句。**

```c
void priority(void) {
  struct task_struct *next = idle;
  refill_counters_if_needed();
  // TODO: 在这里选择下一个线程，更新 next。
  switch_to(next);
}
```

框架已经处理时间片分配。若所有可运行普通线程的 `counter` 均为 0，`refill_counters_if_needed()` 会将它们的 `counter` 分别设为各自的 `priority`。若仍有可用时间片，则保留原计数。

### 选择规则

1. 从 `task[1]` 至 `task[n]` 中选出状态为 `TASK_RUNNING` 且 `counter` 最大的线程，让 `next` 指向它。
2. 若最大值并列，选 PID 较小的线程。
3. 若没有可运行的普通线程，保留 `idle`。

### 提示

可以把这道题当作一次查找最大值的练习。`idle->counter` 始终为 0。按 PID 从小到大遍历时，遇到相同的 `counter`，保留先前选中的线程即可。

例如，P1 和 P2 的优先级分别为 2 和 8，剩余时间片分别为 2 和 1，其余线程均睡眠。此时应选 P1，因为选择时比较的是剩余时间片。

## 题目代码框架（proc.c）

```c
// header definitions start here
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define TASK_RUNNING 0 // 就绪（Ready），可被调度。当前运行的普通线程也保持此状态。
#define TASK_SLEEPING 1 // 机试扩展，模拟期间不参与调度

#define NR_TASKS (1 + 100) // 线程表容量：idle + 最多 100 个普通线程
#define PRIORITY_MIN 1
#define PRIORITY_MAX 10

// 保留 Lab 的寄存器布局，机试中无需操作这些字段
struct thread_struct {
  uint64_t ra;
  uint64_t sp;
  uint64_t s[12];
};

// 进程数据结构
struct task_struct {
  int pid;      // 进程 ID
  int state;    // 状态
  int priority; // 优先级，10 最高，1 最低
  int counter;  // 剩余时间

  struct thread_struct thread; // 线程结构
};

void task_init(void);
void do_timer(void);
void round_robin(void);
void priority(void);
void switch_to(struct task_struct *next);

// header definitions end here


static struct task_struct *task[NR_TASKS];
static struct task_struct *idle;
struct task_struct *current;

static int n; // 普通线程数，PID 为 1 至 n，不含 idle
static int quantum; // RR 每个时间片包含的 tick 数
static int use_rr = 0; // 0 使用优先级调度，1 使用 Round Robin

// 已提供：只有所有可运行线程都用完时间片时，才开始新一轮。
static void refill_counters_if_needed(void) {
  for (int i = 1; i <= n; i++) {
    if (task[i]->state == TASK_RUNNING && task[i]->counter > 0)
      return;
  }

  for (int i = 1; i <= n; i++) {
    if (task[i]->state == TASK_RUNNING)
      task[i]->counter = task[i]->priority;
  }
}

// 第一问：固定时间片轮转
void round_robin(void) {
  struct task_struct *next = idle;
  int i = current->pid;

  for (int checked = 0; checked < n; checked++) {
    i++;
    // TODO 1: 若 i 超过 n，将它改为 1，再访问 task[i]。
    // TODO 2: 从当前 PID 的下一个开始，按 PID 递增顺序循环查找。
    // 找到第一个状态为 TASK_RUNNING（就绪）的线程，更新 next 并用 break 退出。
    // 只检查 state，不要求 counter > 0。
  }

  // 已提供：给选中的普通线程一个完整时间片，再切换。
  if (next != idle)
    next->counter = quantum;
  switch_to(next);
}

// 第二问：补全优先级调度中选择下一个线程的部分
void priority(void) {
  struct task_struct *next = idle;
  refill_counters_if_needed();
  // TODO: 按 PID 从小到大遍历 task[1] 至 task[n]，更新 next。
  // 只考虑可运行线程。counter 相同时保留先选中的线程。
  switch_to(next);
}

// 以下为已提供的模拟框架。
void task_init(void) {
  static struct task_struct tasks[NR_TASKS];

  idle = &tasks[0];
  task[0] = idle;
  current = idle;
  for (int i = 1; i <= n; i++) {
    struct task_struct *p = &tasks[i];
    task[i] = p;
    p->pid = i;
    p->counter = 0;
    if (scanf("%d %d", &p->priority, &p->state) != 2 ||
        p->priority < PRIORITY_MIN || p->priority > PRIORITY_MAX ||
        (p->state != TASK_RUNNING && p->state != TASK_SLEEPING)) {
      fprintf(stderr, "Invalid input for PID %d\n", i);
      exit(1);
    }
  }
}

void switch_to(struct task_struct *next) {
  if (next == NULL || next->state != TASK_RUNNING) {
    fprintf(stderr, "Invalid next task\n");
    exit(1);
  }
  if (next != idle && next->counter <= 0) {
    fprintf(stderr, "Invalid time slice\n");
    exit(1);
  }
  if (current != next)
    current = next;
}

void do_timer(void) {
  if (current->counter > 0)
    current->counter--;

  if (current->counter > 0)
    return;

  if (use_rr)
    round_robin();
  else
    priority();
}

// 每个可运行线程每轮用完一个时间片。观察两轮，全睡眠时只观察一次 idle。
static int simulation_ticks(void) {
  int round_ticks = 0;

  for (int i = 1; i <= n; i++) {
    if (task[i]->state != TASK_RUNNING)
      continue;
    if (use_rr)
      round_ticks += quantum;
    else
      round_ticks += task[i]->priority;
  }
  if (round_ticks == 0)
    return 1;
  return 2 * round_ticks;
}

int main(void) {
  char policy[9]; // 最长策略名 priority 为 8 个字符
  if (scanf("%8s %d %d", policy, &n, &quantum) != 3 ||
      (strcmp(policy, "priority") != 0 && strcmp(policy, "rr") != 0)) {
    fprintf(stderr, "Expected: priority|rr n quantum\n");
    return 1;
  }
  use_rr = strcmp(policy, "rr") == 0;

  if (n < 1 || n >= NR_TASKS || quantum < 1 || quantum > 10000) {
    fprintf(stderr, "Invalid n or quantum\n");
    return 1;
  }

  task_init();
  int duration = simulation_ticks();
  printf("Sequence:");
  for (int t = 0; t < duration; t++) {
    do_timer();
    if (current == idle)
      printf(" IDLE");
    else
      printf(" P%d", current->pid);
  }
  printf("\n");
  return 0;
}
```

## 标准输出

框架输出一行 `Sequence:`，随后每个 tick 输出一个 PID。两轮的总 tick 数由框架自动计算。若所有普通线程都在睡眠，仅输出以下内容。

```text
Sequence: IDLE
```

## 样例 1　固定时间片轮转

### 输入

```text
rr 3 1
1 0
2 0
2 0
```

### 输出

```text
Sequence: P1 P2 P3 P1 P2 P3
```

### 说明

`quantum` 为 1 个 tick，P1 至 P3 的 `priority` 不起作用。每轮按 P1、P2、P3 的顺序各运行 1 个 tick。两轮共 6 个 tick。

## 样例 2　优先级调度

### 输入

```text
priority 3 1
1 0
2 0
2 0
```

### 输出

```text
Sequence: P2 P2 P3 P3 P1 P2 P2 P3 P3 P1
```

### 说明

输入包含 3 个普通线程，`quantum` 为 1 个 tick，在优先级调度中不起作用。P2 和 P3 的优先级同为 2，P2 的 PID 较小，先运行。每轮依次运行 P2、P3、P1，分别占 2、2、1 个 tick。两轮共 10 个 tick。