# 计算机系统Ⅱ PTA 机考复习资料

> **2026-12-25 更新**：12-25 课堂最终定为 **3 题**：`syscall`（`sys_call_table` 相关）、`schedule（round robin）`、`schedule（lab6 逻辑 / Linux 0.11）`，C 语言，仅软件部分；12-27（周日）10:00–12:00，120 分钟，每题 100 分、5 个测试用例（每个 20 分），代码挖空补全（约 100–150 行，`main` 处理 I/O），有 sample，允许复制题干代码。本文保留原“软件 + 硬件”完整复习版，其中硬件章节仅作课程复习参考，机考不考；机考请优先看 [`PTA机考复习资料-软件优先.md`](PTA机考复习资料-软件优先.md)（已按 12-25 最终三题更新）。
>
> 适用：PTA 在线判题（原版按“软件、硬件各一道，2 小时”整理；2026 机考口径见上方说明）。
> PTA 不提供本地仓库、Docker、QEMU、GDB，也不保证有 `core_struct.vh`、`sbi.h`、`private_kdefs.h`。下面按“题面给接口，自己补实现”写；如果题面给了类型名/宏，以题面为准。

## 0. PTA 答题策略

1. 先看判题方式：函数题只交函数，不要带 `main`；完整程序题按题目给的输入输出格式读写。多打印一行调试信息就可能 WA。
2. 硬件题先确认语言版本。PTA 的 Verilog 判题常见的是 Verilog-2001，不一定支持 `logic`、`always_comb`、`typedef struct`。下面代码尽量用 `reg`、`always @(*)`、`wire` 的可移植写法。
3. 软件题不要依赖课程头文件。用标准库 `stdint.h`、`stdio.h`、`stdlib.h`、`string.h`；需要 `uint64_t` 时用 `unsigned long long` 打印，或 `inttypes.h` 的 `PRIu64`。
4. 先让编译通过，再对样例。PTA 的编译错误通常只给前几条，先修第一个错误。
5. 时间分配：读题 5 分钟，写代码 40–50 分钟，编译/对样例 20 分钟，调试 20 分钟，检查 15 分钟。

---

# 一、硬件题（Verilog）

## 1.1 高频：RV64I ALU

**题面可能给**：

```verilog
module alu (
    input  [63:0] a,
    input  [63:0] b,
    input  [3:0]  op,
    output reg [63:0] y
);
```

`op` 约定：0 ADD，1 SUB，2 AND，3 OR，4 XOR，5 SLT，6 SLTU，7 SLL，8 SRL，9 SRA，10 ADDW，11 SUBW，12 SLLW，13 SRLW，14 SRAW。

**答案**：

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

**易错点**：

- 64 位移位用 `b[5:0]`，W 操作移位用 `b[4:0]`。
- `SLT/SRA/SRAW` 必须用 `$signed`；`SLTU` 用无符号比较。
- `ADDW/SUBW/SLLW/SRAW` 的结果要取低 32 位再符号扩展；`SRLW` 零扩展。
- `1 << n` 在 32 位下可能溢出，写 `64'b1 << n` 或 `1ULL << n`。

---

## 1.2 高频：立即数生成

**题面可能给**：

```verilog
module immgen (
    input  [31:0] inst,
    input  [2:0]  type,  // 0 I, 1 S, 2 B, 3 U, 4 J
    output reg [63:0] imm
);
```

**答案**：

```verilog
module immgen (
    input  [31:0] inst,
    input  [2:0]  type,
    output reg [63:0] imm
);
    always @(*) begin
        case (type)
            3'd0: imm = {{52{inst[31]}}, inst[31:20]};                       // I
            3'd1: imm = {{52{inst[31]}}, inst[31:25], inst[11:7]};           // S
            3'd2: imm = {{52{inst[31]}}, inst[7], inst[30:25], inst[11:8], 1'b0}; // B
            3'd3: imm = {{32{inst[31]}}, inst[31:12], 12'b0};                 // U
            3'd4: imm = {{43{inst[31]}}, inst[31], inst[19:12], inst[20], inst[30:21], 1'b0}; // J
            default: imm = 64'b0;
        endcase
    end
endmodule
```

**检查位宽**：I 是 12 位、S 是 12 位、B 是 13 位（最低位 0）、U 是 32 位（低 12 位 0）、J 是 21 位（最低位 0）。拼出来必须正好 64 位。

---

## 1.3 高频：Forwarding

**题面可能给**：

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
```

**答案**：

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
        if (exe_we && (exe_rd != 5'd0) && (exe_rd == rs1))
            out1 = exe_data;
        else if (mem_we && (mem_rd != 5'd0) && (mem_rd == rs1))
            out1 = mem_data;
        else if (wb_we && (wb_rd != 5'd0) && (wb_rd == rs1))
            out1 = wb_data;
        else
            out1 = reg1;
    end

    always @(*) begin
        if (exe_we && (exe_rd != 5'd0) && (exe_rd == rs2))
            out2 = exe_data;
        else if (mem_we && (mem_rd != 5'd0) && (mem_rd == rs2))
            out2 = mem_data;
        else if (wb_we && (wb_rd != 5'd0) && (wb_rd == rs2))
            out2 = wb_data;
        else
            out2 = reg2;
    end
endmodule
```

**关键点**：

- 优先级 `EXE > MEM > WB`，越靠近 EXE 越新。
- `rd != 0`，x0 永远不参与前递。
- 如果题面把 load 和 ALU 分开，MEM 段前递要按 `wb_sel` 选：load 用 `read_data_MEM`，jal/jalr 用 `pc_4`，其余用 `alu_res`。

---

## 1.4 高频：load-use 冲突检测

**题面可能给**（经典五级流水）：

```verilog
module hazard (
    input  [4:0] rs1_id, rs2_id,
    input        idexe_memread,
    input  [4:0] idexe_rd,
    output reg   stall
);
```

**答案**：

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

**如果是课程 lab2 的“前递到 ID”版本**，stall 还要看 MEM 段的 load 是否已经拿到数据：

```verilog
assign stall = ifid_valid &&
    ( (idexe_valid  && idexe_re_mem  && (idexe_rd  != 0) &&
       ((idexe_rd  == rs1_id) || (idexe_rd  == rs2_id))) ||
      (exemem_valid && exemem_re_mem && !mem_data_ready && (exemem_rd != 0) &&
       ((exemem_rd == rs1_id) || (exemem_rd == rs2_id))) );
```

**答题要点**：

- 经典五级：load 在 EXE、消费者在 ID，停一拍。
- 前递到 ID：load 的数据在 MEM 末尾才回来，消费者可能要多停到 `mem_data_ready`。
- `stall` 要冻结 PC/IF/ID，并往 IDEXE 塞气泡；`flush` 优先于 `stall`。

---

## 1.5 高频：2-bit BHT + BTB

**题面可能给**：

```verilog
module btb_bht #(
    parameter DEPTH = 32,
    parameter INDEX_BEGIN = 2,
    parameter INDEX_LEN = 5
) (
    input             clk,
    input             rst,
    input      [63:0] pc_if,
    output            pred_taken_if,
    output     [63:0] pred_target_if,
    input      [63:0] pc_exe,
    input      [63:0] target_exe,
    input             actual_taken_exe,
    input             update_exe,
    output            mispredict_exe
);
```

**答案**：

```verilog
module btb_bht #(
    parameter DEPTH = 32,
    parameter INDEX_BEGIN = 2,
    parameter INDEX_LEN = 5
) (
    input             clk,
    input             rst,
    input      [63:0] pc_if,
    output            pred_taken_if,
    output     [63:0] pred_target_if,
    input      [63:0] pc_exe,
    input      [63:0] target_exe,
    input             actual_taken_exe,
    input             update_exe,
    output            mispredict_exe
);
    reg [1:0]  state  [0:DEPTH-1];
    reg [63:0] target [0:DEPTH-1];
    reg [63:0] tag    [0:DEPTH-1];
    reg        valid  [0:DEPTH-1];

    wire [INDEX_LEN-1:0] idx_if  = pc_if[INDEX_BEGIN+INDEX_LEN-1:INDEX_BEGIN];
    wire [INDEX_LEN-1:0] idx_exe = pc_exe[INDEX_BEGIN+INDEX_LEN-1:INDEX_BEGIN];
    wire [63:0] tag_if  = pc_if[63:INDEX_BEGIN+INDEX_LEN];
    wire [63:0] tag_exe = pc_exe[63:INDEX_BEGIN+INDEX_LEN];

    wire hit_if  = valid[idx_if]  && (tag[idx_if]  == tag_if);
    wire hit_exe = valid[idx_exe] && (tag[idx_exe] == tag_exe);
    wire pred_if = hit_if && state[idx_if][1];

    assign pred_taken_if  = pred_if;
    assign pred_target_if = pred_if ? target[idx_if] : (pc_if + 64'd4);

    assign mispredict_exe = update_exe &&
        ((actual_taken_exe &&
          !(hit_exe && state[idx_exe][1] && (target[idx_exe] == target_exe))) ||
         (!actual_taken_exe && hit_exe && state[idx_exe][1]));

    integer i;
    always @(posedge clk or posedge rst) begin
        if (rst) begin
            for (i = 0; i < DEPTH; i = i + 1) begin
                state[i]  <= 2'b00;
                target[i] <= 64'b0;
                tag[i]    <= 64'b0;
                valid[i]  <= 1'b0;
            end
        end else if (update_exe) begin
            if (hit_exe) begin
                if (actual_taken_exe) begin
                    if (state[idx_exe] != 2'b11)
                        state[idx_exe] <= state[idx_exe] + 2'b01;
                    target[idx_exe] <= target_exe;
                end else begin
                    if (state[idx_exe] != 2'b00)
                        state[idx_exe] <= state[idx_exe] - 2'b01;
                end
            end else if (actual_taken_exe) begin
                valid[idx_exe]  <= 1'b1;
                tag[idx_exe]    <= tag_exe;
                target[idx_exe] <= target_exe;
                state[idx_exe]  <= 2'b00;
            end
        end
    end
endmodule
```

**关键点**：

- index 取 `pc[6:2]`（DEPTH=32），tag 取 `pc[63:7]`；低 2 位是字节偏移，不进 index。
- 2-bit 状态：`00/01` 预测不跳，`10/11` 预测跳；taken 加一，not-taken 减一，饱和。
- 新表项第一次实际 taken 时分配，初始 `state=00`。如果题面要求首次 taken 就置 `01`，按题面改。
- `mispredict_exe` 要同时判断“跳不跳”和“目标对不对”。
- 如果 PTA 不支持 `reg [63:0] tag [0:DEPTH-1]` 这种二维数组，可以改成 `reg [63:0] tag_mem [0:DEPTH-1]`，语法是一样的；不要用 `logic`。

---

## 1.6 中频：非对齐 load/store

**题面可能给**：

```verilog
module mem_align (
    input      [63:0] addr,
    input      [63:0] store_data,
    input      [2:0]  size,   // 0 byte, 1 half, 2 word, 3 dword
    input             sign,   // 1 符号扩展, 0 零扩展
    input      [63:0] load_data,
    output reg [7:0]  wmask,
    output reg [63:0] wdata,
    output reg [63:0] rdata
);
```

**答案**：

```verilog
module mem_align (
    input      [63:0] addr,
    input      [63:0] store_data,
    input      [2:0]  size,
    input             sign,
    input      [63:0] load_data,
    output reg [7:0]  wmask,
    output reg [63:0] wdata,
    output reg [63:0] rdata
);
    wire [2:0] off = addr[2:0];

    always @(*) begin
        wmask = 8'b0;
        wdata = 64'b0;
        case (size)
            3'd0: begin
                wmask = 8'b00000001 << off;
                wdata[off*8 +: 8] = store_data[7:0];
            end
            3'd1: begin
                wmask = 8'b00000011 << off;
                wdata[off*8 +: 16] = store_data[15:0];
            end
            3'd2: begin
                wmask = 8'b00001111 << off;
                wdata[off*8 +: 32] = store_data[31:0];
            end
            3'd3: begin
                wmask = 8'hFF;
                wdata = store_data;
            end
        endcase
    end

    always @(*) begin
        case (size)
            3'd0: rdata = sign ? {{56{load_data[off*8+7]}},  load_data[off*8 +: 8]}
                               : {56'b0, load_data[off*8 +: 8]};
            3'd1: rdata = sign ? {{48{load_data[off*8+15]}}, load_data[off*8 +: 16]}
                               : {48'b0, load_data[off*8 +: 16]};
            3'd2: rdata = sign ? {{32{load_data[off*8+31]}}, load_data[off*8 +: 32]}
                               : {32'b0, load_data[off*8 +: 32]};
            3'd3: rdata = load_data;
            default: rdata = 64'b0;
        endcase
    end
endmodule
```

**关键点**：

- offset 用 `addr[2:0]`，不是 `addr[1:0]`。
- store 数据要移到对应字节通道，mask 要跟着移。
- `MEM_W` 符号扩展 bit31，`MEM_UW` 零扩展；`MEM_D` 直接整字。
- `8'b1 << 7` 会溢出成 0，这是预期；不要用 32 位中间变量再截断。

---

## 1.7 中频：flush / PC 选择

**题面可能给**：

```verilog
module flush_ctrl (
    input             actual_taken_exe,
    input             pred_taken_exe,
    input      [63:0] pc_exe,
    input      [63:0] target_exe,
    input      [63:0] pred_target_exe,
    output reg        flush,
    output reg [63:0] pc_next
);
```

**答案**：

```verilog
module flush_ctrl (
    input             actual_taken_exe,
    input             pred_taken_exe,
    input      [63:0] pc_exe,
    input      [63:0] target_exe,
    input      [63:0] pred_target_exe,
    output reg        flush,
    output reg [63:0] pc_next
);
    always @(*) begin
        flush = (actual_taken_exe != pred_taken_exe) ||
                (actual_taken_exe && (target_exe != pred_target_exe));
        pc_next = actual_taken_exe ? target_exe : (pc_exe + 64'd4);
    end
endmodule
```

**关键点**：

- 预测 taken 但实际 not-taken：flush，PC 回 `pc_exe+4`。
- 预测 not-taken 但实际 taken：flush，PC 去 `target_exe`。
- 预测 taken、实际也 taken，但目标不同：也要 flush。
- flush 只清除年轻指令的 valid；当前 EXE 的分支本身要继续写回。

---

## 1.8 硬件题检查清单

- 端口名、位宽、方向是否和题面完全一致。
- 是否用了题面不支持的 SystemVerilog 语法（`logic`、`always_comb`、`typedef`、`package`）。
- `x0` 是否排除。
- 移位量位宽是否正确：64 位 `[5:0]`，W 操作 `[4:0]`。
- 符号扩展/零扩展是否选对。
- 组合逻辑是否覆盖 `default`，避免 latch。
- 时序逻辑是否有 `reset`，PTA testbench 可能一开始就给复位。
- 数组是否初始化；没有复位时可以用 `initial` 初始化（PTA 仿真通常允许）。

---

# 二、软件题（C）

## 2.1 高频：线程调度模拟

**题面可能给**：`struct task_struct`、`NR_TASKS`、`PRIORITY_MIN/MAX`，要求实现 `task_init`、`do_timer`、`schedule`，按优先级调度并输出 `SET` / `switch to`。

**注意**：如果题面要求复现课程 lab6 的优先级序列，不能用 libc 的 `rand()`，要用课程 `rand.c` 的 LCG：

```c
static uint64_t seed;
void srand(unsigned s) { seed = s - 1; }
int rand(void) {
    seed = 6364136223846793005ULL * seed + 1;
    return (int)(seed >> 33);
}
```

**答案（完整可编译版本）**：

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

**关键点**：

- `srand` 只调一次；每个线程的 priority 范围是 `[PRIORITY_MIN, PRIORITY_MAX]`。
- `schedule` 第一遍找最大 counter；全是 0 才重置，重置后必须再扫一遍。
- 用 `>` 不用 `>=`，否则同优先级会选到后一个。
- `current` 在切换前更新；真实 lab6 里是 `current = next; __switch_to(prev, next);`。
- 如果题面只要求补函数，把 `main` 删掉，保留 `struct`/全局变量/函数即可。

---

## 2.2 高频：页分配器

**题面可能给**：一块模拟物理内存 `char mem[PHY_SIZE]`，要求实现 `mm_init`、`alloc_page`、`free_pages`。页大小 4 KiB。

**答案**：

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

**关键点**：

- `free_pages` 先向下对齐，把页头当 `next` 指针；`memset(0xfa)` 是为了暴露出“用了已释放页”的 bug。
- `alloc_page` 弹链表头；空链表要返回 `NULL`，不要直接解引用。
- `mm_init` 的起点要对齐到页；终点不要越界。
- 如果题面给的是 `extern char _ekernel[]` 和 `PHY_END`，把 `start` 改成 `align_up((uintptr_t)_ekernel)`，`end` 改成 `PHY_END`。

---

## 2.3 高频：RISC-V 指令译码 / 立即数

**题面可能给**：输入一条 32 位指令，输出 opcode、rd、funct3、rs1、rs2、funct7、imm。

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

**关键点**：

- `inst` 用 `uint32_t`，右移是逻辑右移；不要用有符号 `int` 右移。
- B/J 立即数的位拼接容易错，先按位画出来再拼。
- `sign_extend` 的 `bits=32` 要特判，否则 `1u << 32` 是未定义行为。
- 如果题面只要某一个立即数，别把五个都打印，按输出格式来。

---

## 2.4 中频：trap 帧保存/恢复模拟

**题面可能给**：32 个通用寄存器、`sepc`、`sp`，要求按 256 字节 trap 帧保存/恢复。

**答案（C 模拟）**：

```c
#include <stdint.h>
#include <string.h>

struct trap_frame {
    uint64_t ra;    // 0
    uint64_t gp;    // 8
    uint64_t tp;    // 16
    uint64_t t0;    // 24
    uint64_t t1;    // 32
    uint64_t t2;    // 40
    uint64_t s0;    // 48
    uint64_t s1;    // 56
    uint64_t a0;    // 64
    uint64_t a1;    // 72
    uint64_t a2;    // 80
    uint64_t a3;    // 88
    uint64_t a4;    // 96
    uint64_t a5;    // 104
    uint64_t a6;    // 112
    uint64_t a7;    // 120
    uint64_t s2;    // 128
    uint64_t s3;    // 136
    uint64_t s4;    // 144
    uint64_t s5;    // 152
    uint64_t s6;    // 160
    uint64_t s7;    // 168
    uint64_t s8;    // 176
    uint64_t s9;    // 184
    uint64_t s10;   // 192
    uint64_t s11;   // 200
    uint64_t t3;    // 208
    uint64_t t4;    // 216
    uint64_t t5;    // 224
    uint64_t t6;    // 232
    uint64_t sepc;  // 240
    uint64_t sp;    // 248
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

**关键点**：

- x0 不保存；x2 是原 sp，存 248；`sepc` 存 240。
- `sp` 最后恢复，因为前面都用 `sp` 做基址。
- 如果题面要求“异常返回后跳过指令”，在 handler 里把 `sepc += 4`，不要改错保存槽。

---

## 2.5 中频：简化 printk

**题面可能给**：不调用 `printf`，实现 `printk` 支持 `%d`、`%u`、`%x`、`%s`、`%c`、`%%`，输出到 `putchar`。

**答案**：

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
            case 'u':
                print_unsigned(va_arg(ap, unsigned long long), 10, 0);
                break;
            case 'x':
                print_unsigned(va_arg(ap, unsigned long long), 16, 0);
                break;
            case 'X':
                print_unsigned(va_arg(ap, unsigned long long), 16, 1);
                break;
            case 's': {
                const char *s = va_arg(ap, const char *);
                while (*s) putchar(*s++);
                break;
            }
            case 'c':
                putchar((char)va_arg(ap, int));
                break;
            case '%':
                putchar('%');
                break;
            default:
                putchar('%');
                putchar(*p);
                break;
        }
    }

    va_end(ap);
}
```

**关键点**：

- `va_arg` 的类型要和调用方一致；如果题面用 `int`，就不要取 `long long`。
- `-v` 对 `LLONG_MIN` 会溢出，严格实现要先转无符号再取负；PTA 一般不会考这个边界。
- 不要用递归；缓冲区开 64 位足够。

---

## 2.6 软件题检查清单

- 是否多打印了调试信息；PTA 对输出格式很严格。
- `uint64_t` 是否用 `%llu` 或 `PRIu64`；不要用 `%d`。
- 数组/指针是否越界；`NR_TASKS` 和循环边界是否一致。
- `malloc` 是否判空；`free_pages` 是否对齐。
- `rand` 是否和题面要求的序列一致；lab6 用课程 LCG，不是 libc `rand`。
- 函数题是否误带 `main`；完整程序题是否漏了 `return 0`。
- 是否用了 C99/C11 的 `for (int i=...)`；PTA 一般支持，若报错改成先声明 `int i`。

---

# 三、概念速查

1. **六级流水线**：IF1 发取指，IF2 收指令，ID 译码/读寄存器，EXE 计算/解析分支/发访存，MEM 完成访存，WB 写回/提交。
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

---

# 四、两小时模拟

## 硬件题（50 分）

给 `alu` 和 `forwarding` 的端口，要求：

1. 实现 RV64I 的 15 种 ALU 操作；
2. 实现 EXE/MEM/WB 前递，排除 x0；
3. 说明为什么 MEM 段前递要区分 load 和 ALU。

答案见 1.1、1.3。

## 软件题（50 分）

给 `struct task_struct` 和 `task[]`，要求：

1. 实现 `task_init`，优先级用课程 LCG；
2. 实现 `schedule`，全 0 时重置；
3. 实现 `do_timer`；
4. 说明为什么 `schedule` 要扫两遍。

答案见 2.1。

## 时间分配

- 0–5 min：读题，标出端口/结构体/输出格式。
- 5–45 min：写代码，先完成主路径。
- 45–65 min：编译，对样例。
- 65–90 min：修第一个错误，不要同时改三处。
- 90–110 min：补文字说明，检查边界。
- 110–120 min：从头对照端口、位宽、输出格式。

---

# 五、最后检查

- 硬件：端口名/位宽是否一致；是否误用 SystemVerilog；x0 是否排除；移位量位宽；符号扩展；case 是否有 default；时序是否有 reset。
- 软件：是否多打印；`uint64_t` 格式；数组边界；`rand` 序列；函数题是否带 main；输出是否和样例逐字符一致。
- 时间不够时，先保证编译通过和主路径正确，再补边界和注释。PTA 按测试点给分，不要在一个小边界上卡死。

