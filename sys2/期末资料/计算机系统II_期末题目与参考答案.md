
<div class="cover">
<div class="cover-kicker">浙江大学 · 计算机系统 II</div>
<h1 class="cover-title">期末题目与参考答案</h1>
<div class="cover-sub">计算机组成 · 操作系统</div>
<div class="cover-meta">
<p>整理日期：2026-12-10</p>
<p>范围：Chapter 2 历年题、Pipelined CPU Assignment、24-25 / 25-26 期末回忆题（硬件 + 操作系统）</p>
<p>说明：参考答案由本仓库整理，不是官方答案；与老师复习课、教材冲突时以老师和教材为准。</p>
</div>
</div>



<div class="toc">
<h2>目录</h2>
<ol>
<li>第一部分　计算机组成
  <ol>
  <li>Chapter 2 历年题（含参考答案）</li>
  <li>Pipelined CPU Assignment（含参考答案）</li>
  </ol>
</li>
<li>第二部分　历年卷硬件补充（24-25、25-26 硬件题）</li>
<li>第三部分　操作系统
  <ol>
  <li>选择题（24-25）</li>
  <li>填空题 / 简答题（25-26）</li>
  <li>信号量（24-25、25-26）</li>
  <li>fork / execve / ELF / 上下文切换</li>
  <li>调度（25-26）</li>
  </ol>
</li>
<li>附录　公式与约定速查</li>
</ol>
</div>


<div class="part">

# 第一部分　计算机组成

</div>

## Chapter 2 历年题（含参考答案）

> 来源：`chapter2历年题.pdf`、`chapter2历年题答案.pdf`（原始 PDF 保留在目录中）。
>
> 整理日期：2026-12-10。
>
> 说明：
>
> - 题干按 PDF 还原；“机器码填指令”一题的原截图缺少题干，本文按答案页补全表格并标注。
>
> - 参考答案来自 `chapter2历年题答案.pdf`，整理时补了必要的解释；**不是官方答案**，与课堂口径冲突时以课堂为准。

## 判断题

1. In order to use the saved registers (`s0`–`s11`) in a function, we must store their values before using them and restore their values before returning.
2. `jalr` is a shorthand expression for a `jal` that jumps to the specified label and does not store a return address anywhere.
3. Assuming no compiler or operating system protections, it is possible to have the code jump to data stored at `0(a0)` (offset 0 from the value in register `a0`) and execute instructions from there.
4. In the multiplication and division extension of RISC-V, the division instruction ensures that an exception will not be thrown even if the divisor is zero.
5. Each instruction in the RISC-V instruction set has two operating modes, 32-bit and 64-bit, corresponding to the processor's bit width.

## 选择题

1. `memory access` 的寻址方式是什么？

   A. PC 相对寻址　B. 基址寻址　C. 寄存器寻址　D. 立即数寻址

2. RISC-V 指令 `beq s0, s1, L1` 的寻址方式是什么？

   A. PC 相对寻址　B. 基址寻址　C. 寄存器寻址　D. 立即数寻址

## 填空题

### 3. 小端读取

| 地址 | 内容 |
|---|---|
| 0X1010 | 78 |
| 0X1011 | 56 |
| 0X1012 | 34 |
| 0X1013 | 12 |
| 0X1014 | 00 |

执行指令 `lw x3, 16(x5)`，`x5 = 0x1000`，采用小端寻址，求 `x3` 存放的值。

### 4. 机器码与汇编互填

> 原截图在此处缺少题干，以下表格与答案据答案页还原；空白的 `inst` / `machine code` 两列即题目要求填写的内容。

| Address (Hex) | inst | machine code |
|---|---|---|
| 200010 | | 0x01498933 |
| 200014 | | 0x05c0006f |
| … | | |
| 20001c | | 0xffde1ae3 |
| … | | |
| 200070 | L1: | |

## 汇编代码题

### 5. 补充函数调用

```c
long long f(int a, int b, int c, int d) {
    return g(g(a, b), g(c, d));
}
```

`g` 函数汇编：

```asm
g:
    add a0, a0, a1
    jal x0, 0(ra)
```

汇编片段，`f` 函数地址为 `0x12340010`：

```asm
0x00000000:
main:
    addi a0, x0, 1
    addi a1, x0, 2
    addi a2, x0, 3
    addi a3, x0, 4
    # --- 此处补充 f 函数的调用 ---
```

### 6. C 转汇编

```c
// 转为汇编代码
void main(char *s, int *n) {
    char c, ch;
    c = '3';
    ch = '5';
    *n = replace(s, c, ch);
}

int replace(char *u, char c, char ch) {
    int i = 0;
    while (u[i] != 0) {
        if (u[i] == c) {
            u[i] = ch;
            break;
        }
        i++;
    }
    return i;
}
```

---

## 参考答案



### 判断题 1–5


1. **正确。** `s0`–`s11` 是被调用者保存寄存器（callee-saved），函数使用前保存原值，返回前恢复。
2. **错误。** `jalr` 同样会把 `pc+4` 写入 `rd`；`jal` 用 PC 相对偏移，`jalr` 用寄存器 + 立即数间接跳转。`jalr x0, 0(ra)` 只是把 `rd` 设为 `x0`，所以不保存返回地址，但 `jalr` 本身不是 `jal` 的简写。
3. **正确。** 没有编译器 / OS 保护时，PC 可以指向数据段，CPU 会把那里的字节当作指令执行。
4. **正确。** RISC-V 的除零不会触发异常，而是返回约定的结果（被除数为正得全 1，为负得 1，0/0 得全 1）；是否使用该结果由软件决定。
5. **错误。** RISC-V 指令编码长度由 ISA 决定（基础指令 32 位，另有压缩指令 16 位），处理器可以运行在 RV32 / RV64 模式，但不是“每条指令自带 32 位和 64 位两种模式”。





### 选择题 1–2


1. **答案：B（基址寻址）。** load/store 指令形如 `lw rd, imm(rs1)`，有效地址 $=rs1+imm$，属于基址寻址。
2. **答案：A（PC 相对寻址）。** 分支目标地址由当前 PC 加上 B 型立即数（左移 1 位）得到。





### 填空题 3：小端读取


有效地址：

$$0x1000+16=0x1010$$

`lw` 读 4 字节：地址 `0x1010`、`0x1011`、`0x1012`、`0x1013`。小端模式下低地址放低字节：

- `0x1010 = 0x78`
- `0x1011 = 0x56`
- `0x1012 = 0x34`
- `0x1013 = 0x12`

拼接 32 位：

$$\boxed{x3=0x12345678}$$





### 填空题 4：机器码与汇编互填


| Address (Hex) | inst | machine code |
|---|---|---|
| 200010 | `loop: add x18, x19, x20` | 0x01498933 |
| 200014 | `jal x0, L1` | 0x05c0006f |
| … | | |
| 20001c | `bne x28, x29, -12` | 0xffde1ae3 |
| … | | |
| 200070 | `L1:` | |

**0x01498933 的解码：**

```text
0000 0001 0100 1001 1000 1001 0011 0011
0000000 | 10100 | 10011 | 000 | 10010 | 0110011
funct7    rs2     rs1     funct3  rd      opcode
```

`opcode=0110011` 为 R 型，`funct3=000`、`funct7=0000000` 为 `add`；`rs2=10100` 是 `x20`，`rs1=10011` 是 `x19`，`rd=10010` 是 `x18`，所以是 `add x18, x19, x20`。

**0x05c0006f 的解码：**

```text
0000 0101 1100 0000 0000 0000 0110 1111
0 | 0000101110 | 0 | 00000000 | 00000 | 1101111
imm[20] imm[10:1] imm[11] imm[19:12] rd    opcode
```

`opcode=1101111` 为 J 型；立即数最低位固定为 0，拼接得 `imm=0x5c=92`。当前 PC 为 `0x200014`：

$$0x200014+0x5c=0x200070$$

所以是 `jal x0, 0x5c`，目标正好是 `L1`。

**0xffde1ae3 的解码：**

```text
1111 1111 1101 1110 0001 1010 1110 0011
1 | 111111 | 11101 | 11100 | 001 | 1010 | 1 | 1100011
imm[12] imm[10:5] rs2  rs1  funct3 imm[4:1] imm[11] opcode
```

`opcode=1100011` 为 B 型；`funct3=001` 为 `bne`；`rs1=11100` 是 `x28`，`rs2=11101` 是 `x29`。立即数最高位为 1，说明是负数，取反加一后绝对值为 12：

$$\boxed{imm=-12}$$

所以是 `bne x28, x29, -12`。





### 汇编题 5：补充函数调用


`f` 的地址是 `0x12340010`，需要把它装入寄存器再 `jalr`。`0x12340010 = 0x12340 << 12 + 0x10`：

```asm
    lui  t0, 0x12340      # t0 = 0x12340000
    jalr ra, 0x10(t0)     # pc = 0x12340010，ra = pc+4，跳转到 f
```

也可以写成两条 `auipc` / `addi` 或一条 `lui` + `jalr`，只要目标地址正确即可。





### 汇编题 6：C 转汇编


下面按 `a0 = s`、`a1 = n`、`x1 = ra`、`x8 = s0` 的约定给出一种参考实现。

```asm
main:
    addi sp, sp, -16        # 分配 16 字节栈空间
    sd   x1, 8(sp)          # 保存 ra
    sd   x8, 0(sp)          # 保存 s0（x8）原值

    add  x8, a1, x0         # x8 = n，把 n 指针保存到 s0

    addi x11, x0, 51        # x11 = 51，字符 '3' 的 ASCII 码
    addi x12, x0, 53        # x12 = 53，字符 '5' 的 ASCII 码

    jal  x1, replace        # 调用 replace(s, '3', '5')
    sw   x10, 0(x8)         # *n = 返回值

    ld   x8, 0(sp)          # 恢复 s0
    ld   x1, 8(sp)          # 恢复 ra
    addi sp, sp, 16         # 释放栈空间
    jalr x0, 0(x1)          # 返回

replace:
    addi x5, x0, 0          # i = 0

loop:
    add  x6, a0, x5         # x6 = u + i，计算 u[i] 的地址
    lbu  x7, 0(x6)          # x7 = u[i]（零扩展）

    beq  x7, x0, done       # u[i] == '\0'，结束
    bne  x7, x11, next      # u[i] != c，跳到 next

    sb   x12, 0(x6)         # u[i] = ch
    jal  x0, done           # break

next:
    addi x5, x5, 1          # i++
    jal  x0, loop

done:
    add  a0, x5, x0         # 返回值 = i
    jalr x0, 0(x1)          # 返回调用者
```

说明：

- `c`、`ch` 是 `char`，用 `addi` 把 `'3'`、`'5'` 的 ASCII 码装入寄存器；比较和存储都用字节指令 `lbu` / `sb`。
- `replace` 的第一个参数是 `u`（`a0`），第二、三个参数分别是 `c`（`a1`）和 `ch`（`a2`）。上面的参考代码在调用前把 `c`、`ch` 放在 `x11`、`x12`，进入 `replace` 后直接使用这两个寄存器；若按标准调用约定，应在 `replace` 开头把 `a1`、`a2` 移到 `x11`、`x12`，或全程使用 `a1`、`a2`。
- `main` 的返回类型是 `void`，但汇编仍按函数返回处理：恢复 `ra` 后用 `jalr x0, 0(x1)` 返回。

<div class="part">

# Pipelined CPU Assignment

</div>

> 来源：原 `sys2/计算机组合作业/下载*.png`（18 张连续截图，原始图片已按用户要求删除）。
>
> 整理日期：2026-10-23；2026-12-10 补入参考答案并重建 Markdown。
>
> 说明：题干按截图逐题还原，英文拼写与措辞保持原样；换行位置按阅读需要调整。
>
> 还原注记：第 6.4 题在较早的截图中写作 `load 35%`，后续截图写作 `load 25%`。按后续版本及四项占比合计为 100%（52% + 25% + 11% + 12%）判断，正文采用 `load 25%`。

## 1

Problems in this exercise assume that individual stages of the datapath have the following latencies:

| IF | ID | EX | MEM | WB |
|---:|---:|---:|---:|---:|
| 250 ps | 350 ps | 150 ps | 300 ps | 200 ps |

Also, assume that instructions executed by the processor are broken down as follows:

| ALU/Logic | Jump/Branch | Load | Store |
|---:|---:|---:|---:|
| 45% | 20% | 20% | 15% |

1.1 What is the clock cycle time in a pipelined and non-pipelined processor?

1.2 What is the total latency of an `ld` instruction in a pipelined and non-pipelined processor?

1.3 If we can split one stage of the pipelined datapath into two new stages, each with half the latency of the original stage, which stage would you split and what is the new clock cycle time of the processor?

1.4 Assuming there are no stalls or hazards, what is the utilization of the data memory?

1.5 Assuming there are no stalls or hazards, what is the utilization of the write-register port of the "Registers" unit?

## 2

What is the minimum number of cycles needed to completely execute $n$ instructions on a CPU with a $k$-stage pipeline?

## 3

Assume that `x11` is initialized to 11 and `x12` is initialized to 22. Suppose you executed the code below on a version of the 5-stage pipeline that does not handle data hazards (i.e., the programmer is responsible for addressing data hazards by inserting NOP instructions where necessary). What would the final values of registers `x13` and `x14` be?

```asm
addi x11, x12, 5
add  x13, x11, x12
addi x14, x11, 15
```

## 4

Assume that `x11` is initialized to 11 and `x12` is initialized to 22. Suppose you executed the code below on a version of the pipeline that does not handle data hazards (i.e., the programmer is responsible for addressing data hazards by inserting NOP instructions where necessary). What would the final values of register `x15` be? Assume the register file is written at the beginning of the cycle and read at the end of a cycle. Therefore, an ID stage will return the results of a WB stage occurring during the same cycle.

```asm
addi x11, x12, 5
add  x13, x11, x12
addi x14, x11, 15
add  x15, x11, x11
```

## 5

Add NOP instructions to the code below so that it will run correctly on a pipeline that does not handle data hazards.

```asm
addi x11, x12, 5
add  x13, x11, x12
addi x14, x11, 15
add  x15, x13, x12
```

## 6

Consider the fragment of RISC-V assembly below. Suppose we modify the pipeline so that it has only one memory (that handles both instructions and data). In this case, there will be a structural hazard every time a program needs to fetch an instruction during the same cycle in which another instruction accesses data.

```asm
sd   x29, 12(x16)
ld   x29, 8(x16)
sub  x17, x15, x14
beqz x17, label
add  x15, x11, x14
sub  x15, x30, x14
```

6.1 Draw a pipeline diagram to show where the code above will stall.

6.2 In general, is it possible to reduce the number of stalls resulting from this structural hazard by reordering code?

6.3 Must this structural hazard be handled in hardware? We have seen that data hazards can be eliminated by adding NOPs to the code. Can you do the same with this structural hazard? If so, explain how. If not, explain why not.

6.4 Approximately how many stalls would you expect this structural hazard to generate in a typical program? (Assume ALU/Logic 52%, load 25%, store 11%, branch 12%.)

## 7

Consider the following loop.

```asm
LOOP: ld    x10, 0(x13)
      ld    x11, 8(x13)
      add   x12, x10, x11
      subi  x13, x13, 16
      bnez  x12, LOOP
```

Assume that perfect branch prediction is used (no stalls due to control hazards), that there are no delay slots, that the pipeline has full forwarding support, and that branches are resolved in the EX (as opposed to the ID) stage.

7.1 Show a pipeline execution diagram for the first two iterations of this loop.

7.2 Mark pipeline stages that do not perform useful work. How often while the pipeline is full do we have a cycle in which all five pipeline stages are doing useful work? (Begin with the cycle during which the `subi` is in the IF stage. End with the cycle during which the `bnez` is in the IF stage.)

## 8

Problems in this exercise refer to the following sequence of instructions, and assume that it is executed on a five-stage pipelined datapath:

```asm
add x15, x12, x11
ld  x13, 4(x15)
ld  x12, 0(x2)
or  x13, x15, x13
sd  x13, 0(x15)
```

8.1 If there is no forwarding or hazard detection, insert NOPs to ensure correct execution.

8.2 Now, change and/or rearrange the code to minimize the number of NOPs needed. You can assume register `x17` can be used to hold temporary values in your modified code.

8.3 If the processor has forwarding, but we forgot to implement the hazard detection unit, what happens when the original code executes?

8.4 If there is forwarding, for the first seven cycles during the execution of this code, specify which signals are asserted in each cycle by hazard detection and forwarding units.

8.5 If there is no forwarding, what new input and output signals do we need for the hazard detection unit in Figure 4.59? Using this instruction sequence as an example, explain why each signal is needed.

8.6 For the new hazard detection unit from 8.5, specify which output signals it asserts in each of the first five cycles during the execution of this code.

## 9

The importance of having a good branch predictor depends on how often conditional branches are executed. Together with branch predictor accuracy, this will determine how much time is spent stalling due to mispredicted branches. In this exercise, assume that the breakdown of dynamic instructions into various instruction categories is as follows:

| R-type | beqz/bnez | jal | ld | sd |
|---:|---:|---:|---:|---:|
| 40% | 25% | 5% | 25% | 5% |

Also, assume the following branch predictor accuracies:

| Always-Taken | Always-Not-Taken | 2-Bit |
|---:|---:|---:|
| 45% | 55% | 85% |

9.1 Stall cycles due to mispredicted branches increase the CPI. What is the extra CPI due to mispredicted branches with the always-taken predictor? Assume that branch outcomes are determined in the ID stage and applied in the EX stage, that there are no data hazards, and that no delay slots are used.

9.2 Repeat 9.1 for the "always-not-taken" predictor.

9.3 Repeat 9.1 for the 2-bit predictor.

9.4 With the 2-bit predictor, what speedup would be achieved if we could convert half of the branch instructions to some ALU instruction? Assume that correctly and incorrectly predicted instructions have the same chance of being replaced.

9.5 With the 2-bit predictor, what speedup would be achieved if we could convert half of the branch instructions in a way that replaced each branch instruction with two ALU instructions? Assume that correctly and incorrectly predicted instructions have the same chance of being replaced.

9.6 Some branch instructions are much more predictable than others. If we know that 80% of all executed branch instructions are easy-to-predict loop-back branches that are always predicted correctly, what is the accuracy of the 2-bit predictor on the remaining 20% of the branch instructions?

---

## 参考答案

> 约定：五级流水线为 IF → ID → EX → MEM → WB；理想 CPI 取 1；分支在 EX 阶段生效时误预测惩罚取 2 个周期。第 6.4 题按 `load 25%` 计算。Q8 的“有转发”按包含 store-data 转发通路的标准五级数据通路理解；若课程图中没有该通路，见第 8.3 题备注。



### 第 1 题：流水线时钟、延迟与部件利用率


**1.1** 流水线时钟周期取最长一级：

$$T_{pipe}=\max(250,350,150,300,200)=350\ \text{ps}$$

非流水线时钟周期为各级延迟之和：

$$T_{non-pipe}=250+350+150+300+200=1250\ \text{ps}$$

**1.2** `ld` 在流水线中经过 5 级：

$$T_{pipe}=5\times350=1750\ \text{ps}$$

非流水线中：

$$T_{non-pipe}=1250\ \text{ps}$$

所以流水线提高了吞吐率，但单条 `ld` 的延迟反而更大。

**1.3** 应拆分 ID 级。ID 原为 350 ps，拆成两个 175 ps 的新级后，最长级变为 MEM 的 300 ps：

$$T_{new}=\max(250,175,175,150,300,200)=300\ \text{ps}$$

拆分其他级不能把最长的 350 ps 降下来。

**1.4** 数据存储器只被 load 和 store 使用：

$$U_{data,pipe}=20\%+15\%=35\%$$

若也问非流水线：一个周期 1250 ps 中，数据存储器只在 load/store 的 MEM 段工作 300 ps：

$$U_{data,non-pipe}=35\%\times\frac{300}{1250}=8.4\%$$

**1.5** 按经典分类，Jump/Branch 不写寄存器，写寄存器端口被 ALU 和 load 使用：

$$U_{write,pipe}=45\%+20\%=65\%$$

非流水线：

$$U_{write,non-pipe}=65\%\times\frac{200}{1250}=10.4\%$$

若把 `jal` 单独计入写寄存器指令，需要把 `jal` 的比例加到 65% 中；题面没有拆分 Jump/Branch，故这里采用经典 MIPS 分类。





### 第 2 题：n 条指令的流水线周期数


第一条指令需要 $k$ 个周期填满流水线，之后每条指令再用 1 个周期：

$$N=k+(n-1)=n+k-1$$

因此最少需要 $n+k-1$ 个周期（$n\ge1$）。





### 第 3 题：无冲突检测时的 x13、x14


指令时序：

- `addi x11, x12, 5` 在第 5 周期写回 `x11`；
- `add x13, x11, x12` 在第 3 周期读 `x11`，读到旧值 11；
- `addi x14, x11, 15` 在第 4 周期读 `x11`，仍读到旧值 11。

所以：

$$x13=11+22=33$$

$$x14=11+15=26$$

最终：

$$\boxed{x13=33,\quad x14=26}$$

此时 `x11` 最终会变成 27，但两条后续指令没有读到它。





### 第 4 题：写口在前、读口在后时的 x15


`add x15, x11, x11` 在第 5 周期进入 ID。与此同时，第一条 `addi x11, x12, 5` 正好在第 5 周期进入 WB。题面规定寄存器文件在周期开始写、周期结束读，因此 ID 能读到同一周期 WB 写入的新值：

$$x11=22+5=27$$

于是：

$$x15=x11+x11=27+27=54$$

$$\boxed{x15=54}$$





### 第 5 题：插入 NOP


采用“写口在前半周期、读口在后半周期”，相隔两条指令时，消费者的 ID 可与生产者的 WB 同周期，因此每组真依赖之间需要 2 个 NOP；`addi x14, ...` 与 `add x15, ...` 之间只需处理 `add x13` 到 `add x15` 的依赖。

```asm
addi x11, x12, 5
nop
nop
add  x13, x11, x12
addi x14, x11, 15
nop
add  x15, x13, x12
```

共需要 3 个 NOP。





### 第 6 题：单存储器结构冲突


**6.1** 数据访问优先，发生冲突时阻塞取指。前两条指令 `sd`、`ld` 的 MEM 段分别在第 4、5 周期访问数据存储器，因此第 4、5 周期都不能同时取 I4，取指被阻塞两次。

| 周期 | IF | ID | EX | MEM | WB |
|---:|---|---|---|---|---|
| 1 | I1 sd | — | — | — | — |
| 2 | I2 ld | I1 | — | — | — |
| 3 | I3 sub | I2 | I1 | — | — |
| 4 | I4（阻塞） | I3 | I2 | I1 | — |
| 5 | I4（阻塞） | — | I3 | I2 | I1 |
| 6 | I4 | — | — | I3 | I2 |
| 7 | I5 | I4 | — | — | I3 |
| 8 | I6 | I5 | I4 | — | — |
| 9 | — | I6 | I5 | I4 | — |
| 10 | — | — | I6 | I5 | I4 |
| 11 | — | — | — | I6 | I5 |
| 12 | — | — | — | — | I6 |

表中第 4、5 周期是两次结构冲突造成的取指停顿；I4 直到第 6 周期才成功取指，之后流水线重新填充。总执行时间由无冲突时的 10 个周期变为 12 个周期。

**6.2** 一般不能靠重排消除。只要程序还在每个周期取指，任何一条 load/store 的 MEM 数据访问都会与同周期的取指竞争同一个存储器。重排最多改变“哪一条指令被挡住”，不能改变每条数据访问都需要占用一个存储器周期的本质。

**6.3** 必须由硬件处理。插入 NOP 不能解决问题，因为 NOP 本身也要取指，仍然要占用统一存储器；NOP 只会增加指令数，不会消除数据访问与取指之间的资源冲突。可行办法是硬件仲裁并阻塞取指，或改用分离的指令/数据存储器、增加 cache/双端口等。

**6.4** 需要访问数据存储器的指令比例为：

$$25\%\ (\text{load})+11\%\ (\text{store})=36\%$$

每条这样的指令大约造成 1 个取指停顿，因此：

$$\Delta CPI\approx0.36$$

即平均每 100 条指令约 36 个停顿周期，大约每 2.78 条指令停顿一次。





### 第 7 题：循环流水线图与有用工作


**7.1** 第二轮 `ld x11` 与 `add x12` 之间存在 load-use 冒险。虽然有转发，但 load 数据在 MEM 末才可用，`add` 需要停顿 1 个周期。记第一轮为 I1–I5，第二轮为 I1′–I5′，时序如下：

| 周期 | IF | ID | EX | MEM | WB |
|---:|---|---|---|---|---|
| 1 | I1 ld x10 | — | — | — | — |
| 2 | I2 ld x11 | I1 | — | — | — |
| 3 | I3 add | I2 | I1 | — | — |
| 4 | I4 subi | I3（停顿） | I2 | I1 | — |
| 5 | I4（保持） | I3（保持） | 气泡 | I2 | I1 |
| 6 | I5 bnez | I4 | I3 | — | I2 |
| 7 | I1′ | I5 | I4 | I3 | — |
| 8 | I2′ | I1′ | I5 | I4 | I3 |
| 9 | I3′ | I2′ | I1′ | I5 | I4 |
| 10 | I4′ | I3′（停顿） | I2′ | I1′ | I5 |
| 11 | I4′（保持） | I3′（保持） | 气泡 | I2′ | I1′ |
| 12 | I5′ | I4′ | I3′ | — | I2′ |
| 13 | I1″ | I5′ | I4′ | I3′ | — |
| 14 | I2″ | I1″ | I5′ | I4′ | I3′ |
| 15 | I3″ | I2″ | I1″ | I5′ | I4′ |
| 16 | I4″ | I3″ | I2″ | I1″ | I5′ |

每轮 5 条指令实际需要 6 个周期：

$$CPI_{loop}=\frac{6}{5}=1.2$$

**7.2** 不做有用工作的阶段包括：

- 第 4、10 周期：`add` 在 ID 停顿；
- 第 5、11 周期：`subi` 在 IF 保持，ID 继续保持，EX 为气泡；
- `add` 的 MEM 段：第 7、13 周期；
- `subi` 的 MEM 段：第 8、14 周期；
- `bnez` 的 MEM 段：第 9、15 周期；
- `bnez` 的 WB 段：第 10、16 周期。

因此，虽然某些周期五个流水级都有指令占用，但总有一级或少一级没有做实际有用工作；五级全部做有用工作的周期数为 0，频率为 0。

> 若采用“连 load-use 也不需要停顿”的简化模型，则每轮 5 个周期中会有 1 个周期五级全部有用，即 20%；但标准五级流水线通常需要这 1 个 load-use 停顿。





### 第 8 题：冒险检测与转发


**8.1** 无转发、无冒险检测时，每条真依赖之间需要 2 个 NOP。关键依赖链为：

```text
add x15 → ld x13 → or x13 → sd x13
```

其中 `ld x12` 可作为中间的一条独立指令，因此一种正确写法是：

```asm
add  x15, x12, x11
nop
nop
ld   x13, 4(x15)
ld   x12, 0(x2)
nop
or   x13, x15, x13
nop
nop
sd   x13, 0(x15)
```

共 5 个 NOP。

**8.2** 仍假设无转发。四个关键指令 `add → ld → or → sd` 构成真依赖链，每段至少需要 3 条指令的间隔；`ld x12` 只能填充其中一个空位，因此至少仍需 5 个 NOP，不能更少。例如：

```asm
add  x15, x12, x11
ld   x12, 0(x2)
nop
ld   x13, 4(x15)
nop
nop
or   x13, x15, x13
nop
nop
sd   x13, 0(x15)
```

这里 `ld x12` 放在 `add` 之后、`ld x13` 之前，既保持了“11 读取出 x12”的语义，也充当一个延迟槽。`x17` 只能存放临时值，不能打破 `add → ld → or → sd` 的真数据依赖，所以不能把 5 个 NOP 再降下来。

**8.3** 在有完整转发（包括 store-data 转发）的标准五级流水线中，原代码可以正确执行，不需要额外的 load-use 停顿：

- I1 的 `x15` 在第 4 周期转发给 I2 计算地址；
- I2 的 load 结果在第 6 周期转发给 I4；
- I4 的 OR 结果在第 7 周期转发给 I5 的 store 数据端。

这里 `ld x13` 与 `or` 之间隔了一条 `ld x12`，所以不构成“load 后立即使用”的 load-use 停顿。若课程数据通路没有 store-data 转发，则 I5 在 ID 阶段读到的是 I2 装入的旧 `x13`，最终会写入错误的旧值；这种情况下就需要额外的停顿/转发通路。

**8.4** 前 7 个周期的流水线占用与转发信号如下（`ForwardA/ForwardB`：`10` 表示 EX/MEM，`01` 表示 MEM/WB，`00` 表示寄存器文件）：

| 周期 | IF | ID | EX | MEM | WB | 转发/阻塞 |
|---:|---|---|---|---|---|---|
| 1 | I1 | — | — | — | — | 无 |
| 2 | I2 | I1 | — | — | — | 无 |
| 3 | I3 | I2 | I1 | — | — | 无 |
| 4 | I4 | I3 | I2 | I1 | — | ForwardA=10（I2 的 x15 来自 I1） |
| 5 | I5 | I4 | I3 | I2 | I1 | 无 |
| 6 | — | I5 | I4 | I3 | I2 | ForwardB=01（I4 的 x13 来自 I2 的 load） |
| 7 | — | — | I5 | I4 | I3 | ForwardB=10（I5 的 store 数据 x13 来自 I4） |

结论：无停顿；冒险检测单元不置位任何 `Stall/Flush` 信号。

**8.5** 无转发时，冒险检测不能只检测“EX 段是否为 load”，而要检测 ID 段源寄存器与所有尚未写回的写寄存器指令是否相同。需要增加/使用的输入信号：

- `IF/ID.Rs1`、`IF/ID.Rs2`：消费者要读的源寄存器；
- `ID/EX.RegWrite`、`ID/EX.Rd`：EX 段指令是否写寄存器及写哪个寄存器；
- `EX/MEM.RegWrite`、`EX/MEM.Rd`：MEM 段指令是否写寄存器及写哪个寄存器；
- 必要时再加 `MEM/WB.RegWrite`、`MEM/WB.Rd`（若写回与读口不在同一周期完成）；
- `ID/EX.MemRead`：可用于识别 load-use 特殊情况。

输出信号仍为：

- `PCWrite = 0`：暂停 PC，停止取新指令；
- `IF/IDWrite = 0`：保持 ID 段指令，不让它进入 EX；
- `FlushE = 1`（或 `ControlMux = 0`）：把进入 EX 的控制信号清零，插入气泡。

例如 I1 `add x15` 在 EX、I2 `ld x13,4(x15)` 在 ID 时，必须比较 I2 的 `Rs1=x15` 与 I1 的 `Rd=x15`，并连续停顿两拍，直到 I1 的 WB 完成；同理 I2→I4 需要停顿一拍，I4→I5 需要停顿两拍。

**8.6** 前 5 个周期的输出如下（无转发）：

| 周期 | 正在检测的依赖 | PCWrite | IF/IDWrite | FlushE |
|---:|---|---:|---:|---:|
| 1 | 无 | 1 | 1 | 0 |
| 2 | 无 | 1 | 1 | 0 |
| 3 | I2 读 x15，I1 在 EX | 0 | 0 | 1 |
| 4 | I2 仍在 ID，I1 在 MEM | 0 | 0 | 1 |
| 5 | I1 已到 WB，I2 可读新值 | 1 | 1 | 0 |

因此第 3、4 周期停顿，第 5 周期恢复；这与 8.1 中 I1 与 I2 之间插入 2 个 NOP 的效果一致。





### 第 9 题：分支预测与 CPI


条件分支只占动态指令的 25%（`beqz/bnez`）；`jal` 是无条件跳转，按“总是正确”处理，不产生误预测。取分支在 EX 阶段生效，误预测惩罚为 2 个周期。

**9.1 Always-Taken：**

$$1-45\%=55\%$$

$$\Delta CPI=25\%\times55\%\times2=0.275$$

**9.2 Always-Not-Taken：**

$$\Delta CPI=25\%\times(1-55\%)\times2=25\%\times45\%\times2=0.225$$

**9.3 2-Bit：**

$$\Delta CPI=25\%\times(1-85\%)\times2=25\%\times15\%\times2=0.075$$

**9.4** 基准 CPI 取 1。2-Bit 时：

$$CPI_{old}=1+0.075=1.075$$

把一半条件分支改成一条 ALU 指令后，条件分支比例变为 12.5%，指令总数不变：

$$CPI_{new}=1+12.5\%\times15\%\times2=1+0.0375=1.0375$$

速度提升：

$$Speedup=\frac{1.075}{1.0375}\approx1.036$$

约为 3.6% 的提升。

**9.5** 把一半条件分支各替换成两条 ALU 指令。以 100 条原指令为基准：

- 原条件分支 25 条，转换 12.5 条；
- 转换后新增 25 条 ALU，剩余条件分支 12.5 条；
- 新指令总数：

$$100+12.5=112.5$$

新代码中条件分支比例为：

$$\frac{12.5}{112.5}=\frac{1}{9}$$

新 CPI：

$$1+\frac{1}{9}\times15\%\times2=1+\frac{0.3}{9}\approx1.0333$$

原总周期：

$$100\times1.075=107.5$$

新总周期：

$$112.5\times1.0333\approx116.25$$

速度提升：

$$Speedup=\frac{107.5}{116.25}\approx0.925$$

因此不是加速，而是约 7.5% 的减速（约 0.925 倍速度）。

**9.6** 设剩余 20% 分支的预测准确率为 $q$。总体准确率为 85%：

$$80\%\times1+20\%\times q=85\%$$

$$0.8+0.2q=0.85$$

$$q=\frac{0.05}{0.2}=0.25$$

所以剩余 20% 分支的 2-Bit 预测准确率为：

$$\boxed{25\%}$$

> 若老师把“分支结果在 ID 阶段确定”解释为 ID 阶段即可完成重定向（惩罚为 1 而不是 2），则 9.1–9.3 的额外 CPI 分别改为 0.1375、0.1125、0.0375；9.4 的速度提升约为 1.018，9.5 约为 0.907 倍速度。

<div class="part">

# 第二部分　历年卷硬件补充

</div>

## 计算机组成部分 · 期末回忆题（含参考答案）

> 来源：CC98 `6089253`（24-25 回忆卷）、`6404832`（25-26 填空与大题手写）、`6404841`（25-26 考点回忆）。
>
> 整理日期：2026-12-10。
>
> 说明：只收硬件 / 流水线相关题目；操作系统题目在 `../操作系统题目/`。参考答案由本仓库整理，不是官方答案。

## 一、三种 ISA 风格写表达式（24-25 第 1 题）

计算 $R=A-B\times C$。

（1）分别用 Accumulator、Register & Memory、Load & Store 模型写出汇编代码，可使用 C、D 作为临时内存变量，R1、R2 作为临时寄存器。

（2）根据你的 Load & Store 代码，画出 execution graph（提示：如果代码有 $x$ 行，就应该画 $x$ 个图）。

## 二、五级流水线的数据冒险（24-25 第 2 题）

```asm
add x5, x2, x1
ld  x3, 4(x5)
ld  x2, 0(x6)
or  x3, x5, x3
sd  x3, 0(x5)
```

（1）假设不实现 forwarding，指出存在的数据冲突，并插入合适数量的 NOP 使程序得到期望的结果。  
（2）如果实现了 forwarding 但忘记实现 Hazard Detection Unit，结果会是什么？说明原因。  
（3）假设正确实现了 forwarding，画出流水线执行这五条指令的时空图，并计算 SpeedUp、Throughput、Efficiency。

## 三、五级流水线性能（25-26 第 31 题）

考虑一个五级 RISC-V 流水线 CPU，ALU operation、register access、memory access 分别花 150 ps、250 ps、250 ps。

（a）流水线 clock period 是多少？单周期 period 是多少？  
（b）若跑 100 条指令，throughput 是多少？max throughput 是多少？  
（c）speedup 是多少？max speedup 是多少？  
（d）efficiency 是多少？

## 四、五级流水线与冒险（25-26 第 37 题）

（a）正确执行下列代码，求 `x13`、`x14`、`x15` 的最终值。初始 `x11=11`，`x12=22`。

```asm
addi x11, x12, 5
add  x13, x11, x12
addi x14, x11, 15
add  x15, x11, x11
```

（b）添加 NOP 防 Hazard。  
（c）下列代码哪条指令导致 stall？能否重排减少 stall？

```asm
sd  x29, 12(x16)
ld  x29, 8(x16)
sub x17, x15, x14
beq x17, x0, label
add x15, x11, x14
```

---

## 参考答案



### 一、三种 ISA 风格


**Accumulator：**

```asm
LOAD  B        ; ACC = B
MUL   C        ; ACC = B*C
STORE D        ; D = B*C
LOAD  A        ; ACC = A
SUB   D        ; ACC = A - D
STORE R        ; R = A - B*C
```

**Register & Memory：**

```asm
LOAD  R1, B    ; R1 = B
MUL   R1, C    ; R1 = B*C
LOAD  R2, A    ; R2 = A
SUB   R2, R1   ; R2 = A - B*C
STORE R2, R    ; R = R2
```

**Load & Store：**

```asm
LOAD  R1, B      ; R1 = B
LOAD  R2, C      ; R2 = C
MUL   R1, R1, R2 ; R1 = B*C
LOAD  R2, A      ; R2 = A
SUB   R2, R2, R1 ; R2 = A - B*C
STORE R2, R      ; R = R2
```

**Execution graph（Load & Store）：**

| 前驱 | 后继 |
|---|---|
| I1 `lw R1,B` | I3 |
| I2 `lw R2,C` | I3 |
| I3 `mul R1,R1,R2` | I5 |
| I4 `lw R2,A` | I5 |
| I5 `sub R2,R2,R1` | I6 |

- I1、I2 都先于 I3；
- I3 先于 I5；
- I4 先于 I5；
- I5 先于 I6；
- I1 与 I2 可并行，I4 与 I1/I2/I3 可并行（只要寄存器 / 内存端口允许）。





### 二、五级流水线数据冒险


（1）按“写口在周期开始、读口在周期结束”的约定：

| 依赖 | 生产者写回 | 消费者 ID | 需要 |
|---|---|---|---|
| `add x5` → `ld x3,4(x5)` | 第 5 拍 | 原第 3 拍 | 2 个 NOP |
| `ld x3` → `or x3,...` | 第 8 拍（插 NOP 后） | 第 7 拍 | 1 个 NOP |
| `or x3` → `sd x3,...` | 第 11 拍 | 第 9 拍 | 2 个 NOP |

一种正确写法（共 5 个 NOP）：

```asm
add x5, x2, x1
nop
nop
ld  x3, 4(x5)
ld  x2, 0(x6)
nop
or  x3, x5, x3
nop
nop
sd  x3, 0(x5)
```

`ld x3` 与 `or` 之间隔着 `ld x2`，只剩 1 个 NOP；`ld x2` 与前后都没有依赖，可以留在这个位置。

（2）这段代码**仍然能正确执行**。唯一可能触发 load-use 的是 `ld x3` → `or x3`，但两者之间隔着一条独立的 `ld x2`；`or` 的 EX 段可以从 MEM/WB 拿到 `ld x3` 的数据，不需要停一拍。其余依赖都能由 EX/MEM 或 MEM/WB 转发解决。

如果代码改成 `ld x3` 后紧接 `or x3`，缺少 hazard detection 就会让 `or` 读到旧值，结果错误。

（3）无 stall，5 条指令在 9 拍完成：

| 周期 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| `add x5` | IF | ID | EX | MEM | WB | | | | |
| `ld x3` | | IF | ID | EX | MEM | WB | | | |
| `ld x2` | | | IF | ID | EX | MEM | WB | | |
| `or x3` | | | | IF | ID | EX | MEM | WB | |
| `sd x3` | | | | | IF | ID | EX | MEM | WB |

- $T_{pipe}=9T_c$；
- $T_{non}=5\times5T_c=25T_c$；
- $SpeedUp=25/9\approx2.78$；
- $Throughput=5/9\approx0.556$ 条/拍；
- $Efficiency=SpeedUp/5=5/9\approx55.6\%$。

若把“理想流水线 5 拍”作为基准，则相对理想流水线的效率就是 $5/9$。





### 三、五级流水线性能


（a）IF、MEM 用 memory（250 ps），ID、WB 用 register（250 ps），EX 用 ALU（150 ps）：

$$T_{pipe}=\max(250,250,150,250,250)=250\ \text{ps}$$

$$T_{single}=250+250+150+250+250=1150\ \text{ps}$$

（b）100 条指令、5 级：

$$N=100+5-1=104$$

$$TP=\frac{100}{104}\approx0.962\ \text{条/周期}$$

$$104\times250\text{ ps}=26000\text{ ps}$$

$$TP=\frac{100}{26000\text{ ps}}\approx3.85\times10^9\ \text{条/s}$$

$$TP_{max}=\frac{1}{250\text{ ps}}=4\times10^9\ \text{条/s}$$

（c）非流水线 100 条：

$$T_{non}=100\times1150\text{ ps}=115000\text{ ps}$$

$$SpeedUp=\frac{115000}{26000}\approx4.42$$

$$S_{max}=k=5$$

（d）

$$E=\frac{SpeedUp}{k}=\frac{4.42}{5}\approx0.885=88.5\%$$





### 四、五级流水线与冒险


（a）正确执行（有转发或已插 NOP）：

$$x11=22+5=27$$
$$x13=27+22=49$$
$$x14=27+15=42$$
$$x15=27+27=54$$

即 $x13=49$，$x14=42$，$x15=54$。

如果按“无冒险处理、程序员不插 NOP”理解，则前两条后续指令读到旧 `x11=11`，得到 $x13=33$、$x14=26$；`x15` 在第五拍进入 ID，能读到新值 27，仍为 54。

（b）无转发时：

```asm
addi x11, x12, 5
nop
nop
add  x13, x11, x12
addi x14, x11, 15
add  x15, x11, x11
```

`addi x14` 在 `add x13` 之后，ID 已经晚于 `addi x11` 的 WB；`add x15` 只依赖 `x11`，也不再需要额外 NOP。若实现了 forwarding，ALU→ALU 的依赖不需要 NOP。

（c）主要数据冒险是 `sub x17` → `beq x17`：`beq` 在 ID 段读 `x17`，`sub` 的结果要到 EX/MEM 才可用；若分支在 ID 段判定且没有到 ID 的转发，需要停 2 拍（有转发到 ID 则不停）。

`sd x29` 与 `ld x29` 访问同一地址：顺序五级流水线中，`sd` 的 MEM 在 `ld` 的 MEM 之前完成，`ld` 能读到新值；若没有 store-to-load 转发且要求紧邻读，可能要停 1 拍。若指令 / 数据共用单存储器，`sd` 的 MEM 与后续取指还会产生结构冒险。

重排：把独立的 `add x15, x11, x14` 移到 `sub` 和 `beq` 之间：

```asm
sd  x29, 12(x16)
ld  x29, 8(x16)
sub x17, x15, x14
add x15, x11, x14
beq x17, x0, label
```

这样 `beq` 读 `x17` 时 `sub` 的结果已经可用（或只需更少的停顿），同时不改变程序语义。

<div class="part">

# 第三部分　操作系统

</div>

## 操作系统部分 · 期末回忆题（含参考答案）

> 来源：CC98 `6089253`（24-25 回忆卷）、`6404832`（25-26 填空与大题手写）、`6404841`（25-26 考点回忆）。
>
> 整理日期：2026-12-10。
>
> 说明：
>
> - 只收操作系统相关题目；硬件 / 流水线题目在 `../计算机组成题目/`。
>
> - 24-25 第 3 题（调度）原帖没给进程表，本文用 25-26 第 39 题的数据做完整解答。
>
> - 参考答案由本仓库整理，不是官方答案；与老师复习课、教材冲突时以老师和教材为准。

## 一、选择题（24-25）

**1. 下列哪个不是操作系统的组成部分？**

A. Bootloader　B. Process Scheduler　C. Memory Manager　D. File System Driver

**2. PCB 中不含有以下哪个信息？**

A. 当前进程的指令　B. PC 值　C. Registers 的值　D. 当前进程的 State

**3. 有关进程 vs 线程的说法判断。**

**4. When ( ), the process may change from waiting state to ready state.**

A. the time slice is over　B. the I/O completes　C. interruption happens　D. none of above

**5. Which of the following operations will make a process change from user mode to kernel mode?**

I. Divided by zero　II. Call `sin()` function　III. system call `read`

A. I and II　B. II and III　C. I and III　D. I, II and III

**6. 一个 semaphore 被初始化为 2，当前值为 -3，求现在有多少进程在等待这个 semaphore。**

**7. 静态链接 vs 动态链接的说法判断。**

## 二、填空题 / 简答题（25-26）

**8.** In the ELF format, the code is stored in ______ section.

**9.** OS is a resource ______ and ______.

**10.** A process is a unit of ______; a thread is a unit of ______.

**11.** The system call number is the index of ______.

**12.** 下面代码输出多少个 `Hello`？

```c
if (fork())
    fork();
else
    exit(0);
fork();
printf("Hello");
```

## 三、信号量（24-25 第 4 题）

依赖关系：$P_1\to P_2$，$P_1\to P_3$，$P_2\to P_5$，$P_3\to P_5$，$P_4\to P_5$。题目给四个信号量 $S_1\sim S_4$。

| 前驱 | 后继 |
|---|---|
| P1 | P2、P3 |
| P2 | P5 |
| P3 | P5 |
| P4 | P5 |

```c
// P1
...
signal();
signal();

// P2
wait();
...
signal();

// P3
wait();
...
signal();

// P4
...
signal();

// P5
wait();
wait();
wait();
```

填写各 `wait()` / `signal()` 的参数。

## 四、信号量（25-26 第 38 题）

依赖关系：$P_1\to P_3$，$P_2\to P_4$，$P_3\to P_5$，$P_4\to P_5$，$P_5\to P_6$。题目给四个信号量 $S_3\sim S_6$。

| 前驱 | 后继 |
|---|---|
| P1 | P3 |
| P2 | P4 |
| P3 | P5 |
| P4 | P5 |
| P5 | P6 |

```c
// P1
// do
______;

// P2
// do
______;

// P3
______;
// do
______;

// P4
______;
// do
______;

// P5
______;
______;
// do
______;

// P6
______;
// do
```

## 五、`fork` / `execve` / ELF / 上下文切换（24-25 第 5 题）

```c
pid_t pid;

int main() {
    pid = fork();
    if (pid < 0) ERROR;
    else if (pid == 0) {
        printf("I'm Child.");
        execve("./callee", {NULL});
        printf("Will I be printed?");
    }
    else printf("I'm Parent.");
}
```

（1）这段程序编译为一个 ELF，`main()` 函数和变量 `pid` 分别处于哪个 section？  
（2）解释为什么 `fork()` 可以返回两个值。  
（3）`"Will I be printed?"` 会被打印出来吗，为什么？  
（4）`fork()` 后的进程在什么时候开始执行？  
（5）假设父进程 P0 上下文切换到子进程 P1：  
　（a）这个上下文切换必须发生在 Kernel Space 吗，为什么？  
　（b）发生切换时 User Context 和 Kernel Context 各是什么？各自保存在哪里？

## 六、调度（25-26 第 39 题）

| Process | Arrival time | Burst time | Priority |
|---|---:|---:|---:|
| P0 | 0 | 6 | 4 |
| P1 | 2 | 3 | 3 |
| P2 | 6 | 2 | 0 |
| P3 | 4 | 3 | 1 |
| P4 | 3 | 1 | 2 |

优先级数字越小越高。

（a）画甘特图：FCFS、SJF（non-preemptive）、SJF（preemptive）、Priority。  
（b）计算平均等待时间、平均周转时间。

> 24-25 第 3 题还要求 RR；原帖没给时间片。本文在答案中另给 $q=2$ 的例子。

---

## 参考答案



### 一、选择题


1. **A（Bootloader）。** 引导程序负责装载内核，不属于操作系统内核的组成部分；调度器、内存管理、文件系统驱动都在内核里。
2. **A（当前进程的指令）。** PCB 保存状态、PC、寄存器、调度与内存管理信息、打开文件等；指令在代码段中。
3. **要点：** 进程是资源分配和保护的单位，线程是 CPU 调度 / 执行的单位；同进程线程共享代码、数据、堆和文件，独享栈、寄存器和 PC；线程切换通常比进程切换便宜。
4. **B（I/O completes）。** 等待态 → 就绪态由等待的事件完成触发。
5. **C（I and III）。** 除零是异常 / trap，`read` 是系统调用；普通 `sin()` 在用户态执行。
6. **5 个。** $2-n=-3$，所以 $n=5$ 个进程已执行 `wait` 并被阻塞。
7. **要点：** 静态链接把库代码复制进可执行文件，文件大、启动快、无运行时库依赖；动态链接在加载 / 运行时解析共享库，文件小、可共享、库可独立更新，但需要动态链接器和兼容的 ABI。





### 二、填空题 / 简答题


8. **`.text`**。
9. **allocator（资源分配器）and control program（控制程序）**。
10. **process：resource allocation and protection（资源分配与保护）；thread：execution / CPU scheduling（执行 / CPU 调度）**。
11. **the system call table（系统调用表，`sys_call_table`）**。
12. **4 个 `Hello`。**

进程树：

```text
P0
├─ fork #1 子进程 C1：返回 0 → else exit(0)，不打印
└─ P0：返回 PID > 0 → 执行第二个 fork
   ├─ P0 继续执行第三个 fork → 子进程 P2 → printf
   └─ 第二个 fork 的子进程 G1 → 执行第三个 fork → 子进程 G2 → printf
```

打印的是 P0、P2、G1、G2，共 4 个。





### 三、24-25 信号量


四个信号量初值均为 0：

```c
// P1
...
signal(S1);   // P1 完成一次，S1 计数 +1
signal(S1);   // P1 有两个后继 P2、P3，再 +1

// P2
wait(S1);     // 等 P1
...
signal(S2);   // P2 完成，通知 P5

// P3
wait(S1);     // 等 P1
...
signal(S3);   // P3 完成，通知 P5

// P4
...
signal(S4);   // P4 完成，通知 P5

// P5
wait(S2);     // 等 P2
wait(S3);     // 等 P3
wait(S4);     // 等 P4
```

四个信号量初值均为 0。`S1` 对应 P1 的完成：P1 有两个后继，所以 `signal(S1)` 两次，`P2`、`P3` 各 `wait(S1)` 一次；`S2`、`S3`、`S4` 分别对应 P2、P3、P4 的完成，`P5` 依次等待三个前驱。如果按“每条边一个信号量”分配，需要五个信号量；本题只给四个，所以把 P1 的两条出边合并到 `S1`。





### 四、25-26 信号量


四个信号量初值均为 0：

```c
// P1
// do
signal(S3);      // 通知 P3

// P2
// do
signal(S4);      // 通知 P4

// P3
wait(S3);        // 等 P1
// do
signal(S5);      // 通知 P5

// P4
wait(S4);        // 等 P2
// do
signal(S5);      // 通知 P5

// P5
wait(S5);        // 等 P3
wait(S5);        // 等 P4
// do
signal(S6);      // 通知 P6

// P6
wait(S6);        // 等 P5
// do
```

`S5` 被 `P3`、`P4` 各 `signal` 一次，`P5` 连续 `wait` 两次，计数正好减到 0。





### 五、fork / execve / ELF / 上下文切换


（1）`main()` 在 `.text`；`pid` 是未显式初始化的全局变量，通常在 `.bss`（若显式初始化为非零值则在 `.data`）。

（2）`fork()` 在内核中创建子进程并复制父进程的地址空间和上下文。父进程返回时，返回寄存器被设为子进程 PID；子进程的 `pt_regs` 中同一寄存器被设为 0。两者都从内核返回到用户态的同一条 `fork` 调用之后，所以看起来返回了两次。

（3）不会。`execve` 成功时用 `./callee` 的映像替换当前进程的代码、数据、堆和栈，`execve` 之后的用户代码不再存在；只有 `execve` 失败才会继续执行并打印。

（4）子进程从 `fork` 调用之后的用户态指令开始执行；具体何时占用 CPU 由调度器决定，可能先运行父进程，也可能先运行子进程。它不是从 `main` 重新开始。

（5）（a）必须在内核态完成。上下文切换要保存 / 恢复 PC、通用寄存器、栈指针、状态寄存器、页表基址等，并操作内核栈和 `task_struct`，这些都需要特权指令和内核数据结构。

（b）**User Context**：用户态 PC、通用寄存器、SP、状态标志、用户栈内容等，进入内核时保存在该进程内核栈的 `pt_regs` 中。**Kernel Context**：内核态 callee-saved 寄存器、内核栈指针、返回地址、页表基址（如 TTBR）等，保存在 `task_struct` 的 `thread_struct` / `cpu_context` 中，内核栈也随进程保存。





### 六、调度


**FCFS：**

```text
P0 0–6 | P1 6–9 | P4 9–10 | P3 10–13 | P2 13–15
```

平均等待 $=23/5=4.6$；平均周转 $=38/5=7.6$。

**SJF 非抢占：**

```text
P0 0–6 | P4 6–7 | P2 7–9 | P1 9–12 | P3 12–15
```

平均等待 $=19/5=3.8$；平均周转 $=34/5=6.8$。

**SJF 抢占（SRTF）：**

```text
P0 0–2 | P1 2–3 | P4 3–4 | P1 4–6 | P2 6–8 | P3 8–11 | P0 11–15
```

平均等待 $=14/5=2.8$；平均周转 $=29/5=5.8$。

**Priority 抢占：**

```text
P0 0–2 | P1 2–3 | P4 3–4 | P3 4–6 | P2 6–8 | P3 8–9 | P1 9–11 | P0 11–15
```

平均等待 $=17/5=3.4$；平均周转 $=32/5=6.4$。

**RR，$q=2$（补充示例）：**

```text
P0 0–2 | P1 2–4 | P0 4–6 | P4 6–7 | P3 7–9 | P1 9–10 | P2 10–12 | P0 12–14 | P3 14–15
```

平均等待 $=28/5=5.6$；平均周转 $=43/5=8.6$。换时间片或换“新到达 / 被抢占进程谁先入队”的约定，结果会变，答题时先写明约定。

<div class="part">

# 附录　公式与约定速查

</div>

### C.1 流水线

- 时钟周期：$T_c=\max_i(\Delta t_i)$
- 单周期：$T_{single}=\sum_i\Delta t_i$
- $n$ 条指令、$k$ 级：$N=n+k-1$
- 吞吐率：$TP=n/(N T_c)$，$TP_{max}=1/T_c$
- 加速比：$S=T_{non}/T_{pipe}$，$S_{max}=k$
- 效率：$E=S/k=TP\cdot T_c$
- 有 $s$ 个 stall 时：$N=n+k-1+s$

### C.2 调度

- 完成时间 $C_i$；周转 $T_i=C_i-A_i$；等待 $W_i=T_i-B_i$
- 平均等待 $=\sum W_i/n$；平均周转 $=\sum T_i/n$
- 响应时间 $=$\ 首次获得 CPU 的时间 $-$ 到达时间

### C.3 信号量

- 初值 $k$，当前值 $v$：已占用资源 $k-v$；若 $v<0$，等待进程数 $=-v$
- 互斥：初值 1；同步：初值 0；计数：初值为资源数
- 前驱边：前驱 `signal`，后继 `wait`；多前驱多次 `wait`，多后继多次 `signal`

### C.4 五级流水线约定

本文统一采用：

- 阶段：IF → ID → EX → MEM → WB；
- 寄存器堆在周期开始写、周期结束读，因此 ID 可以读到同一周期 WB 写入的值；
- 分支在 EX 段生效时，误预测惩罚按 2 拍计；
- load-use 必须停 1 拍；ALU→ALU 依赖可由转发解决。

若老师课堂采用“写在后、读在前”或“分支在 ID 段生效”，NOP 数量和惩罚会差 1 拍，答题时把约定写在旁边。