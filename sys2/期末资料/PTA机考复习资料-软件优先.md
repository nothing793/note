# 计算机系统Ⅱ PTA 机考复习资料（软件部分·C 语言）

> 适用：2026 PTA 机考；**只涉及软件部分，使用 C 语言**。
> **2026-12-25 课堂最终口径**：机试时间 **12-27（周日）上午 10:00–12:00**（提前 20 分钟到紫金港计算中心指定大门口排队），地点写“紫金港机房 / 计算中心”（12-22 口述为海洋学院机房，座位表为准）。最终为 **3 题**，每题 100 分、5 个测试用例（每个 20 分），共 120 分钟：
> 1. **syscall**（`sys_call_table` 相关：会填表、系统调用要有返回值）；
> 2. **schedule（round robin）**；
> 3. **schedule（lab6 逻辑 / Linux 0.11 调度）**。
> 题面是 Markdown，给 100–150 行左右的 C 代码挖空（有一题不超过 100 行），注释详细；`main` 已处理输入输出，只需补核心几行；有 sample input/output；现场可编译运行；允许复制题干代码（老师关闭了“禁止复制代码”选项，现场再确认）；不能用大模型；纯 C，不支持 C++。
> 复习顺序：先看 §1.1（syscall）、§1.2（schedule RR）、§1.3（schedule lab6）；§1.4–§1.7 的页分配、译码、trap、printk 保留作备选；软件概念填空见第二节。
> PTA 不提供本地仓库、Docker、QEMU、GDB。下面代码按“题面给接口，自己补实现”写，不依赖课程头文件；如果题面给了结构体、宏或函数签名，以题面为准。
> 更新日期：2026-12-25

## 0. 先判断题目类型

| 题型 | 特征 | 对策 |
| --- | --- | --- |
| 函数题 | 题面给函数签名和全局变量，要求补函数 | 不要带 `main`，不要多打印，按签名返回 |
| 完整程序题 | 要求读输入、写输出 | 严格按输入输出格式，先对样例 |
| 程序填空 | 给代码挖空（本次机考说的就是这种） | 看上下文变量名、类型、缩进，填最小改动；把题干代码完整拷进答题框再补 |
| 简答/概念 | 问 CSR、trap、调度、页分配 | 先写结论，再写一两句原因 |

时间建议（按 3 题、120 分钟，以考试通知为准）：读题 10–15 分钟，写代码 70–80 分钟，编译/对样例 20 分钟，调试 10–15 分钟，检查 5–10 分钟。
三题都做完前不要死磕一题：每题都有 sample，先把三题的 sample 各跑过一遍（每题 100 分，5 个 test case 每个 20 分，跑过 sample 至少 20 分）。

---

# 一、软件题模板（2026 最终三题，全部 C 语言）

## 1.1 必考 1：syscall（系统调用表 + 返回值）

> 2026-12-25 课堂口径：三题之一是系统调用，和 `sys_call_table` 相关。老师的要求：
> - “`syscall table` 你得会设置；我们明确告诉你哪个系统调用是哪个号，你得会设置它”；
> - “系统调用需要有返回值，返回值写到哪个里面”；
> - 12-18 课堂补充：当时口径是 `clone` 系统调用，会用到 `sys_call_table`、`pt_regs` 等上课内容，“返回值放在 `pt_regs` 里”。
> 题面形式：100–150 行 C 代码挖空、注释详细；`main` 处理 I/O。**`pt_regs` 字段名、系统调用号、handler 签名一律以题面为准**（12-25 字幕把返回寄存器那一处识别得不清；课程 lab 是 RISC-V，按 `a0` 记，ARM64 为 `x0`，x86-64 为 `rax`）。

### 1.1.1 系统调用路径（背这一条）

用户态执行 `ecall`（RISC-V）/ `svc`（ARM64）/ `syscall`（x86-64）
→ trap 入口把用户寄存器保存到内核栈上的 `pt_regs`
→ 取系统调用号（RISC-V `a7` / ARM64 `x8` / x86-64 `rax`）
→ 查表 `sys_call_table[nr]`
→ 调用 handler
→ **返回值写回 `pt_regs` 的返回寄存器**（RISC-V `a0` / ARM64 `x0` / x86-64 `rax`）
→ 恢复现场，返回用户态。

要点：

- 系统调用表就是按调用号索引的函数指针数组：`sys_call_table[nr] = handler;`。
- 用户态只负责把调用号和参数放进约定寄存器；内核保存现场后查表调用。
- 返回值不是普通 C 函数的 `return` 就完了：**必须写回 `pt_regs`**，否则用户态读到的还是旧值。
- 系统调用号越界或表项为空时返回负数错误码（如 `-1` / `-ENOSYS`）。

| 架构 | 系统调用号寄存器 | 参数寄存器 | 返回值寄存器 | `pt_regs` 常见写法 |
|---|---|---|---|---|
| RISC-V（课程 lab） | `a7` | `a0`–`a5` | `a0` | `regs->a0` / `regs->regs[10]` |
| ARM64 | `x8` | `x0`–`x5` | `x0` | `regs->regs[0]` |
| x86_64 | `rax` | `rdi`、`rsi`、`rdx`、`r10`、`r8`、`r9` | `rax` | `regs->ax` |

### 1.1.2 挖空一般长什么样

```c
/* 空 1：初始化时填表，把 handler 注册到题面指定的调用号 */
sys_call_table[SYSCALL_NR] = sys_mycall;

/* 空 2：分派：取号、查表、调用 */
uint64_t nr = regs->a7;               /* RISC-V：a7 存系统调用号 */
if (nr >= NR_SYSCALLS || sys_call_table[nr] == NULL)
    return -1;
long ret = sys_call_table[nr](regs);  /* 调 handler */

/* 空 3：返回值写回 pt_regs */
regs->a0 = ret;                       /* RISC-V：a0 是返回值 */
```

### 1.1.3 完整模板（RISC-V 风格，按 `pt_regs` 传参）

```c
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define NR_SYSCALLS 16

/* 题面若给 pt_regs 就按题面写；这里用 RISC-V 风格 */
struct pt_regs {
    uint64_t a0, a1, a2, a3, a4, a5;
    uint64_t a6, a7;              /* a7 = 系统调用号 */
};

typedef long (*syscall_fn)(struct pt_regs *);

static syscall_fn sys_call_table[NR_SYSCALLS];

/* 示例 handler：a0 * 2 + a1 */
static long sys_double(struct pt_regs *regs) {
    return (long)(regs->a0 * 2 + regs->a1);
}

/* 分派入口 */
static long do_syscall(struct pt_regs *regs) {
    uint64_t nr = regs->a7;
    if (nr >= NR_SYSCALLS || sys_call_table[nr] == NULL)
        return -1;
    long ret = sys_call_table[nr](regs);
    regs->a0 = ret;               /* 返回值写回 pt_regs */
    return ret;
}

int main(void) {
    sys_call_table[3] = sys_double;   /* 题面说 3 号是 sys_double，就填这里 */

    struct pt_regs regs = {0};
    regs.a7 = 3;
    regs.a0 = 21;
    regs.a1 = 1;
    long ret = do_syscall(&regs);
    printf("ret=%ld, a0=%ld\n", ret, (long)regs.a0);  /* ret=43, a0=43 */
    return 0;
}
```

如果题面给的 handler 不是 `long (*)(struct pt_regs *)`，而是参数平铺的 C 函数，分派时把寄存器里的参数展开即可：

```c
/* 题面可能给：long sys_add(uint64_t a, uint64_t b); */
long ret = sys_call_table[nr](regs->a0, regs->a1, regs->a2,
                              regs->a3, regs->a4, regs->a5);
regs->a0 = ret;
```

### 1.1.4 若题目是 `clone`

`clone()` 既可以创建进程，也可以创建线程，区别就在 `flags`：

| flag | 共享 / 复制的内容 | 不设时的行为 |
|---|---|---|
| `CLONE_VM` | 地址空间（`mm_struct`） | 子进程有独立地址空间（写时复制） |
| `CLONE_FS` | 文件系统信息（root、cwd、umask） | 复制一份 `fs_struct` |
| `CLONE_FILES` | 打开文件描述符表（`files_struct`） | 复制一份文件描述符表 |
| `CLONE_SIGHAND` | 信号处理函数（`sighand_struct`） | 子进程有独立的信号处理 |
| `CLONE_THREAD` | 同一线程组（共享 `tgid`） | 新进程（新 `tgid`） |

课堂 `CLONE_VM` 演示：父进程 buffer 写 `hello from parent`，`clone` 执行的子函数把 buffer 改成 `hello from child`：

- 加 `CLONE_VM`：父子共享地址空间，父进程看到 `hello from child`；
- 不加 `CLONE_VM`：子进程改自己的地址空间，父进程仍看到 `hello from parent`。

返回值：

- 父进程通过系统调用返回路径把子 pid 写进自己的 `pt_regs`（RISC-V `a0` / ARM64 `x0`）；
- 子进程在 `copy_thread()` 里复制父进程的 `pt_regs`，再把返回值寄存器清零（ARM64 `childregs->regs[0] = 0`，RISC-V 对应 `a0 = 0`）；
- 所以父子回到用户态后，同一个 `clone()` 在父进程里得到子 pid，在子进程里得到 0；出错返回负数错误码。

简化模板（只演示 `CLONE_VM`；分派与填表同 §1.1.3）：

```c
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CLONE_VM       0x00000100UL
#define CLONE_FS       0x00000200UL
#define CLONE_FILES    0x00000400UL
#define CLONE_SIGHAND  0x00000800UL
#define CLONE_THREAD   0x00010000UL

#define NR_SYSCALLS 16
#define NR_TASKS    8

struct pt_regs {
    uint64_t a0, a1, a2, a3, a4, a5;
    uint64_t a6, a7;
};

struct mm_struct { char *buffer; };

struct task_struct {
    int pid;                  /* 内核视角的线程号（TID） */
    int tgid;                 /* 线程组号（进程号） */
    unsigned long flags;
    struct mm_struct *mm;
    struct pt_regs regs;
    int used;
};

static struct task_struct tasks[NR_TASKS];
static int next_pid = 1000;
static struct task_struct *current;

typedef long (*syscall_fn)(struct pt_regs *);
static syscall_fn sys_call_table[NR_SYSCALLS];

static char *dup_str(const char *s) {
    size_t n = strlen(s) + 1;
    char *p = malloc(n);
    if (p) memcpy(p, s, n);
    return p;
}

static struct task_struct *alloc_task(void) {
    for (int i = 0; i < NR_TASKS; i++) {
        if (!tasks[i].used) {
            tasks[i].used = 1;
            tasks[i].pid = next_pid++;
            return &tasks[i];
        }
    }
    return NULL;
}

static long sys_clone(struct pt_regs *regs) {
    unsigned long flags = regs->a0;   /* 参数位置以题面为准 */
    struct task_struct *child = alloc_task();
    if (!child) return -1;

    child->flags = flags;
    child->tgid = (flags & CLONE_THREAD) ? current->tgid : child->pid;

    if (flags & CLONE_VM) {
        child->mm = current->mm;      /* 共享地址空间 */
    } else {
        child->mm = malloc(sizeof(*child->mm));
        child->mm->buffer = dup_str(current->mm->buffer);
    }

    child->regs = *regs;              /* 复制父进程现场 */
    child->regs.a0 = 0;               /* 子进程返回 0 */

    regs->a0 = (unsigned long)child->pid;  /* 父进程返回子 pid */
    return (long)child->pid;
}

static long do_syscall(struct pt_regs *regs) {
    uint64_t nr = regs->a7;
    if (nr >= NR_SYSCALLS || sys_call_table[nr] == NULL)
        return -1;
    long ret = sys_call_table[nr](regs);
    regs->a0 = ret;
    return ret;
}

int main(void) {
    static struct task_struct init_task;
    init_task.pid = init_task.tgid = 1;
    init_task.used = 1;
    init_task.mm = malloc(sizeof(struct mm_struct));
    init_task.mm->buffer = dup_str("hello from parent");
    current = &init_task;

    sys_call_table[3] = sys_clone;    /* 编号只是示例，以题面为准 */

    struct pt_regs regs = {0};
    regs.a7 = 3;
    regs.a0 = CLONE_VM;               /* clone flags */

    long ret = do_syscall(&regs);
    struct task_struct *child = NULL;
    for (int i = 0; i < NR_TASKS; i++)
        if (tasks[i].used) child = &tasks[i];

    printf("parent sees: %ld, child sees: %llu, shared mm: %d\n",
           ret, (unsigned long long)child->regs.a0, child->mm == init_task.mm);

    strcpy(child->mm->buffer, "hello from child");
    printf("parent buffer: %s\n", init_task.mm->buffer);
    return 0;
}
```

### 1.1.5 易错点

- `flags` 是位掩码，判断要用 `flags & CLONE_VM`，不要写 `flags == CLONE_VM`。
- 父子返回值不同：父进程得到子进程 pid，子进程得到 0；不要两边都写成 pid。
- 返回值在 `pt_regs` 里，不是普通函数返回值；如果题面只给 `struct pt_regs *`，要写回对应的返回寄存器（RISC-V `a0` / ARM64 `x0` / x86_64 `ax`）。
- 系统调用表要按题面给的调用号填：`sys_call_table[nr] = handler;`，别填错下标。
- 分派前检查 `nr` 越界和表项为 `NULL`。
- `CLONE_THREAD` 时 `pid`（TID）不同，但 `tgid`（进程号）相同；不设 `CLONE_THREAD` 时 `tgid = 子 pid`。
- `copy_thread` 里子进程 `pt_regs` 是复制父进程的，别忘了把返回值寄存器清零。
- 如果题面考 Linux 0.11 的 `sys_fork` / `do_fork`，思路类似：复制 `task_struct`、分配 PID、把子进程的返回值置 0。

---

## 1.2 必考 2：schedule（round robin）

> 2026-12-25 课堂：原来的 scheduling 题里有两问（round robin 与 Linux lab6 逻辑），PTA 不支持同一题分两问、给不同输入，老师把两问拆成了两道独立题；这是其中第一道。
> 题面未公开；下面按“时间片轮转”的两种常见骨架准备，**字段名、函数签名、输出格式以题面为准**。

### 1.2.1 规则

- 所有就绪任务排成 FIFO 队列；每个任务每次获得一个时间片 `quantum`。
- 运行中的任务时间片用完（通常每次时钟中断 `counter--`，减到 0）就放回队尾，取队首的下一个任务。
- 任务在时间片内完成/阻塞，则直接从队列移除，不占后续时间片。
- 当前任务之后按 PID / 数组下标循环找下一个 `TASK_RUNNING` 任务；不要选 idle。
- 与 lab6 优先级调度的区别：RR 不比较 priority 大小，只看轮转顺序和时间片。

### 1.2.2 骨架 A：数组版（与 lab6 同构）

```c
#include <stdint.h>
#include <stdio.h>

#define NR_TASKS 5
#define TASK_RUNNING 0
#define TIME_QUANTUM 2

struct task_struct {
    uint64_t pid;
    uint64_t state;
    uint64_t counter;   /* 剩余时间片 */
};

static struct task_struct tasks[NR_TASKS];
static struct task_struct *task[NR_TASKS];
static struct task_struct *current;
static struct task_struct *idle;

static void switch_to(struct task_struct *next) {
    if (next == current)
        return;
    current = next;
    printf("switch to [PID = %llu, COUNTER = %llu]\n",
           (unsigned long long)next->pid,
           (unsigned long long)next->counter);
}

/* 从 current 的下一个 PID 开始，循环找第一个可运行任务 */
static struct task_struct *next_rr(void) {
    int start = (int)current->pid;
    for (int k = 1; k <= NR_TASKS; k++) {
        int i = (start + k) % NR_TASKS;
        if (i == 0)
            continue;                       /* 跳过 idle */
        if (task[i] && task[i]->state == TASK_RUNNING)
            return task[i];
    }
    return idle;
}

void schedule_rr(void) {
    switch_to(next_rr());
}

void do_timer_rr(void) {
    if (current == idle || current->state != TASK_RUNNING) {
        schedule_rr();
        return;
    }
    if (current->counter > 0)
        current->counter--;
    if (current->counter == 0) {
        current->counter = TIME_QUANTUM;    /* 时间片用尽，重新装满 */
        schedule_rr();
    }
}
```

注意：

- 取模写法 `(start + k) % NR_TASKS` 一定要先 `+1` 再模，保证至少从下一个开始并且不会再次选到 current；循环 `k=1..NR_TASKS` 正好走满一圈。
- 有 `idle`（pid 0）时必须跳过；否则 idle 会被当成就绪任务反复切换。
- 如果题面让每个任务的时间片等于 `priority`，就把 `TIME_QUANTUM` 换成 `task[i]->priority` 即可；RR 仍然不比较 priority 大小。
- 如果题面要求只在“时间片用完”时轮转，做任务完毕/阻塞时直接从队列删掉即可；如果题面是经典 RR（见下），按到达时间入队、队首出队。

### 1.2.3 骨架 B：经典 RR（到达时间 + 时间片，算完成/等待时间）

```c
#include <stdio.h>

#define MAXN 32

typedef struct {
    int pid;
    int arrive;
    int burst;
    int remain;
    int finish;
    int waiting;
    int turnaround;
} Proc;

static void sort_by_arrive(Proc *p, int n) {                                                  //按照p.arrive和p.pid升序排列的插入排序
    for (int i = 1; i < n; i++) {
        Proc key = p[i];
        int j = i - 1;
        while (j >= 0 && (p[j].arrive > key.arrive ||
                          (p[j].arrive == key.arrive && p[j].pid > key.pid))) {
            p[j + 1] = p[j];
            j--;
        }
        p[j + 1] = key;
    }
}

int main(void) {
    int n, q;
    if (scanf("%d %d", &n, &q) != 2) return 0;
    Proc p[MAXN];
    for (int i = 0; i < n; i++) {
        p[i].pid = i + 1;
        scanf("%d %d", &p[i].arrive, &p[i].burst);
        p[i].remain = p[i].burst;
        p[i].finish = p[i].waiting = p[i].turnaround = 0;
    }
    sort_by_arrive(p, n);

    int queue[MAXN * 64], head = 0, tail = 0;
    int added = 0, done = 0, t = 0;

    while (done < n) {
        while (added < n && p[added].arrive <= t)   /* 新到达进队尾 */
            queue[tail++] = added++;
        if (head == tail) {                         /* 队列空，时间跳到下一个到达 */
            t = p[added].arrive;
            continue;
        }
        int idx = queue[head++];
        int run = p[idx].remain < q ? p[idx].remain : q;
        printf("t=%d run P%d for %d\n", t, p[idx].pid, run);
        t += run;
        p[idx].remain -= run;

        while (added < n && p[added].arrive <= t)   /* 运行期间到达的也先排队 */
            queue[tail++] = added++;

        if (p[idx].remain == 0) {                   /* 完成 */
            p[idx].finish = t;
            p[idx].turnaround = p[idx].finish - p[idx].arrive;
            p[idx].waiting = p[idx].turnaround - p[idx].burst;
            done++;
        } else {                                    /* 没跑完，回队尾 */
            queue[tail++] = idx;
        }
    }

    double sum_w = 0, sum_t = 0;                                /*输出最终结果*/
    for (int i = 0; i < n; i++) {
        printf("P%d: finish=%d waiting=%d turnaround=%d\n",
               p[i].pid, p[i].finish, p[i].waiting, p[i].turnaround);
        sum_w += p[i].waiting;
        sum_t += p[i].turnaround;
    }
    printf("avg waiting=%.2f avg turnaround=%.2f\n", sum_w / n, sum_t / n);
    return 0;
}
```

### 1.2.4 易错点

- 新到达的任务要排在“刚被换下、放回队尾”的任务前面还是后面？经典 RR 约定：**先处理刚到达到达的任务入队，再把未完成的任务放回队尾**；题面若给顺序，按题面。
- `run = min(remain, quantum)`；不要一上来就跑满 quantum。
- 完成时间 `finish = 当前时刻 + run`；`turnaround = finish - arrive`，`waiting = turnaround - burst`。
- 用 `queue` 时注意“运行期间新到的任务”要入队，否则会漏掉。
- 如果题目是“找下一个任务”的填空而不是完整模拟，核心就是 `(current->pid + k) % NR_TASKS` 循环扫描 + 跳过非 running / idle。

---

## 1.3 必考 3：schedule（lab6 逻辑 / Linux 0.11）

> 2026-12-25 课堂：第三题是“lab6 逻辑”。老师现场放的是 Linux 0.11 的调度代码（课件 `03-1_scheduling` p.56），说“核心就这个框框里的这几行代码”“你得会遍历、会算”：
> - 红框（129–134 行）：`while (--i)` 循环选出 `counter` 最大的 running 任务；
> - 绿框（138 行）：`counter = ((*p)->counter >> 1) + (*p)->priority`；
> - 时间复杂度 O(n)；136–139 行重新赋值；priority 体现在 138 行的赋值；counter 大的进程优先级高。
> 12-18 课堂也说过：“实验里有 scheduling，几乎就是仿照实验去出的；再去看看 Linux 0.11 讲的那个东西”。

**两种口径别混**：

- **lab6 实验指导**：所有 counter 都为 0 时，`counter = priority`；
- **Linux 0.11 原版（今天课件 p.56）**：`counter = (counter >> 1) + priority`。

题面给哪行就填哪行；下面两种都列出。

### 1.3.1 lab6 口径（与实验指导、示例输出一致）

- `task_init()`：`srand(2026)`；idle 的 pid=0、priority=0、counter=0；`task[1..NR_TASKS-1]` 的 priority 在 `[PRIORITY_MIN, PRIORITY_MAX]` 内随机，counter 初值 0。
- `do_timer()`：时钟中断到来时，当前任务 counter 减 1；减到 0 就 `schedule()`。如果当前是 idle（counter 已经为 0），直接 `schedule()`。
- `schedule()`：
  1. 遍历所有 running 任务，选 counter 最大者；
  2. 若最大 counter == 0（所有人都用完时间片），把每个任务的 counter 重置为 `priority`，**再扫一遍**；
  3. `switch_to(next)`；`next == current` 时可以不切。

```c
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define NR_TASKS      5
#define PRIORITY_MIN  1
#define PRIORITY_MAX  10
#define TASK_RUNNING  0

struct task_struct {
    uint64_t pid;
    uint64_t state;
    uint64_t priority;
    uint64_t counter;
};

static struct task_struct tasks[NR_TASKS];
static struct task_struct *task[NR_TASKS];
static struct task_struct *idle;
static struct task_struct *current;

static uint64_t seed;
static void my_srand(unsigned s) { seed = s - 1; }
static int my_rand(void) {
    seed = 6364136223846793005ULL * seed + 1;
    return (int)(seed >> 33);
}

static void print_task(const char *tag, const struct task_struct *p) {
    printf("%s [PID = %llu, PRIORITY = %llu, COUNTER = %llu]\n",
           tag,
           (unsigned long long)p->pid,
           (unsigned long long)p->priority,
           (unsigned long long)p->counter);
}

void task_init(void) {
    my_srand(2026);

    idle = &tasks[0];
    memset(idle, 0, sizeof(*idle));
    idle->pid = 0;
    idle->state = TASK_RUNNING;
    idle->priority = 0;
    idle->counter = 0;
    task[0] = idle;
    current = idle;

    for (int i = 1; i < NR_TASKS; i++) {
        struct task_struct *p = &tasks[i];
        memset(p, 0, sizeof(*p));
        p->pid = (uint64_t)i;
        p->state = TASK_RUNNING;
        p->priority = (uint64_t)(my_rand() % (PRIORITY_MAX - PRIORITY_MIN + 1)
                                 + PRIORITY_MIN);
        p->counter = 0;
        task[i] = p;
    }
}

void switch_to(struct task_struct *next) {
    if (next == current)
        return;
    current = next;
    print_task("switch to", next);
}

void schedule(void) {
    struct task_struct *next = idle;
    uint64_t max_counter = 0;

    /* 第一遍：选 counter 最大的 running 任务 */
    for (int i = 1; i < NR_TASKS; i++) {
        if (task[i]->state == TASK_RUNNING && task[i]->counter > max_counter) {
            max_counter = task[i]->counter;
            next = task[i];
        }
    }

    /* 全为 0：按 priority 重新装满，再扫一遍 */
    if (max_counter == 0) {
        for (int i = 1; i < NR_TASKS; i++) {
            task[i]->counter = task[i]->priority;
            print_task("SET", task[i]);
        }
        for (int i = 1; i < NR_TASKS; i++) {
            if (task[i]->state == TASK_RUNNING && task[i]->counter > max_counter) {
                max_counter = task[i]->counter;
                next = task[i];
            }
        }
    }

    switch_to(next);
}

void do_timer(void) {
    if (current->counter > 0)
        current->counter--;
    if (current->counter == 0)
        schedule();
}

int main(void) {
    task_init();
    for (int i = 0; i < 40; i++)
        do_timer();
    return 0;
}
```

用 `srand(2026)` 跑 lab6 的 4 个用户任务，`SET` 的优先级是 `2、8、3、8`，第一次切换顺序 `2 → 4 → 3 → 1`，与实验指导的示例输出一致。

### 1.3.2 Linux 0.11 原版（课件 p.56）

```c
/* linux-0.11/kernel/sched.c: schedule() */
while (1) {
    c = -1;
    next = 0;
    i = NR_TASKS;
    p = &task[NR_TASKS];
    while (--i) {
        if (!*--p)
            continue;
        if ((*p)->state == TASK_RUNNING && (*p)->counter > c)
            c = (*p)->counter, next = i;
    }
    if (c) break;
    for (p = &LAST_TASK; p > &FIRST_TASK; --p)
        if (*p)
            (*p)->counter = ((*p)->counter >> 1) + (*p)->priority;
}
switch_to(next);
```

逐行要点：

- `c = -1`：保证即使所有 counter 都是 0，也能选出一个候选（`next`），再由 `if (c) break;` 进入重新赋值分支。
- `p = &task[NR_TASKS]; while (--i) { if (!*--p) continue; ... }`：从数组尾部向前遍历，跳过空槽。
- `(*p)->state == TASK_RUNNING && (*p)->counter > c`：只在 running 任务里选最大 counter；`>` 保证同分时不覆盖先选到的（尾部优先）。
- `if (c) break;`：只要有人 counter > 0 就结束循环；否则所有 running 任务 counter 都是 0，进入赋值。
- `(*p)->counter = ((*p)->counter >> 1) + (*p)->priority`：`>> 1` 把旧 counter 减半，再加 priority。之前睡过觉、counter 没怎么减的任务，重新赋值后会得到更大的 counter；一直占 CPU 的任务得到较小的 counter——这是 Linux 0.11 的“变种轮转 / 动态优先级”。
- `switch_to(next)`：真正切换。

`do_timer()` 里对应的是：`if ((--current->counter) > 0) return; schedule();`（counter 减不到正数就调度）。

### 1.3.3 lab6 版 vs Linux 0.11 版

| 项目 | lab6 实验指导 | Linux 0.11 课件 p.56 |
|---|---|---|
| 重置公式 | `counter = priority` | `counter = (counter >> 1) + priority` |
| 初始 counter | 0 | 0 |
| 第一轮 | 全 0 → 重置 → 选最大 priority | 全 0 → `c=0` → 重置 → 再选 |
| 遍历方向 | 题面若给就按题面（常用 `i=0..n-1`） | `while (--i)` 从尾部往前 |
| 同 counter | `>` 先到先得 | `>` 尾部优先 |
| 输出 | `SET` / `switch to`（示例格式） | 以题面给的输出格式为准 |

### 1.3.4 易错点

- `schedule` 重置后必须再扫一遍，否则 `next` 还是 idle。
- 用 `>` 不用 `>=`，否则同优先级会选到后一个（或覆盖先选的）。
- `current` 要在切换前更新；真实 lab6 里是 `current = next; __switch_to(prev, next);`。
- `do_timer` 要处理“当前任务 counter 已经是 0”的情况（idle）：不能先减成负数再判断，直接调度。
- `uint64_t` 用 `%llu` 或 `PRIu64`，不要用 `%d`。
- 题面要求输出 `SET` 行时，注意 idle 不打印。
- 如果题面要求复现 lab6 的优先级序列，不能用 libc `rand()`，要用课程 LCG（`seed = s - 1; seed = 6364136223846793005ULL * seed + 1; return seed >> 33;`）。

## 1.4 备选：页分配器

**题目特征**：给一块模拟物理内存，要求实现 `mm_init`、`alloc_page`、`free_pages`。页大小 4 KiB。

**答案：空闲链表**：

```c
#include <stdint.h>
#include <string.h>

#define PGSIZE   4096
#define PHY_SIZE (4 * 1024 * 1024)

static unsigned char mem[PHY_SIZE];

struct free_block {
    struct free_block *next;
};

static struct free_block *freelist;

static uintptr_t align_down(uintptr_t x) { return x & ~(uintptr_t)(PGSIZE - 1); }
static uintptr_t align_up(uintptr_t x)   { return align_down(x + PGSIZE - 1); }

void free_pages(void *addr) {
    struct free_block *p = (struct free_block *)align_down((uintptr_t)addr);
    memset(p, 0xfa, PGSIZE);
    p->next = freelist;
    freelist = p;
}

void *alloc_page(void) {
    struct free_block *p = freelist;
    if (!p)
        return NULL;
    freelist = p->next;
    return p;
}

void mm_init(void) {
    freelist = NULL;
    uintptr_t start = align_up((uintptr_t)mem);
    uintptr_t end   = (uintptr_t)mem + PHY_SIZE;

    for (uintptr_t p = start; p + PGSIZE <= end; p += PGSIZE)
        free_pages((void *)p);
}
```

**变体：位图分配器**：

```c
#define NPAGES (PHY_SIZE / PGSIZE)
static uint8_t bitmap[NPAGES / 8];

void *alloc_page_bitmap(void) {
    for (int i = 0; i < NPAGES; i++) {
        if (!(bitmap[i / 8] & (1u << (i % 8)))) {
            bitmap[i / 8] |= (1u << (i % 8));
            return mem + (size_t)i * PGSIZE;
        }
    }
    return NULL;
}

void free_pages_bitmap(void *addr) {
    size_t idx = ((unsigned char *)addr - mem) / PGSIZE;
    bitmap[idx / 8] &= ~(1u << (idx % 8));
}
```

**易错点**：

- `free_pages` 先向下对齐，再把页头当 `next` 指针。
- `memset(0xfa)` 是为了暴露出“用了已释放页”的 bug。
- `alloc_page` 空链表要返回 `NULL`。
- `mm_init` 起点对齐，终点不要越界。
- 如果题面给 `_ekernel` 和 `PHY_END`，把 `start` 改成 `align_up((uintptr_t)_ekernel)`。

---

## 1.5 备选：RISC-V 指令译码 / 立即数（C 模拟）

**题目特征**：输入 32 位指令，输出 opcode、rd、funct3、rs1、rs2、funct7、imm；或只要求某一种立即数。

**答案**：

```c
#include <stdint.h>
#include <stdio.h>

static int32_t sign_extend(uint32_t x, int bits) {
    uint32_t m = 1u << (bits - 1);
    x &= (bits == 32) ? 0xffffffffu : ((1u << bits) - 1);
    return (int32_t)((x ^ m) - m);
}

void decode(uint32_t inst) {
    uint32_t opcode = inst & 0x7f;
    uint32_t rd     = (inst >> 7)  & 0x1f;
    uint32_t funct3 = (inst >> 12) & 0x7;
    uint32_t rs1    = (inst >> 15) & 0x1f;
    uint32_t rs2    = (inst >> 20) & 0x1f;
    uint32_t funct7 = (inst >> 25) & 0x7f;

    int32_t imm_i = sign_extend(inst >> 20, 12);
    int32_t imm_s = sign_extend(((inst >> 25) << 5) | ((inst >> 7) & 0x1f), 12);

    int32_t imm_b = sign_extend(
        (((inst >> 31) & 1) << 12) |
        (((inst >> 7)  & 1) << 11) |
        (((inst >> 25) & 0x3f) << 5) |
        (((inst >> 8)  & 0xf) << 1), 13);

    int32_t imm_u = (int32_t)(inst & 0xfffff000u);

    int32_t imm_j = sign_extend(
        (((inst >> 31) & 1) << 20) |
        (((inst >> 12) & 0xff) << 12) |
        (((inst >> 20) & 1) << 11) |
        (((inst >> 21) & 0x3ff) << 1), 21);

    printf("opcode=%u rd=%u funct3=%u rs1=%u rs2=%u funct7=%u\n",
           opcode, rd, funct3, rs1, rs2, funct7);
    printf("imm_i=%d imm_s=%d imm_b=%d imm_u=%d imm_j=%d\n",
           imm_i, imm_s, imm_b, imm_u, imm_j);
}
```

**易错点**：

- `inst` 用 `uint32_t`，右移是逻辑右移；不要用有符号 `int`。
- B/J 立即数位拼接容易错，先按位画出来。
- `sign_extend` 的 `bits=32` 要特判，否则 `1u << 32` 是未定义行为。
- 题面只要一个立即数时，不要多打印。

---

## 1.6 备选：trap 帧 / CSR / SBI

**题目特征**：给 trap 帧布局或 C 模拟函数，要求补全保存/恢复；或问 CSR 位、`sret`、SBI 调用约定。机考用 C 语言作答，汇编只作理解背景，不要求提交。

**trap 帧偏移**：

| offset | 内容 | offset | 内容 |
| --- | --- | --- | --- |
| 0 | x1 ra | 128 | x18 s2 |
| 8 | x3 gp | 136 | x19 s3 |
| 16 | x4 tp | 144 | x20 s4 |
| 24 | x5 t0 | 152 | x21 s5 |
| 32 | x6 t1 | 160 | x22 s6 |
| 40 | x7 t2 | 168 | x23 s7 |
| 48 | x8 s0/fp | 176 | x24 s8 |
| 56 | x9 s1 | 184 | x25 s9 |
| 64 | x10 a0 | 192 | x26 s10 |
| 72 | x11 a1 | 200 | x27 s11 |
| 80 | x12 a2 | 208 | x28 t3 |
| 88 | x13 a3 | 216 | x29 t4 |
| 96 | x14 a4 | 224 | x30 t5 |
| 104 | x15 a5 | 232 | x31 t6 |
| 112 | x16 a6 | 240 | sepc |
| 120 | x17 a7 | 248 | 原 sp |

**保存 / 恢复顺序（理解用；机考按 C 实现）**：

1. 分配 256 B trap 帧，保存 x1、x3–x31；x0 不保存。
2. 原 `sp` 存 248，`sepc` 存 240；`sp` 最后恢复。
3. 进入 `trap_handler` 时以 `scause`、`sepc` 为参数；返回前如需跳过异常指令，`sepc += 4`（时钟中断不跳过）。
4. 恢复 x1、x3–x31，再恢复 `sp` 和 `sepc`，执行 `sret`。

**C 模拟保存/恢复**：

```c
#include <stdint.h>
#include <string.h>

struct trap_frame {
    uint64_t ra, gp, tp, t0, t1, t2, s0, s1;
    uint64_t a0, a1, a2, a3, a4, a5, a6, a7;
    uint64_t s2, s3, s4, s5, s6, s7, s8, s9, s10, s11;
    uint64_t t3, t4, t5, t6;
    uint64_t sepc;
    uint64_t sp;
};

void save_trap_frame(struct trap_frame *f, const uint64_t *x, uint64_t sepc, uint64_t sp) {
    memset(f, 0, sizeof(*f));
    f->ra = x[1];   f->gp = x[3];   f->tp = x[4];
    f->t0 = x[5];   f->t1 = x[6];   f->t2 = x[7];
    f->s0 = x[8];   f->s1 = x[9];
    f->a0 = x[10];  f->a1 = x[11];  f->a2 = x[12];  f->a3 = x[13];
    f->a4 = x[14];  f->a5 = x[15];  f->a6 = x[16];  f->a7 = x[17];
    f->s2 = x[18];  f->s3 = x[19];  f->s4 = x[20];  f->s5 = x[21];
    f->s6 = x[22];  f->s7 = x[23];  f->s8 = x[24];  f->s9 = x[25];
    f->s10 = x[26]; f->s11 = x[27];
    f->t3 = x[28];  f->t4 = x[29];  f->t5 = x[30];  f->t6 = x[31];
    f->sepc = sepc;
    f->sp = sp;
}

void restore_trap_frame(const struct trap_frame *f, uint64_t *x, uint64_t *sepc, uint64_t *sp) {
    x[1] = f->ra;   x[3] = f->gp;   x[4] = f->tp;
    x[5] = f->t0;   x[6] = f->t1;   x[7] = f->t2;
    x[8] = f->s0;   x[9] = f->s1;
    x[10] = f->a0;  x[11] = f->a1;  x[12] = f->a2;  x[13] = f->a3;
    x[14] = f->a4;  x[15] = f->a5;  x[16] = f->a6;  x[17] = f->a7;
    x[18] = f->s2;  x[19] = f->s3;  x[20] = f->s4;  x[21] = f->s5;
    x[22] = f->s6;  x[23] = f->s7;  x[24] = f->s8;  x[25] = f->s9;
    x[26] = f->s10; x[27] = f->s11;
    x[28] = f->t3;  x[29] = f->t4;  x[30] = f->t5;  x[31] = f->t6;
    *sepc = f->sepc;
    *sp = f->sp;
}
```

**CSR 速查**：

- `sstatus.SIE = bit1 = 0x2`
- `sie.STIE = bit5 = 0x20`
- 时钟中断 `scause = (1UL << 63) | 5 = 0x8000000000000005`
- `stvec` Direct 模式，低 2 位 00，地址 4 字节对齐
- `sret`：PC ← `sepc`，`SIE` ← `SPIE`，特权级 ← `SPP`

**SBI 速查**：

- `eid -> a7`，`fid -> a6`，参数 `arg0..arg5 -> a0..a5`
- 返回 `a0 = error`，`a1 = value`
- TIME EID `0x54494d45`，fid 0 = `set_timer`
- DBCN EID `0x4442434e`，fid 0 = 写缓冲区，fid 2 = 写单字节
- SRST EID `0x53525354`，fid 0 = system reset

**易错点**：

- x0 不保存；x2 的原值存 248；`sp` 最后恢复。
- 异常返回如果要跳过指令，改 `sepc`（例如 `sepc += 4`）；时钟中断不要跳过。
- `stvec` 没对齐，低两位不是 00。
- `sie` 和 `sstatus` 的位写反。
- 打印 64 位 `scause` 要用 `%llx` / `PRIx64`；`%x` 默认只处理 32 位，容易截断。

---

## 1.7 备选：简化 printk / 字符串函数

**题目特征**：不调用 `printf`，实现 `%d/%u/%x/%s/%c/%%`；或实现 `memset`、`strnlen`、`memcpy`。

**简化 printk**（下面按调用方传 `long long` / `unsigned long long` 写；若题面按标准 C 传 `int` / `unsigned int`，把对应的 `va_arg` 类型改掉）：

```c
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>

static void print_unsigned(unsigned long long v, int base, int upper) {
    char buf[64];
    const char *digits = upper ? "0123456789ABCDEF" : "0123456789abcdef";
    int n = 0;
    if (v == 0) {
        putchar('0');
        return;
    }
    while (v) {
        buf[n++] = digits[v % (unsigned)base];
        v /= (unsigned)base;
    }
    while (n--) putchar(buf[n]);
}

void printk(const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);

    for (const char *p = fmt; *p; p++) {
        if (*p != '%') {
            putchar(*p);
            continue;
        }
        p++;
        switch (*p) {
            case 'd': {
                long long v = va_arg(ap, long long);
                if (v < 0) {
                    putchar('-');
                    print_unsigned((unsigned long long)(-v), 10, 0);
                } else {
                    print_unsigned((unsigned long long)v, 10, 0);
                }
                break;
            }
            case 'u': print_unsigned(va_arg(ap, unsigned long long), 10, 0); break;
            case 'x': print_unsigned(va_arg(ap, unsigned long long), 16, 0); break;
            case 'X': print_unsigned(va_arg(ap, unsigned long long), 16, 1); break;
            case 's': {
                const char *s = va_arg(ap, const char *);
                while (*s) putchar(*s++);
                break;
            }
            case 'c': putchar((char)va_arg(ap, int)); break;
            case '%': putchar('%'); break;
            default: putchar('%'); putchar(*p); break;
        }
    }

    va_end(ap);
}
```

**字符串函数**：

```c
void *memset(void *dst, int c, size_t n) {
    unsigned char *p = dst;
    while (n--) *p++ = (unsigned char)c;
    return dst;
}

size_t strnlen(const char *s, size_t maxlen) {
    size_t n = 0;
    while (n < maxlen && s[n] != '\0') n++;
    return n;
}

void *memcpy(void *dst, const void *src, size_t n) {
    unsigned char *d = dst;
    const unsigned char *s = src;
    while (n--) *d++ = *s++;
    return dst;
}
```

**易错点**：

- `va_arg` 类型要和调用方一致；题面用 `int` 就不要取 `long long`。
- 负数先打印 `-`，再打印绝对值；注意 `LLONG_MIN` 边界。
- `memset` 返回 `dst`，不要返回 `void`。
- `memcpy` 不处理重叠；重叠要用 `memmove`。

---

# 二、软件相关概念 / 填空题

1. **trap 帧**：x1、x3–x31、sepc、原 sp；x0 不保存；sp 最后恢复。
2. **CSR**：`sstatus.SIE = bit1 = 0x2`，`sie.STIE = bit5 = 0x20`，`stvec` 4 字节对齐（低 2 位 00），时钟中断 `scause = 0x8000000000000005`。
3. **sret**：PC ← `sepc`，SIE ← `SPIE`，特权级 ← `SPP`。
4. **__switch_to**：只保存 `ra`、`sp`、`s0–s11`；caller-saved 已由 trap 保存。
5. **schedule（lab6）**：先找最大 counter；全 0 才重置为 priority；重置后必须再扫一遍；用 `>` 不用 `>=`。
6. **schedule（Linux 0.11）**：重置公式是 `counter = (counter >> 1) + priority`；`c = -1`、从数组尾部 `while (--i)` 往前扫；`if (c) break;`。
7. **do_timer**：当前任务 `counter > 0` 则减一；减到 0 调用 `schedule`；idle 的 counter 为 0，直接调度。
8. **round robin**：时间片用完回队尾；从 current 的下一个 PID 起 `(start + k) % NR_TASKS` 循环找 running，跳过 idle；不比较 priority 大小。
9. **页分配**：PCB 在页低地址，栈在页高地址；`sp = page + PGSIZE`；页大小 4 KiB，地址需对齐。
10. **空闲链表**：`free_pages` 先把地址向下对齐，再把页头当 `next` 指针；`alloc_page` 从链表头取，空链表返回 `NULL`。
11. **启动栈**：lab6 用 `.bss.stack`，`sp = _sbss`；不要用 `_ekernel + 4 KiB`，会被 `mm_init` 覆盖。
12. **SBI**：`eid -> a7`，`fid -> a6`，参数 `arg0..arg5 -> a0..a5`，返回 `a0 = error`、`a1 = value`。
13. **启动链**：M-mode OpenSBI → S-mode 内核 `0x80200000` → 设栈 / `stvec` / `sie` / 时钟 → 开 `sstatus.SIE` → `start_kernel`。
14. **MIDELEG / MEDELEG**：分别把中断 / 异常委托给 S-mode；lab5 依赖 `MIDELEG[5]`（STI）。
15. **无 M 扩展**：乘除法走 `lib/muldi3.S`、`lib/div.S` 的 `__muldi3` / `__udivdi3` / `__umoddi3`，或 trap-and-emulate。
16. **`-march=rv64ia_zicsr_zifencei`**：RV64I + 原子 + CSR + 指令流屏障；没有 M 扩展。
17. **`-mcmodel=medany`**：`la` 用 PC 相对寻址，代码可放在任意 2 GiB 范围。
18. **C 变参**：`va_start` / `va_arg` / `va_end` 成对使用；`va_arg` 的类型必须与调用方实际传入的类型一致。
19. **C 格式符**：`uint64_t` 用 `%llu`（强转 `unsigned long long`）或 `<inttypes.h>` 的 `PRIu64`；`%x` 默认按 32 位处理，打印 64 位用 `%llx` / `PRIx64`。
20. **有符号右移**：指令字段和位拼接用 `uint32_t` / `uint64_t`；有符号右移会做算术移位，容易拼错。
21. **sign_extend**：`bits = 32` 时必须特判，避免 `1u << 32` 未定义行为。
22. **空闲链表 vs 位图**：空闲链表分配释放 O(1)；位图按位标记，查找 O(N)，释放时要检查下标边界。
23. **系统调用表**：`sys_call_table` 是按调用号索引的函数指针数组；题面给号，要写 `sys_call_table[nr] = handler;`；分派时先检查 `nr` 不越界、表项不为 `NULL`。
24. **系统调用返回值**：内核 handler 的返回值由返回路径写回 `pt_regs`（RISC-V `a0`、ARM64 `regs[0]`=x0、x86-64 `ax`）；只 `return` 不写回 `pt_regs`，用户态读不到。
25. **`clone` flags**：`CLONE_VM` 共享地址空间，`CLONE_FS` 共享文件系统信息，`CLONE_FILES` 共享打开文件表，`CLONE_SIGHAND` 共享信号处理；位掩码用 `flags & FLAG` 判断。
26. **`fork` / `clone` 的返回值**：父进程得到子进程 pid，子进程得到 0；父进程由系统调用返回路径写 `pt_regs`，子进程由 `copy_thread` 复制父 `pt_regs` 后把返回值寄存器清 0。

---

# 三、PTA 现场流程

## 3.1 考前与入场（2026-12-25 考生须知）

- 时间：**12-27（周日）10:00–12:00**，120 分钟；**提前 20 分钟**到紫金港计算中心指定的大门口排队。
- 证件：必须带**身份证 / 学生证 / 校园卡**（照片和文字清晰可辨），否则不能参加考试、成绩记 0 分。
- 入场：进东西门只能手持**有效证件和一只笔**；其他物品一律不许带进大楼，必须装包封口（**手机必须关机**）放在东西门外。
- 草稿纸统一发放；机器故障及时报告监考老师。
- 考试纪律：**不能提前结束考试，考试期间不允许离开考场**；只能用机房统一安装的 C 编程环境和 OMS 考试客户端，不得关闭 OMS 窗口或登出；**迟到超过 20 分钟不允许进场**。
- 待确认：课上老师口述“做完了可以提前离场”，与考生须知“不能提前结束考试、不得离开考场”矛盾，以现场监考老师口径为准。

## 3.2 答题流程

1. 读题：三题均为 C 语言、带挖空的代码补全题（约 100–150 行，一题不超过 100 行，注释详细）；先通读题干和 `main`，确认要填哪几行。`main` 已处理输入输出，不要自己重写 I/O。
2. 复制代码：允许把题干代码拷进答题框（老师关闭了“禁止复制代码”选项）；不要在框里只写两行，要把完整代码拷进去再补空。
3. 写代码：先写主路径，边界留到最后。
4. 编译：先修第一个错误；PTA 只显示前几条。
5. 对样例：逐字符比对输出，注意空格、换行、大小写。
6. WA 时：检查数组边界、`uint64_t` 格式、`rand` 序列、是否多打印。
7. 时间不够：先保证三题都能编译、都过 sample（每题 100 分、5 个 test case 每个 20 分），再回头补边界；不要死磕一题。

---

# 四、三题模拟（2026 最终口径，C 语言）

按 2 小时模拟（以考试通知为准）。2026-12-25 课堂最终定为 **3 题**：`syscall`、`schedule（round robin）`、`schedule（lab6 逻辑）`，全部用 C 语言完成。下面“题 1 / 题 2 / 题 3”对应这三题；页分配器、trap 帧等原备选内容保留在“备选题型”里，复习余力再看。

## 题 1：syscall（约 35 分钟）

1. 说明用户态到内核态的路径：`ecall` / `svc` / `syscall` → trap 入口保存到 `pt_regs` → 取号 → 查 `sys_call_table[nr]` → 执行 handler → 返回值写回 `pt_regs` → 恢复用户态；
2. 按题面给的调用号，把 handler 填进 `sys_call_table`；
3. 写分派函数：检查越界 / 空表项，查表调用 handler，把返回值写回 `pt_regs` 的返回寄存器；
4. 若题面是 `clone`：按 `clone_flags` 判断 `CLONE_VM`、`CLONE_FS`、`CLONE_FILES`、`CLONE_SIGHAND` 分别共享还是复制哪些资源，父进程返回子 pid、子进程返回 0。

答案见 §1.1。

## 题 2：schedule（round robin，约 35 分钟）

1. 给定 `task[]` 与 `TASK_RUNNING`，从 `current` 之后按 PID 循环找下一个可运行任务（跳过 idle）；
2. 时间片用完（`counter` 减到 0）时切到下一个任务，并把刚用完时间片的任务重新装满；
3. 若是到达时间 + 时间片的完整模拟：按到达时间入队，队首运行 `min(remain, quantum)`，没跑完回队尾，输出完成 / 等待 / 周转时间。

答案见 §1.2。

## 题 3：schedule（lab6 逻辑，约 40 分钟）

给 `struct task_struct` 和 `task[]`，要求：

1. 实现 `task_init`，优先级用课程 LCG；
2. 实现 `schedule`，全 0 时重置（lab6：`counter = priority`；Linux 0.11：`counter = (counter >> 1) + priority`），重置后再扫一遍；
3. 实现 `do_timer`；
4. 说明为什么 `schedule` 要扫两遍、`if (c) break;` 和 `c = -1` 的作用。

答案见 §1.3。

## 备选题型（保留）

### 页分配器（约 30 分钟）

给一块 `mem[PHY_SIZE]`，页大小 4 KiB，要求：

1. 实现 `mm_init`，把所有页挂到空闲链表；
2. 实现 `alloc_page`，空链表返回 `NULL`；
3. 实现 `free_pages`，先向下对齐再回收；
4. 说明 `mm_init` 的起止地址如何避免越界。

答案见 §1.4。

### trap 帧 / CSR / SBI（约 25 分钟）

要求用 C 语言：

1. 按 256 字节布局实现 `save_trap_frame` 和 `restore_trap_frame`；
2. 说明 x0、sp、sepc 的位置；
3. 简答 `sstatus.SIE`、`sie.STIE`、时钟中断 `scause` 的值，以及 `sret` 恢复哪些状态。

答案见 §1.6。

### 其他备选

- RISC-V 指令译码 / 立即数（C 位运算）：见 §1.5。
- 简化 `printk` / 字符串函数：见 §1.7。

## 检查（约 10 分钟）

- 输出格式、数组边界、`uint64_t` 打印、`rand` 序列、是否多打印。
- 每题是否至少过了 sample；没有编译错误再优化。

---

# 五、最后检查

- 2026 最终 **3 题**均为 C 语言软件题：先保证 `syscall`（填表 + 返回写 `pt_regs`）、`schedule` RR、`schedule` lab6/Linux 0.11 三条主干能默写；页分配器、trap 帧保存/恢复等作为备选。
- syscall 重点检查：`sys_call_table[nr] = handler` 的号对不对；分派要查越界和 `NULL`；返回值写回 `pt_regs`（RISC-V `a0` / ARM64 `regs[0]` / x86-64 `ax`）。
- lab6 重点检查：`schedule` 两遍扫描；重置公式按题面（lab6 `priority` / Linux 0.11 `(counter >> 1) + priority`）；用 `>` 不用 `>=`；`do_timer` 处理 idle。
- RR 重点检查：`(start + k) % NR_TASKS` 先 `+1` 再取模；跳过 idle；时间片用完回队尾；经典 RR 的 `finish` / `waiting` / `turnaround` 公式。
- `clone` 重点检查（若考）：`flags` 用 `&` 判断；父进程返回子 pid、子进程返回 0；`copy_thread` 里把子进程 `pt_regs` 的返回寄存器清 0；`CLONE_VM` 影响父子是否看到同一块 buffer。
- 概念题优先背：系统调用表、返回值在 `pt_regs`、`fork` / `clone` 的两个返回值、四个 `CLONE_*` flag、`__switch_to` 的 14 个寄存器、`schedule` 两遍扫描、页分配对齐。
- 代码检查：`#include` 齐全、`%llu` / `PRIu64` 格式符正确、数组边界、没有调试输出；按题面要求补全完整代码后再提交。
