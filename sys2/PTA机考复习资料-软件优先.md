# 计算机系统Ⅱ PTA 机考复习资料（软件优先版）

> 适用：PTA 在线判题，软件题为主，硬件题不确定。
> 复习顺序：软件 70%，概念 20%，硬件保底 10%。
> PTA 不提供本地仓库、Docker、QEMU、GDB。下面代码按“题面给接口，自己补实现”写，不依赖 `core_struct.vh`、`sbi.h`、`private_kdefs.h`。

## 0. 先判断题目类型

| 题型 | 特征 | 对策 |
| --- | --- | --- |
| 函数题 | 题面给函数签名和全局变量，要求补函数 | 不要带 `main`，不要多打印，按签名返回 |
| 完整程序题 | 要求读输入、写输出 | 严格按输入输出格式，先对样例 |
| 程序填空 | 给代码挖空 | 看上下文变量名、类型、缩进，填最小改动 |
| 简答/概念 | 问 CSR、流水线、调度 | 先写结论，再写一两句原因 |

时间建议：读题 5 分钟，写代码 40–50 分钟，编译/对样例 20 分钟，调试 20 分钟，检查 15 分钟。

---

# 一、软件题四大题型

## 1.1 最高频：线程调度模拟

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

## 1.2 高频：页分配器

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

## 1.3 高频：RISC-V 指令译码 / 立即数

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

## 1.4 中高频：trap 帧 / CSR / SBI

**题目特征**：给 trap 帧布局或 `_traps` 骨架，要求填空/写保存恢复；或问 CSR 位、`sret`、SBI 调用约定。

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

**`_traps` 关键行（填空答案）**：

```asm
addi sp, sp, -256
sd   x1,   0(sp)
sd   x3,   8(sp)
sd   x4,  16(sp)
sd   x5,  24(sp)
# ... x6 ~ x31 依次 32 ~ 232
addi t0, sp, 256
sd   t0, 248(sp)
csrr t0, sepc
sd   t0, 240(sp)
csrr a0, scause
csrr a1, sepc
call trap_handler
ld   t0, 240(sp)
csrw sepc, t0
# ... 恢复 x1, x3 ~ x31
ld   sp, 248(sp)
sret
```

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
- `printk` 用 `%x` 打印 64 位 `scause`，只出低 32 位。

---

## 1.5 中频：简化 printk / 字符串函数

**题目特征**：不调用 `printf`，实现 `%d/%u/%x/%s/%c/%%`；或实现 `memset`、`strnlen`、`memcpy`。

**简化 printk**：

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

# 二、概念题 / 填空题

1. **六级流水线各段**：IF1 发取指，IF2 收指令，ID 译码/读寄存器，EXE 计算/解析分支/发访存，MEM 完成访存，WB 写回/提交。
2. **forwarding 优先级**：EXE > MEM > WB；x0 不参与。
3. **load-use**：load 的数据在 MEM 末尾才回来；消费者在 ID 时要停到数据可用。
4. **flush**：清年轻指令的 valid；当前 EXE 的分支/JAL/JALR 继续写回。
5. **BHT 2-bit**：00/01 不跳，10/11 跳；taken 加一，not-taken 减一，饱和。
6. **BTB**：index 取 PC 低位，tag 取 PC 高位；预测 taken 时用 target。
7. **ret 的局限**：目标来自 `ra`，同一 PC 对不同调用点有不同目标；RAS 用栈解决。
8. **trap 帧**：x1、x3–x31、sepc、原 sp；x0 不保存；sp 最后恢复。
9. **CSR**：`sstatus.SIE=bit1`，`sie.STIE=bit5`，`stvec` 4 字节对齐，时钟中断 `scause=0x8000000000000005`。
10. **sret**：PC 从 `sepc` 恢复，SIE 从 `SPIE` 恢复，特权级从 `SPP` 恢复。
11. **__switch_to**：只保存 `ra`、`sp`、`s0–s11`；caller-saved 已由 trap 保存。
12. **schedule**：先找最大 counter；全 0 才重置；重置后要再扫一遍；用 `>`。
13. **页分配**：PCB 在页低地址，栈在页高地址；`sp = page + PGSIZE`。
14. **启动栈**：lab6 用 `.bss.stack`，`sp = _sbss`；不要用 `_ekernel + 4 KiB`，会被 `mm_init` 覆盖。
15. **SBI**：`eid->a7`，`fid->a6`，参数 `a0–a5`，返回 `a0=error`、`a1=value`。
16. **启动链**：M-mode OpenSBI → S-mode 内核 `0x80200000` → 设栈/`stvec`/`sie`/时钟 → 开 `sstatus.SIE` → `start_kernel`。
17. **MIDELEG/MEDELEG**：分别委托中断/异常给 S-mode；lab5 依赖 `MIDELEG[5]`（STI）。
18. **无 M 扩展**：乘除法走 `lib/muldi3.S`、`lib/div.S` 的 `__muldi3`/`__udivdi3`/`__umoddi3`；或 trap-and-emulate。
19. **`-march=rv64ia_zicsr_zifencei`**：RV64I + 原子 + CSR + 指令流屏障；没有 M 扩展。
20. **`-mcmodel=medany`**：`la` 用 PC 相对寻址，代码可放在任意 2 GiB 范围。

---

# 三、硬件保底（不确定是否有）

如果 PTA 出现硬件题，最可能是“给端口，补一个小模块”，而不是完整流水线。优先看这三类：

## 3.1 ALU

```verilog
module alu (
    input  [63:0] a,
    input  [63:0] b,
    input  [3:0]  op,
    output reg [63:0] y
);
    wire [31:0] addw = a[31:0] + b[31:0];
    wire [31:0] subw = a[31:0] - b[31:0];
    wire [31:0] sllw = a[31:0] << b[4:0];
    wire [31:0] srlw = a[31:0] >> b[4:0];
    wire [31:0] sraw = $signed(a[31:0]) >>> b[4:0];

    always @(*) begin
        case (op)
            4'd0:  y = a + b;
            4'd1:  y = a - b;
            4'd2:  y = a & b;
            4'd3:  y = a | b;
            4'd4:  y = a ^ b;
            4'd5:  y = {63'b0, ($signed(a) < $signed(b))};
            4'd6:  y = {63'b0, (a < b)};
            4'd7:  y = a << b[5:0];
            4'd8:  y = a >> b[5:0];
            4'd9:  y = $signed(a) >>> b[5:0];
            4'd10: y = {{32{addw[31]}}, addw};
            4'd11: y = {{32{subw[31]}}, subw};
            4'd12: y = {{32{sllw[31]}}, sllw};
            4'd13: y = {32'b0, srlw};
            4'd14: y = {{32{sraw[31]}}, sraw};
            default: y = 64'b0;
        endcase
    end
endmodule
```

## 3.2 Forwarding

```verilog
module forwarding (
    input  [4:0]  rs1, rs2,
    input  [63:0] reg1, reg2,
    input         exe_we,
    input  [4:0]  exe_rd,
    input  [63:0] exe_data,
    input         mem_we,
    input  [4:0]  mem_rd,
    input  [63:0] mem_data,
    input         wb_we,
    input  [4:0]  wb_rd,
    input  [63:0] wb_data,
    output reg [63:0] out1, out2
);
    always @(*) begin
        if (exe_we && exe_rd != 5'd0 && exe_rd == rs1) out1 = exe_data;
        else if (mem_we && mem_rd != 5'd0 && mem_rd == rs1) out1 = mem_data;
        else if (wb_we && wb_rd != 5'd0 && wb_rd == rs1) out1 = wb_data;
        else out1 = reg1;

        if (exe_we && exe_rd != 5'd0 && exe_rd == rs2) out2 = exe_data;
        else if (mem_we && mem_rd != 5'd0 && mem_rd == rs2) out2 = mem_data;
        else if (wb_we && wb_rd != 5'd0 && wb_rd == rs2) out2 = wb_data;
        else out2 = reg2;
    end
endmodule
```

## 3.3 load-use 冲突

```verilog
module hazard (
    input  [4:0] rs1_id, rs2_id,
    input        idexe_memread,
    input  [4:0] idexe_rd,
    output reg   stall
);
    always @(*) begin
        stall = idexe_memread &&
                (idexe_rd != 5'd0) &&
                ((idexe_rd == rs1_id) || (idexe_rd == rs2_id));
    end
endmodule
```

如果还有时间，再看 BHT/BTB 和 flush；完整代码在 `PTA机考复习资料.md` 的硬件章节。硬件题不要花超过 15 分钟复习，软件题才是主战场。

---

# 四、PTA 现场流程

1. 读题：先找函数签名、全局变量、输入输出格式。
2. 写代码：先写主路径，边界留到最后。
3. 编译：先修第一个错误；PTA 只显示前几条。
4. 对样例：逐字符比对输出，注意空格、换行、大小写。
5. WA 时：检查数组边界、`uint64_t` 格式、`rand` 序列、是否多打印。
6. 时间不够：先保证编译通过和主路径，再补边界。

---

# 五、两小时模拟

## 软件题（按 70 分钟）

给 `struct task_struct` 和 `task[]`，要求：

1. 实现 `task_init`，优先级用课程 LCG；
2. 实现 `schedule`，全 0 时重置；
3. 实现 `do_timer`；
4. 说明为什么 `schedule` 要扫两遍。

答案见 1.1。

## 硬件题（如果有，按 30 分钟）

给 `alu` 和 `forwarding` 的端口，要求实现 RV64I ALU 和 EXE/MEM/WB 前递，排除 x0。

答案见 3.1、3.2。

## 检查（按 15 分钟）

- 软件：输出格式、数组边界、`uint64_t`、`rand`、函数题是否带 main。
- 硬件：端口名/位宽、x0、移位量、符号扩展、case default、reset。

---

# 六、最后检查

- 软件题优先保证 `task_init` / `schedule` / `do_timer` / 页分配器 / 指令译码这四类能默写。
- 概念题优先背 CSR 位、trap 帧偏移、`__switch_to` 的 14 个寄存器、`schedule` 两遍扫描。
- 硬件题只保底 ALU、forwarding、load-use；不要为了硬件丢掉软件的时间。
- PTA 上不要输出调试信息；样例通过后再提交。

