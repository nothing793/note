# 计算机系统Ⅱ PTA 机考复习资料（软件部分·C 语言）

> 适用：2026 PTA 机考；**只涉及软件部分，使用 C 语言**。
> **2026-12-22 课堂最新口径**：机试时间为 **12-27（周日）上午 10:00–12:00**，地点 **海洋学院机房**（座位提前发布）；最终仍为 **2 题**：系统调用（12-18 口径为 `clone`）+ `scheduling`。每题约 1 小时，共 2 小时；每题代码量约 10–15 行；题面带分步 hint，现场可编译、提供样例，按 OJ 方式测试；不能用大模型；12-25（周五）再详细说明题目。原“3 题”版本中的其余模板保留为备选。
> 复习顺序：先看 §1.1（scheduling）与 §1.2（clone 系统调用）；§1.3–§1.6 的页分配、译码、trap、printk 保留作备选；软件概念填空见第二节。
> PTA 不提供本地仓库、Docker、QEMU、GDB。下面代码按“题面给接口，自己补实现”写，不依赖课程头文件；如果题面给了结构体、宏或函数签名，以题面为准。
> 更新日期：2026-12-22

## 0. 先判断题目类型

| 题型 | 特征 | 对策 |
| --- | --- | --- |
| 函数题 | 题面给函数签名和全局变量，要求补函数 | 不要带 `main`，不要多打印，按签名返回 |
| 完整程序题 | 要求读输入、写输出 | 严格按输入输出格式，先对样例 |
| 程序填空 | 给代码挖空 | 看上下文变量名、类型、缩进，填最小改动 |
| 简答/概念 | 问 CSR、trap、调度、页分配 | 先写结论，再写一两句原因 |

时间建议（按 2 题、2 小时，以考试通知为准）：读题 10–15 分钟，写代码 60–70 分钟，编译/对样例 20 分钟，调试 15–20 分钟，检查 10 分钟。

---

# 一、软件题模板（2026 最终两题优先，全部 C 语言）

## 1.1 必考：线程调度模拟

> 2026-12-18 课堂：`scheduling` 是最终两题之一；老师提示出题思路仿照实验，并让再看 Linux 0.11 的调度代码（`schedule()` 两遍扫描、`do_timer()` 减 counter、`switch_to`；课程笔记见 `笔记/os-04_第04讲_调度入门与Linux调度代码演进.md` §2）。

**题目特征**：给 `struct task_struct`、`NR_TASKS`、`PRIORITY_MIN/MAX`，要求实现 `task_init`、`do_timer`、`schedule`，输出 `SET` / `switch to`。

**核心规则**：

- `counter > 0` 才运行；每次时钟减一；减到 0 调度。
- `schedule` 先找最大 `counter`；如果全是 0，先把所有 `counter` 重置为 `priority`，再扫第二遍。
- 用 `>` 不用 `>=`，否则同优先级会选到后一个。
- `current` 在切换前更新。
- 如果要求复现 lab6 的优先级序列，不能用 libc `rand()`，要用课程 LCG。

**答案（完整可编译）**：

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

    for (int i = 0; i < NR_TASKS; i++) {
        if (task[i]->state == TASK_RUNNING && task[i]->counter > max_counter) {
            max_counter = task[i]->counter;
            next = task[i];
        }
    }

    if (max_counter == 0) {
        for (int i = 0; i < NR_TASKS; i++) {
            task[i]->counter = task[i]->priority;
            if (i != 0)
                print_task("SET", task[i]);
        }

        for (int i = 0; i < NR_TASKS; i++) {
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

**变体 1：纯轮转**。不看 priority，按 PID 循环找下一个 running：

```c
void schedule_rr(void) {
    int start = (int)current->pid;
    for (int k = 1; k <= NR_TASKS; k++) {
        int i = (start + k) % NR_TASKS;
        if (task[i]->state == TASK_RUNNING) {
            switch_to(task[i]);
            return;
        }
    }
}
```

**变体 2：最高优先级优先**。`schedule` 里先比 `priority`，相同再比 `pid`：

```c
if (task[i]->state == TASK_RUNNING &&
    (task[i]->priority > best->priority ||
     (task[i]->priority == best->priority && task[i]->pid < best->pid))) {
    best = task[i];
}
```

**易错点**：

- `srand` 只调一次；每个线程的 priority 范围是 `[PRIORITY_MIN, PRIORITY_MAX]`。
- `schedule` 重置后必须再扫一遍，否则 `next` 还是 idle。
- `current` 要在 `__switch_to` 之前更新。
- `uint64_t` 用 `%llu` 或 `PRIu64`；不要用 `%d`。
- 如果题面要求输出 `SET` 行，注意 idle 不打印。

---

## 1.2 必考：clone 系统调用

> 2026-12-18 课堂：`clone` 系统调用是最终两题之一。老师提到会涉及 `sys_call_table`、`pt_regs` 等上课内容，并强调“返回值放在 `pt_regs` 里”；实际函数签名、参数顺序和 hint 以题面为准。

### 1.2.1 系统调用主干

用户态 → 执行 `syscall` / `svc` / `ecall` → `kernel_entry` 把用户寄存器保存到内核栈上的 `pt_regs` → 取系统调用号，查 `sys_call_table[nr]` → 调用 `sys_clone`（或题面给定的 handler）→ 返回值写回 `pt_regs` 的返回寄存器 → `kernel_exit` 恢复用户态。

不同架构的常见约定（考试以题面为准）：

| 架构 | 系统调用号寄存器 | 返回值寄存器 | `pt_regs` 常见写法 |
|---|---|---|---|
| ARM64 | `x8` | `x0` | `regs->regs[0]` |
| RISC-V | `a7` | `a0` | `regs->a0` / `regs->regs[10]` |
| x86_64 | `rax` | `rax` | `regs->ax` |

系统调用表就是按调用号索引的函数指针数组：用户只负责把编号和参数放到约定寄存器；内核保存现场后查表调用，返回时把结果写回 `pt_regs`。

### 1.2.2 `clone` 的语义：flags 决定共享什么

`clone()` 既可以创建进程，也可以创建线程，区别就在 `flags`：

| flag | 共享 / 复制的内容 | 不设时的行为 |
|---|---|---|
| `CLONE_VM` | 地址空间（`mm_struct`） | 子进程有独立地址空间（写时复制） |
| `CLONE_FS` | 文件系统信息（root、cwd、umask） | 复制一份 `fs_struct` |
| `CLONE_FILES` | 打开文件描述符表（`files_struct`） | 复制一份文件描述符表 |
| `CLONE_SIGHAND` | 信号处理函数（`sighand_struct`） | 子进程有独立的信号处理 |
| `CLONE_THREAD`（补充） | 同一线程组（共享 `tgid`） | 新进程（新 `tgid`） |

**课堂 `CLONE_VM` 演示**：父进程 buffer 写 `hello from parent`，`clone` 执行的子函数把 buffer 改成 `hello from child`：

- 加 `CLONE_VM`：父子共享地址空间，父进程看到 `hello from child`；
- 不加 `CLONE_VM`：子进程改自己的地址空间，父进程仍看到 `hello from parent`。

### 1.2.3 返回值：父进程得到子 pid，子进程得到 0

以 Linux 的 `fork` / `clone` 路径为例：

- 内核实现 `kernel_clone()` 创建子进程，向**父进程**返回子进程的 pid；
- 父进程通过系统调用返回路径把返回值写进自己的 `pt_regs`（ARM64 是 `x0`，即 `regs[0]`）；
- 子进程在 `copy_thread()` 里复制父进程的 `pt_regs`，然后把返回值寄存器清零（`childregs->regs[0] = 0`），并把内核 PC 设为 `ret_from_fork`；
- 所以父子回到用户态后，同一个 `clone()` 调用在父进程里得到子 pid，在子进程里得到 0；出错时返回负数错误码（如 `-ENOMEM`）。

### 1.2.4 简化模拟模板

下面的代码假设题面用 ARM64 风格的 `pt_regs`（`regs[0]` 是返回值寄存器），把 `flags` 放在 `regs[0]` 传入；如果题面用 `a0` / `ax` 或自定义参数位置，按题面改即可。代码只演示 `CLONE_VM`，其他 flag 按同样方式用 `flags & FLAG` 判断。

```c
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CLONE_VM       0x00000100UL
#define CLONE_FS       0x00000200UL
#define CLONE_FILES    0x00000400UL
#define CLONE_SIGHAND  0x00000800UL
#define CLONE_THREAD   0x00010000UL  /* 补充：同一线程组 */

#define NR_TASKS 8
#define NR_SYSCALLS 512

/* 题面若用 RISC-V / x86_64 的 pt_regs，把 regs[0] 换成 a0 / ax 等 */
struct pt_regs {
    unsigned long regs[31];   /* ARM64：regs[0] 是 x0（系统调用返回值） */
    unsigned long syscallno;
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
    unsigned long flags = regs->regs[0];   /* 参数位置以题面为准 */
    struct task_struct *child = alloc_task();
    if (!child) return -1;                 /* 真实内核：-ENOMEM */

    child->flags = flags;
    child->tgid = (flags & CLONE_THREAD) ? current->tgid : child->pid;

    if (flags & CLONE_VM) {
        child->mm = current->mm;           /* 共享地址空间 */
    } else {
        child->mm = malloc(sizeof(*child->mm));
        child->mm->buffer = dup_str(current->mm->buffer); /* 简化：复制一份 */
    }

    /* 子进程：复制父进程现场，把返回值寄存器清 0；
       真实 Linux 这一步在 copy_thread() 里完成。 */
    child->regs = *regs;
    child->regs.regs[0] = 0;

    /* 父进程：返回子进程 pid；真实内核由系统调用返回路径写回 pt_regs */
    regs->regs[0] = (unsigned long)child->pid;
    return child->pid;
}

static long do_syscall(struct pt_regs *regs) {
    unsigned long nr = regs->syscallno;
    if (nr >= NR_SYSCALLS || sys_call_table[nr] == NULL) return -1;
    long ret = sys_call_table[nr](regs);
    regs->regs[0] = (unsigned long)ret;    /* 返回路径写回 pt_regs */
    return ret;
}

int main(void) {
    static struct task_struct init_task;
    init_task.pid = init_task.tgid = 1;
    init_task.used = 1;
    init_task.mm = malloc(sizeof(struct mm_struct));
    init_task.mm->buffer = dup_str("hello from parent");
    current = &init_task;

    sys_call_table[217] = sys_clone;  /* 编号只是示例，以题面为准 */

    struct pt_regs regs = {0};
    regs.syscallno = 217;
    regs.regs[0] = CLONE_VM;          /* clone flags */

    long ret = do_syscall(&regs);
    struct task_struct *child = NULL;
    for (int i = 0; i < NR_TASKS; i++)
        if (tasks[i].used) child = &tasks[i];

    printf("parent sees: %ld, child sees: %lu, shared mm: %d\n",
           ret, child->regs.regs[0], child->mm == init_task.mm);

    /* 模拟子进程写 buffer：共享时父进程能看到；不共享时看不到 */
    strcpy(child->mm->buffer, "hello from child");
    printf("parent buffer: %s\n", init_task.mm->buffer);
    return 0;
}
```

运行结果：

- 带 `CLONE_VM`：`parent sees: 1000, child sees: 0, shared mm: 1`，`parent buffer: hello from child`；
- 把 `regs.regs[0]` 改为 `0`（不设 `CLONE_VM`）：`shared mm: 0`，`parent buffer: hello from parent`。

### 1.2.5 易错点

- `flags` 是位掩码，判断要用 `flags & CLONE_VM`，不要写 `flags == CLONE_VM`。
- 父子返回值不同：父进程得到子进程 pid，子进程得到 0；不要两边都写成 pid。
- 返回值在 `pt_regs` 里，不是普通函数返回值；如果题面只给 `struct pt_regs *`，要写回对应的返回寄存器（ARM64 `regs[0]` / RISC-V `a0` / x86_64 `ax`）。
- `CLONE_THREAD` 时 `pid`（TID）不同，但 `tgid`（进程号）相同；不设 `CLONE_THREAD` 时 `tgid = 子 pid`。
- 系统调用号越界或表项为空时返回负数错误码。
- `copy_thread` 里子进程 `pt_regs` 是复制父进程的，别忘了把返回值寄存器清零。
- 如果题面考 Linux 0.11 的 `sys_fork` / `do_fork`，思路类似：复制 `task_struct`、分配 PID、把子进程的返回值置 0。

---

## 1.3 备选：页分配器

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

## 1.4 备选：RISC-V 指令译码 / 立即数（C 模拟）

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

## 1.5 备选：trap 帧 / CSR / SBI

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

## 1.6 备选：简化 printk / 字符串函数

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
5. **schedule**：先找最大 counter；全 0 才重置为 priority；重置后必须再扫一遍；用 `>` 不用 `>=`。
6. **do_timer**：当前任务 `counter > 0` 则减一；减到 0 调用 `schedule`；idle 的 counter 为 0。
7. **页分配**：PCB 在页低地址，栈在页高地址；`sp = page + PGSIZE`；页大小 4 KiB，地址需对齐。
8. **空闲链表**：`free_pages` 先把地址向下对齐，再把页头当 `next` 指针；`alloc_page` 从链表头取，空链表返回 `NULL`。
9. **启动栈**：lab6 用 `.bss.stack`，`sp = _sbss`；不要用 `_ekernel + 4 KiB`，会被 `mm_init` 覆盖。
10. **SBI**：`eid -> a7`，`fid -> a6`，参数 `arg0..arg5 -> a0..a5`，返回 `a0 = error`、`a1 = value`。
11. **启动链**：M-mode OpenSBI → S-mode 内核 `0x80200000` → 设栈 / `stvec` / `sie` / 时钟 → 开 `sstatus.SIE` → `start_kernel`。
12. **MIDELEG / MEDELEG**：分别把中断 / 异常委托给 S-mode；lab5 依赖 `MIDELEG[5]`（STI）。
13. **无 M 扩展**：乘除法走 `lib/muldi3.S`、`lib/div.S` 的 `__muldi3` / `__udivdi3` / `__umoddi3`，或 trap-and-emulate。
14. **`-march=rv64ia_zicsr_zifencei`**：RV64I + 原子 + CSR + 指令流屏障；没有 M 扩展。
15. **`-mcmodel=medany`**：`la` 用 PC 相对寻址，代码可放在任意 2 GiB 范围。
16. **C 变参**：`va_start` / `va_arg` / `va_end` 成对使用；`va_arg` 的类型必须与调用方实际传入的类型一致。
17. **C 格式符**：`uint64_t` 用 `%llu`（强转 `unsigned long long`）或 `<inttypes.h>` 的 `PRIu64`；`%x` 默认按 32 位处理，打印 64 位用 `%llx` / `PRIx64`。
18. **有符号右移**：指令字段和位拼接用 `uint32_t` / `uint64_t`；有符号右移会做算术移位，容易拼错。
19. **sign_extend**：`bits = 32` 时必须特判，避免 `1u << 32` 未定义行为。
20. **空闲链表 vs 位图**：空闲链表分配释放 O(1)；位图按位标记，查找 O(N)，释放时要检查下标边界。
21. **系统调用返回值**：内核 handler 的返回值由返回路径写回 `pt_regs`（ARM64 `regs[0]`=x0，RISC-V `a0`，x86_64 `ax`）；用户态从对应寄存器取返回值。
22. **`clone` flags**：`CLONE_VM` 共享地址空间，`CLONE_FS` 共享文件系统信息，`CLONE_FILES` 共享打开文件表，`CLONE_SIGHAND` 共享信号处理；位掩码用 `flags & FLAG` 判断。
23. **`fork` / `clone` 的返回值**：父进程得到子进程 pid，子进程得到 0；父进程由系统调用返回路径写 `pt_regs`，子进程由 `copy_thread` 复制父 `pt_regs` 后把返回值寄存器清 0。

---

# 三、PTA 现场流程

1. 读题：先确认是函数题还是完整程序题，找函数签名、全局变量、输入输出格式；机考 2 题均为 C 语言软件题，不要花时间写 Verilog。
2. 写代码：先写主路径，边界留到最后。
3. 编译：先修第一个错误；PTA 只显示前几条。
4. 对样例：逐字符比对输出，注意空格、换行、大小写。
5. WA 时：检查数组边界、`uint64_t` 格式、`rand` 序列、是否多打印。
6. 时间不够：先保证编译通过和主路径，再补边界；两题都要留时间过样例，不要死磕一题。

---

# 四、两题模拟（2026 最终口径，C 语言）

按 2 小时模拟（以考试通知为准）。2026-12-18 课堂最终定为 2 题：`scheduling` 与 `clone` 系统调用，全部用 C 语言完成。下面“题 1 / 题 2”对应这两题；页分配器、trap 帧等原三题版内容保留在“备选题型”里，复习余力再看。

## 题 1：线程调度模拟（约 50 分钟）

给 `struct task_struct` 和 `task[]`，要求：

1. 实现 `task_init`，优先级用课程 LCG；
2. 实现 `schedule`，全 0 时重置；
3. 实现 `do_timer`；
4. 说明为什么 `schedule` 要扫两遍。

答案见 1.1。

## 题 2：clone 系统调用（约 50 分钟）

要求用 C 语言：

1. 说明用户态到内核态的路径：`syscall` / `svc` / `ecall` → `kernel_entry` 保存到 `pt_regs` → 查 `sys_call_table[nr]` → 执行 handler → 返回值写回 `pt_regs` → `kernel_exit` 恢复用户态；
2. 按 `clone_flags` 判断 `CLONE_VM`、`CLONE_FS`、`CLONE_FILES`、`CLONE_SIGHAND` 分别共享还是复制哪些资源；
3. 说明为什么父进程得到子进程 pid、子进程得到 0，以及 `copy_thread` 里 `childregs->regs[0] = 0` 的作用；
4. 写一个简化版 `sys_clone`（或按题面补全函数），正确处理 `flags` 和返回值。

答案见 1.2。

## 备选题型（原三题版保留）

### 页分配器（约 30 分钟）

给一块 `mem[PHY_SIZE]`，页大小 4 KiB，要求：

1. 实现 `mm_init`，把所有页挂到空闲链表；
2. 实现 `alloc_page`，空链表返回 `NULL`；
3. 实现 `free_pages`，先向下对齐再回收；
4. 说明 `mm_init` 的起止地址如何避免越界。

答案见 1.3。

### trap 帧 / CSR / SBI（约 25 分钟）

要求用 C 语言：

1. 按 256 字节布局实现 `save_trap_frame` 和 `restore_trap_frame`；
2. 说明 x0、sp、sepc 的位置；
3. 简答 `sstatus.SIE`、`sie.STIE`、时钟中断 `scause` 的值，以及 `sret` 恢复哪些状态。

答案见 1.5。

### 其他备选

- RISC-V 指令译码 / 立即数（C 位运算）：见 1.4。
- 简化 `printk` / 字符串函数：见 1.6。

## 检查（约 15 分钟）

- 输出格式、数组边界、`uint64_t` 打印、`rand` 序列、函数题是否带 `main`。
- 每题是否至少过了样例；没有编译错误再优化。

---

# 五、最后检查

- 2026 最终 2 题均为 C 语言软件题：先保证 `task_init` / `schedule` / `do_timer` 与 `clone` 系统调用两条主干能默写；页分配器、trap 帧保存/恢复等作为备选。
- `clone` 重点检查：`flags` 用 `&` 判断；父进程返回子 pid、子进程返回 0；返回值写回 `pt_regs`（ARM64 `regs[0]` / RISC-V `a0` / x86_64 `ax`）；`CLONE_VM` 影响父子是否看到同一块 buffer；不要漏掉 `sys_call_table` 分派。
- 概念题优先背：系统调用返回值在 `pt_regs`、`fork` / `clone` 的两个返回值、四个 `CLONE_*` flag、`__switch_to` 的 14 个寄存器、`schedule` 两遍扫描、页分配对齐。
- 代码检查：函数题不带 `main`、`#include` 齐全、`%llu` / `PRIu64` 格式符正确、数组边界、没有调试输出。
- PTA 上不要输出调试信息；样例通过后再提交。
