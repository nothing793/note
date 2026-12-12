# 计算机系统 II · 第 4 讲：流水线冒险（Pipeline Hazards）

> 来源：`../lec/lec04-2026.pdf`（Computer Systems II 讲义，浙江大学；主讲：卢立 Li Lu；PDF 共 67 页，本讲覆盖 §4.0–§4.3）
> 整理日期：2026-10-09；2026-12-12 从合并稿拆回独立篇。
> 说明：本文由 AI 依据讲义幻灯片整理，供课前预习与课后复习；只做提炼、串讲与页码对照，不添加讲义之外的结论。
> 文中 `(p.x)` 指 **lec04 的 PDF 页码**；带「【讲义】」的是幻灯片原文或直接提炼；带「待确认」的是讲义未写明或存在疑点之处。
> 与第 3 讲的关系：第 3 讲（§3.1–§3.4）在讲流水线数据通路与控制时已经引出三类冒险，并给出 stall / forwarding 的初步做法；本讲把三类冒险逐个展开成可实现的判定条件与预测机制。重复的概念段只留链接，本讲保留独有判据、机制与讲义原页。

## 0. 本讲速览

| 小节 | 页码 | 主题 | 一句话摘要 |
|---|---|---|---|
| §4.0 | p.2 | Hazard | 三类冒险总览；与第 3 讲 §1 是同一组幻灯片，正文不再重复。 |
| §4.1 | p.3–6 | Structural Hazard | 单存储器导致 IF 与 MEM 争用；用时间轴图再演示一次，结论是加硬件即可解决。 |
| §4.2 | p.7–31 | Data Hazards | 转发判据（传寄存器号、须 `RegWrite` 且 `Rd ≠ x0`）、`ForwardA/B`、双重冒险修正、load-use 停一拍、带冒险检测的数据通路。 |
| §4.3 | p.32–67 | Control Hazards | 分支结果在 MEM 才知道 → 冲刷；把判断与目标地址提前到 ID；分支自身的数据冒险；predict not taken；延迟槽；BHT、1 位 / 2 位预测器；BTB 与取指单元。 |

**本讲主线**：第 3 讲搭好流水线数据通路与控制，并引出三类冒险；本讲把「出错」讲到底——从**检测**（把寄存器号和控制信号沿流水线传下去）到**修复**（转发 / 停顿 / 冲刷 / 预测），每一步都落成判定条件与数据通路图。

---

## 1. §4.0 三类冒险总览（p.2）

讲义 p.2 就是 **Pipeline Hazards** 总览：三类冒险（结构 / 数据 / 控制）的讲义原话、成因与最小例子见 [第 3 讲 §1 三类冒险总览](hardware-03_第03讲_流水线冒险与控制.md#1-三类冒险总览)，**此处不再重复**。本讲从 §4.1 起把三类冒险逐类展开成可实现的判定条件与预测机制。

---

## 2. §4.1 结构冒险（p.3–6）

第 3 讲 §1.2 已讲过结构冒险（**A required resource is busy**，需要的资源正忙）、单存储器例子与两种通用解法；这里只补第 4 讲的两张时间轴图与结论。



【讲义】典型例子是**只有一块存储器**：IF 阶段要取指令，MEM 阶段要读/写数据，两者同时访问存储器就发生冲突。

解决方法有两类：

1. **加硬件**：把指令存储器与数据存储器分开，形成 Harvard 结构；
2. **让指令轮流使用**：插入 `NOP` / stall，等资源空闲。

p.5 把结论写成一句话：

> **Can always solve a structural hazard by adding more hardware**（结构冒险总能用加硬件解决）。

![结构冒险：单存储器导致 IF 与 MEM 争用（p.4 原页导出）](assets/fig_p4_structural_hazard.png)

![结构冒险的解法：指令存储器与数据存储器同时工作（p.5 原页导出）](assets/fig_p5_structural_hazard_solution.png)

> 与第 2 讲的接口：第 2 讲 p.47 的「访存冲突 → 哈佛结构」是同一件事的更早一次出现，见 [第 2 讲 §2.9 访存冲突与哈佛结构](hardware-02_第02讲_流水线概念分类与性能评价.md#29-访存冲突与哈佛结构p47讲义)。


## 3. §4.2 数据冒险（p.7–31）

第 3 讲 §4.1 已给出「把寄存器号沿流水线传下去」的检测思路；本节把转发条件、`ForwardA/B`、双重冒险、load-use 与完整数据通路逐项补齐。

### 3.1 数据冒险的检测：把寄存器号沿流水线传下去（第 3 讲 p.77–79；p.12）

第 3 讲 [§4.1](hardware-03_第03讲_流水线冒险与控制.md#41-数据冒险的检测把寄存器号沿流水线传下去p7779) 已经给出这条思路；这里保留同一套比较式，便于后面直接接 `ForwardA/B`。

检测依赖的核心动作是 **pass register numbers along pipeline**：让各级流水寄存器把寄存器号一起带着走。

在 EX 阶段，当前指令的两个源寄存器号就是 `ID/EX.Rs1`、`ID/EX.Rs2`；前面指令的目的寄存器号则在 `EX/MEM.Rd`、`MEM/WB.Rd` 里。于是可以逐项比较：

```text
1a. EX/MEM.Rd = ID/EX.Rs1   → 从 EX/MEM 转发
1b. EX/MEM.Rd = ID/EX.Rs2   → 从 EX/MEM 转发
2a. MEM/WB.Rd = ID/EX.Rs1   → 从 MEM/WB 转发
2b. MEM/WB.Rd = ID/EX.Rs2   → 从 MEM/WB 转发
```

光编号相等还不够，还要满足两条附加条件：

- **前一条指令确实要写寄存器**：`EX/MEM.RegWrite` 或 `MEM/WB.RegWrite` 为真；
- **目的寄存器不是 `x0`**：`EX/MEM.Rd ≠ 0`、`MEM/WB.Rd ≠ 0`（`x0` 恒为 0，写 `x0` 不算依赖）。

### 3.2 转发的判据（p.10–14）

p.10 用一段更接近真实程序的序列说明问题：

```asm
sub  x2, x1, x3
and  x12, x2, x5
or   x13, x6, x2
add  x14, x2, x2
sd   x15, 100(x2)
```

问题是：**We can resolve hazards with forwarding**，那 **how do we detect when to forward?**（怎么知道什么时候该转发？）

答案就是 §3.1 的四行比较，再加上 `RegWrite` 与 `Rd ≠ x0` 两个条件。p.14 给出实现位置：在 EX 段两个输入前各加一个多路选择器，由 **Forwarding unit** 根据 `ID/EX.Rs1`、`ID/EX.Rs2` 与 `EX/MEM.Rd`、`MEM/WB.Rd` 选择。

![转发通路：Forwarding unit、ForwardA / ForwardB 与两处 Rd（p.14 原页导出）](assets/fig_p14_forwarding_paths.png)

### 3.3 转发条件与 ForwardA/B（p.15–19）

讲义用 `ForwardA`、`ForwardB` 两个多路选择信号控制 EX 段两个操作数的来源：

| Mux 控制 | 数据来源 | 说明 |
|---|---|---|
| `ForwardA/B = 00` | `ID/EX` | 不转发，操作数来自寄存器堆 |
| `ForwardA/B = 10` | `EX/MEM` | 有数据冒险，从 `EX/MEM`（上一条 ALU 结果）转发 |
| `ForwardA/B = 01` | `MEM/WB` | 有数据冒险，从 `MEM/WB`（更早的 ALU 结果或存储器数据）转发 |

写成判定式，分成 **EX hazard** 与 **MEM hazard**：

```text
EX hazard
  if (EX/MEM.RegWrite and (EX/MEM.Rd ≠ 0) and (EX/MEM.Rd = ID/EX.Rs1))  ForwardA = 10
  if (EX/MEM.RegWrite and (EX/MEM.Rd ≠ 0) and (EX/MEM.Rd = ID/EX.Rs2))  ForwardB = 10

MEM hazard
  if (MEM/WB.RegWrite and (MEM/WB.Rd ≠ 0) and (MEM/WB.Rd = ID/EX.Rs1))  ForwardA = 01
  if (MEM/WB.RegWrite and (MEM/WB.Rd ≠ 0) and (MEM/WB.Rd = ID/EX.Rs2))  ForwardB = 01
```

讲义用两页 Examples 拆开练：Example 1 的答案是 `EX/MEM.Rd = ID/EX.Rs1`（EX hazard），Example 2 的答案是 `MEM/WB.Rd = ID/EX.Rs2`（MEM hazard）。

![依赖与转发：`sub / and / or / add / sd` 五条指令的时空图（p.11 原页导出）](assets/fig_p11_dependencies_forwarding.png)

![带转发的数据通路（标注 `IF/ID.Rs1`、`IF/ID.Rs2`、`IF/ID.Rd`、`EX/MEM.Rd`、`MEM/WB.Rd`）（p.25 原页导出）](assets/fig_p25_datapath_forwarding.png)

### 3.4 双重数据冒险：只转发最近的那一条（p.20–25）

考虑连续写同一个寄存器的序列：

```asm
add x1, x1, x2
add x1, x1, x3
add x1, x1, x4
```

对第三条 `add` 来说，`EX/MEM.Rd` 与 `MEM/WB.Rd` **都**等于 `x1`，两条冒险同时存在。讲义点出目标：**Want to use the most recent**（要用最近那个结果，即 `EX/MEM` 里的）。

修正办法是给 MEM hazard 增加一个条件：**only fwd if EX hazard condition isn't true**。

```text
MEM hazard（修正后）
  if (MEM/WB.RegWrite and (MEM/WB.Rd ≠ 0) and not(EX hazard) and (MEM/WB.Rd = ID/EX.Rs1))  ForwardA = 01
  if (MEM/WB.RegWrite and (MEM/WB.Rd ≠ 0) and not(EX hazard) and (MEM/WB.Rd = ID/EX.Rs2))  ForwardB = 01
```

直觉：`EX/MEM` 比 `MEM/WB` 更新，同时命中时优先用新的那条，否则会把旧值转发给指令。

### 3.5 load-use 冒险：必须停一拍（第 3 讲 p.82；p.26–28）

第 3 讲 [§4.2](hardware-03_第03讲_流水线冒险与控制.md#42-load-use-冒险必须停一拍p82) 已说明「至少停一拍」的结论；这里给出检测式与时序图。

`load` 后紧跟使用其结果时，数据要到 MEM 段末才出来，单靠 ALU 转发无法解决，必须至少停一拍。检测发生在**后一条指令在 ID 段译码时**：

```text
load-use hazard when
  ID/EX.MemRead and
  ((ID/EX.Rd = IF/ID.Rs1) or (ID/EX.Rd = IF/ID.Rs2))

If detected, stall and insert bubble
```

注意这里比较的是 **ID 段**的 `IF/ID.Rs1`、`IF/ID.Rs2`，因为要被停顿的指令此时还在 ID。

停顿一拍后，`load` 可以把数据从 MEM 读出来，随后仍可转发到 EX 阶段。

![load-use 数据冒险：需要停一拍（p.26 原页导出）](assets/fig_p26_load_use_stall.png)

### 3.6 停顿的硬件动作与 bubble（第 3 讲 p.80–85；p.28）

检测到需要停顿时，硬件做三件事：

1. **把 `ID/EX` 流水寄存器中的控制信号清零**，使 EX、MEM、WB 三段执行 `nop`；
2. **阻止 PC 更新**（`PCWrite = 0`）；
3. **阻止 `IF/ID` 更新**（`IF/IDWrite = 0`）。

这样后一条指令会在下一拍重新译码，形成 1-cycle stall；插入的 `nop` 就是 **pipeline bubble**。讲义 第 3 讲 p.80 曾把清零对象写成 `EX/MEM`，p.28 更正为 `ID/EX`；以老师确认的 `ID/EX` 为准。

`bubble` 不改变程序语义，但会消耗一个周期来等待依赖或资源，是流水线正确性与性能之间的折中。

### 3.7 带冒险检测的数据通路（p.29）

p.29 把前面的机制画成一张完整数据通路：

- **Hazard detection unit** 接收 `ID/EX.MemRead` 以及 `IF/ID` 中的 `Rs1`、`Rs2`、`Rd`；
- 它的输出是 `PCWrite` 与 `IF/IDWrite`，决定 PC 与 `IF/ID` 是否更新；
- 同时它把 `ID/EX` 的控制位清 0（图中 `0 →` 的 mux），插入 bubble；
- **Forwarding unit** 按 §3.3 的条件选择 `ForwardA` / `ForwardB`。

![带冒险检测的数据通路：Hazard detection unit + Forwarding unit（p.29 原页导出）](assets/fig_p29_datapath_hazard_detection.png)

### 3.8 停顿与性能；数据冒险小结（p.30–31）

- **Stalls reduce performance**：停顿会降低性能；
- **But are required to get correct results**：但为了结果正确，停顿是必要的；
- **Compiler can arrange code to avoid hazards and stalls**，前提是编译器了解流水线结构。

p.31 的三类小结：

| 情况 | 处理 |
|---|---|
| EX hazard & MEM hazard | 转发（forwarding） |
| Double hazard | 修正转发条件（`not(EX hazard)`） |
| Load-use hazard | 停一拍（one stall is needed），之后仍可转发 |

---


## 4. §4.3 控制冒险（p.32–67）

第 3 讲 §1.4 只给出控制冒险的概念与静态 / 动态预测的入口；本节展开成完整的冲刷、提前判断、分支数据冒险、延迟槽、BHT 与 BTB。

### 4.1 问题：下一条指令是哪一条（p.32–35）

【讲义】控制冒险的定义是 **Flow of execution depends on previous instruction**。问题出在条件分支：流水线在取指时不知道下一条该取哪里。

如果分支结果要到 **MEM** 段才知道，那么已经取进来、正在流水的 **3 条**指令都是错的，只能把它们**冲刷掉**：

> **Flush these instructions (set control values to 0)**，同时把 PC 拨到分支目标。

p.34 的例子是：`40: beq x1, x0, 16` 后面的 `44: and`、`48: or`、`52: add` 全被冲刷，PC 指向 `72`。

![分支结果在 MEM 才知道时冲刷已取指令（p.34 原页导出）](assets/fig_p34_branch_flush.png)

讲义自问自答：**How many clock cycles does the stall waste?** **3 clock cycles! Almost downgrading to single-cycle CPU!** 整整 3 个周期，几乎退化回单周期 CPU。

### 4.2 停顿的代价：3 个时钟周期（p.35–36）

p.36 用两张时空表把 taken / untaken 摊开：

| 情况 | 时空图（讲义原表） |
|---|---|
| **Branch taken** | `Branch: IF ID EX MEM WB`；`Object: (空) IF stall stall IF ID EX MEM WB`；`Object+1: … IF ID EX MEM WB`；`Object+2: … IF ID EX MEM`；`Object+3: … IF ID EX` |
| **Branch untaken** | `Branch: IF ID EX MEM WB`；`subsequent: (空) IF ID EX MEM WB`；之后依次后移一格，**没有任何停顿** |

也就是说：分支**跳转**时要等结果、要冲刷；分支**不跳转**时按顺序取指，代价为零。

![分支停顿时空图：taken 与 untaken 对照（p.36 原页导出）](assets/fig_p36_stall_on_branch.png)

### 4.3 把判断与目标地址提前到 ID 级（p.37–38）

既然「等」很贵，就把硬件搬早：

- **compute the branch target address**：算目标地址；
- **judge if the branch success**：判断是否跳转；
- 做法：**move hardware to determine outcome to ID stage**，增加 **target address adder** 与 **register comparator**。

但提前到 ID 并不等于万事大吉。p.43 给出的答案是：**No! Branch still causes a stall**，因为分支比较的寄存器本身也可能是前一条指令的结果，分支自己也会遇到数据冒险。

### 4.4 分支的数据冒险：1 拍 / 2 拍（p.39–43）

分支要比较寄存器，比较的寄存器可能来自前一条指令。按「离得多远」分三档：

| 情形 | 代价 | 说明 |
|---|---|---|
| 比较寄存器是**前第 2 或第 3 条** ALU 指令的目的 | 0 拍 | **can resolve using forwarding**（转发即可） |
| 比较寄存器是**前一条** ALU 指令（或**前第 2 条** load）的目的 | **1 拍** | 需停 1 个 stall cycle |
| 比较寄存器是**紧前一条 load** 的目的 | **2 拍** | 需停 2 个 stall cycle |

讲义的例子：

```asm
# 0 拍：可纯转发
add x1, x2, x3
add x4, x5, x6
...
beq x1, x4, disp

# 1 拍：前一条 ALU
lw  x1, addr
add x4, x5, x6
beq x1, x4, disp        # beq 需 stall 1 拍

# 2 拍：紧前一条 load
lw  x1, addr
beq x1, x0, disp        # beq 需 stall 2 拍
```

p.43 的时空图给出「优化后」的结果：`Branch` 后紧跟的 `subsequent` 只被挤掉 **1 拍**（`IF` 之后要等一拍），其余指令正常流水——比 §4.2 的 3 拍好得多，但**仍然不是 0 拍**。

### 4.5 分支预测：predict not taken（p.44–47）

动机：**longer pipelines can't readily determine branch outcome early**，停顿的代价 **becomes unacceptable**，于是 **predict outcome of branch**，**only stall if prediction is wrong**。

RISC-V 的做法是 **can predict branches not taken**：先无条件取下一条顺序指令（fetch instruction after branch, with no delay）。

讲义把可选思路列成三条：**predict branch taken / predict branch untaken / delay branch**。

p.47 给出 predict-not-taken 的两种结局：

```asm
add x4, x5, x6
beq x1, x2, 40      # 预测「不跳转」→ 按顺序取指
lw  x3, 300(x0)     # 预测正确：继续执行
```

```asm
add x4, x5, x6
beq x1, x2, 40      # 预测「不跳转」
or  x7, x8, x9      # 预测错误：这条要作废，改从目标取指
```

### 4.6 延迟槽与代码调度（p.48–55）

p.48 给出贯穿本节的例子（**PC 相对分支**，注意 `40 + 16*2 = 72`，即立即数按 2 字节为单位）：

```asm
36: sub  x10, x4, x8
40: beq  x1, x3, 16      // PC-relative branch to 40+16*2=72
44: and  x12, x2, x5
48: or   x13, x2, x6
52: add  x14, x4, x2
56: sub  x15, x6, x7
...
72: ld   x4, 50(x7)
```

p.52 / p.54 给出 **branch delay slot** 的时空图：分支后面那个槽位（`i+1`）一定被执行。

- 若分支**失败**：延迟槽里的指令「白干」，时空图上写成 `IF idle idle idle idle`；
- 若分支**成功**：槽位正好用来放目标处的第一条指令 `Object j`，1 拍也不浪费。

配套的是 **code scheduling**（p.53 是示意图，p.54 是时空图）：编译器把有用的指令填进延迟槽，从而隐藏这一拍。

p.55 引《The RISC-V Instruction Set Manual Volume I》说明：**RISC-V 的基础整数 ISA 没有分支延迟槽**（早期 RISC 才有），因此讲义把「Is delay slot a really good design?」留成讨论题。

![分支延迟槽的时空图：失败时槽位空转、成功时填入目标指令（p.52 原页导出）](assets/fig_p52_branch_delay_slot.png)

### 4.7 动态分支预测：BHT、1 位与 2 位预测器（p.56–61）

p.56（Dynamic Branch Prediction）：

- **In deeper and superscalar pipelines, branch penalty is more significant** → 使用动态预测；
- 硬件叫 **branch prediction buffer**，又叫 **branch history table**；
- **Indexed by recent branch instruction addresses**，**stores outcome (taken / not taken)**；
- 执行分支时：**check table, expect the same outcome** → 从 fall-through 或 target 开始取指；
- **If wrong, flush pipeline and flip prediction**（错了就冲刷，并把预测位翻过来）。

**1 位预测器**（p.57）只有两个状态：`History: 1 / Predict: Success` 与 `History: 0 / Predict: Failure`，成功保持、失败翻转。

**1 位预测器的缺点**（p.58）：在循环里会错两次——最后一次跳出时还以为要跳，下一轮第一次进来时又以为不跳。

**2 位预测器**（p.59）：**only change prediction on two successive mispredictions**，要连续两次预测失败才改变方向。状态图有四个状态，比 1 位预测器稳定。p.61 的效果：同一段双重循环，**inner loop branches mispredicted only once**。

![1 位预测器 / BHT 的两个状态（p.57 原页导出）](assets/fig_p57_bht_1bit.png)

![2 位预测器的四个状态：连续两次预测失败才转向（p.59 原页导出）](assets/fig_p59_two_bit_predictor.png)

### 4.8 分支目标缓冲与取指单元（p.62–67）

p.62 列出「指令供给与推测」的四类进阶技术：**increasing instruction fetch bandwidth**、**branch-target buffers**、**specialized branch predictors**、**integrated instruction fetch units**。

p.65–66（Calculating the Branch Target）：

- **Even with predictor, still need to calculate the target address**：预测只解决「跳不跳」，不解决「跳哪里」；
- 取一次目标地址仍有 **1-cycle penalty for a taken branch**；
- **branch target buffer（BTB）** 是 **cache of target addresses**，**indexed by PC when instruction fetched**；
- 命中且预测 taken 时，可以立刻从目标取指。

p.63 的图把流程画成 BTB 表 + IF/ID/EX 判定：用 PC 查 BTB，命中则直接送出 predicted PC；未命中则照常执行，并在确认是 taken branch 时把地址写入 BTB；预测错误则 kill 已取指令、从真正目标重取，并从 BTB 删除该表项；预测正确则 **with no stalls**。

p.67 给出 BTB 的收益：**get instructions at branch target faster**；能一次给出目标处的多条指令（对多发射场景必要）；以及 **branch folding**——可能实现无延迟的无条件跳转，有时也能无延迟地处理条件跳转。

p.64（Integrated Instruction Fetch Units）：一体化取指单元把 **integrated branch prediction**、**instruction prefetch**、**instruction memory access and buffering** 合在一起；在多发射的复杂度下，**instruction fetch as a simple single pipe stage 不再成立**。

![分支目标缓冲：BTB 表与 IF / ID / EX 的判定流程（p.63 原页导出）](assets/fig_p63_branch_target_buffer.png)

---


## 5. 听课重点与易混点

1. **三类冒险一句话记法**：结构 = 部件忙；数据 = 结果还没写回就被用；控制 = 下一条指令还不知道在哪。
2. **转发是「加法」不是「省事」**：讲义原话是 *adding extra hardware to retrieve the missing item early*——转发靠额外硬件通路 + Forwarding unit，不是靠改程序。
3. **转发条件缺一不可**：编号相等（`EX/MEM.Rd = ID/EX.Rs1` 等）、目标寄存器**要写**（`RegWrite`）、目标**不是 `x0`**。
4. **`ForwardA/B` 的取值别记反**：`10` → 来自 **EX/MEM**（新的），`01` → 来自 **MEM/WB**（旧的），`00` → 不转发。
5. **双重冒险只在 MEM hazard 上加 `not(EX hazard)`**：同时命中时优先用最近（EX/MEM）那条。
6. **load-use 是「转发救不了」的典型**：数据在 MEM 末尾才出来，至少停 1 拍；检测要看 `ID/EX.MemRead`，比较的是 **ID 段**的 `IF/ID.Rs1 / IF/ID.Rs2`。
7. **停顿的三件套**：`ID/EX` 控制位清 0（EX/MEM/WB 变 `nop`）、PC 不更新、`IF/ID` 不更新。
8. **控制冒险的代价随「什么时候知道结果」变化**：MEM 才知道 → 冲刷 3 条（3 拍）；把判断搬到 ID → 仍要 1 拍；预测 + 预测正确 → 0 拍。
9. **分支自己也会遇到数据冒险**：前一条 ALU → 停 1 拍；紧前一条 load → 停 2 拍；前第 2/3 条 → 纯转发即可。
10. **静态预测只是「先猜」**：predict not taken 在 RISC-V 里就是先按顺序取下一条；猜错才冲刷并翻转预测位。
11. **1 位预测器的经典缺陷是循环边界**（进出循环各错一次），**2 位预测器靠「连续两次失败才改」**把代价减半。
12. **预测 ≠ 目标地址**：即使预测 taken，也还要算目标地址（taken 分支 1 拍），这才需要 **BTB**。
13. **本讲与第 3 讲不矛盾、是加详**：第 3 讲已经出现 stall / forwarding / bubble，本讲把它变成可实现的判定条件与硬件单元。
14. **停顿时清零 `EX/MEM` 的旧写法已更正**：以本讲 p.28 与老师确认的 `ID/EX` 为准。

---

## 6. 课前自测

> 用法：先合上笔记自答，再点右侧链接回查。括号内为 lec04 的 PDF 页码。

| # | 自测问题 | 对应知识点（点击回查） |
|---|---|---|
| 1 | 三类流水线冒险各是什么？各举一个本讲的例子。 | [§1 §4.0 总览](#1-40-三类冒险总览p2)、[第 3 讲 §1](hardware-03_第03讲_流水线冒险与控制.md#1-三类冒险总览) |
| 2 | 为什么「只有一块存储器」会造成冒险？两种解法分别是什么？ | [§2 §4.1 结构冒险](#2-41-结构冒险p36)、[第 3 讲 §1.2](hardware-03_第03讲_流水线冒险与控制.md#12-结构冒险p69) |
| 3 | 判定「该不该转发」需要哪几类信息？写出 `ForwardA` 的 EX hazard 条件。 | [§3.1 数据冒险的检测](#31-数据冒险的检测把寄存器号沿流水线传下去第-3-讲-p7779p12)、[§3.3 转发条件与 ForwardA/B](#33-转发条件与-forwardabp1519) |
| 4 | 为什么转发还要看 `RegWrite` 和 `Rd ≠ x0`？ | [§3.1 数据冒险的检测](#31-数据冒险的检测把寄存器号沿流水线传下去第-3-讲-p7779p12) |
| 5 | `ForwardA/B = 10` 与 `01` 分别从哪来？为什么不能反？ | [§3.3 转发条件与 ForwardA/B](#33-转发条件与-forwardabp1519) |
| 6 | 三条连续 `add x1, x1, x?` 为什么叫双重冒险？修正办法是什么？ | [§3.4 双重数据冒险](#34-双重数据冒险只转发最近的那一条p2025) |
| 7 | `ld` 后紧跟使用它的指令，为什么要停一拍？这一拍里 PC 与 IF/ID 怎么处理？ | [§3.5 load-use 冒险](#35-load-use-冒险必须停一拍第-3-讲-p82p2628)、[§3.6 停顿的硬件动作与 bubble](#36-停顿的硬件动作与-bubble第-3-讲-p8085p28) |
| 8 | load-use 的检测式里为什么用 `ID/EX.MemRead` 和 `IF/ID.Rs1/Rs2`？ | [§3.5 load-use 冒险](#35-load-use-冒险必须停一拍第-3-讲-p82p2628) |
| 9 | 带冒险检测的数据通路里，Hazard detection unit 的输出是哪两个写信号？它怎么插入 bubble？ | [§3.7 带冒险检测的数据通路](#37-带冒险检测的数据通路p29) |
| 10 | 停顿为什么「必须要有」？编译器又能帮什么忙（前提是什么）？ | [§3.8 停顿与性能](#38-停顿与性能数据冒险小结p3031) |
| 11 | 分支结果在 MEM 才知道时要停几个周期？为什么要「冲刷」？ | [§4.1 问题：下一条指令是哪一条](#41-问题下一条指令是哪一条p3235)、[§4.2 停顿的代价](#42-停顿的代价3-个时钟周期p3536) |
| 12 | 把分支判断搬到 ID 级需要加哪两个硬件？搬早之后为什么还是有 1 拍停顿？ | [§4.3 把判断与目标地址提前到 ID 级](#43-把判断与目标地址提前到-id-级p3738)、[§4.4 分支的数据冒险](#44-分支的数据冒险1-拍--2-拍p3943) |
| 13 | 分支的「数据冒险」有哪三档代价？各对应什么情形？ | [§4.4 分支的数据冒险](#44-分支的数据冒险1-拍--2-拍p3943) |
| 14 | predict not taken 具体「预测」的是什么动作？猜错时发生什么？ | [§4.5 分支预测](#45-分支预测predict-not-takenp4447) |
| 15 | 延迟槽在分支失败 / 成功时分别发生什么？RISC-V 为什么不用它？ | [§4.6 延迟槽与代码调度](#46-延迟槽与代码调度p4855) |
| 16 | BHT 按什么索引、存什么？1 位预测器在循环里为什么错两次？ | [§4.7 动态分支预测](#47-动态分支预测bht1-位与-2-位预测器p5661) |
| 17 | 2 位预测器的状态迁移规则是什么？比 1 位好在哪里？ | [§4.7 动态分支预测](#47-动态分支预测bht1-位与-2-位预测器p5661) |
| 18 | 有了分支预测，为什么还需要 BTB？BTB 命中时能省掉什么？ | [§4.8 分支目标缓冲与取指单元](#48-分支目标缓冲与取指单元p6267) |

### 6.1 关联知识点

- **与第 3 讲（直接续接）**：本讲的检测式几乎逐条对应第 3 讲 [§4.1 数据冒险如何检测](hardware-03_第03讲_流水线冒险与控制.md#41-数据冒险的检测把寄存器号沿流水线传下去p7779) 与 [§4.2 load-use](hardware-03_第03讲_流水线冒险与控制.md#42-load-use-冒险必须停一拍p82)；第 3 讲的 stall / bubble 是本讲 [§3.5](#35-load-use-冒险必须停一拍第-3-讲-p82p2628) 与 [§3.6](#36-停顿的硬件动作与-bubble第-3-讲-p8085p28) 的前身。
- **与第 2 讲（上游）**：本讲的结构冒险对应 [第 2 讲 §2.9 访存冲突与哈佛结构](hardware-02_第02讲_流水线概念分类与性能评价.md#29-访存冲突与哈佛结构p47讲义)；所有冒险都建立在 [第 2 讲 §4.1 五个阶段（p.62）](hardware-02_第02讲_流水线概念分类与性能评价.md#41-五个阶段p62讲义) 之上。
- **与第 5 讲（下游）**：多发射下结构冒险形态改变，同包内无法转发、load-use 仍是 1 拍延迟，见 [第 5 讲 §5.3 多发射](hardware-05_第05讲_非线性流水线调度与多发射.md)。
- **与第 6 讲（下游）**：异常冲刷与控制冒险复用同一套流水线冲刷硬件，见 [第 6 讲 §6.1 异常与中断](hardware-06_第06讲_异常软硬件接口与操作系统简介.md)。
- **本讲内部的三条线**：数据冒险（[§3.1](#31-数据冒险的检测把寄存器号沿流水线传下去第-3-讲-p7779p12) → [§3.2](#32-转发的判据p1014) → [§3.3](#33-转发条件与-forwardabp1519) → [§3.4](#34-双重数据冒险只转发最近的那一条p2025) → [§3.5](#35-load-use-冒险必须停一拍第-3-讲-p82p2628) → [§3.7](#37-带冒险检测的数据通路p29)）；控制冒险（[§4.1](#41-问题下一条指令是哪一条p3235) → [§4.3](#43-把判断与目标地址提前到-id-级p3738) → [§4.5](#45-分支预测predict-not-takenp4447) → [§4.7](#47-动态分支预测bht1-位与-2-位预测器p5661) → [§4.8](#48-分支目标缓冲与取指单元p6267)）。
- **讲义原件**：`../lec/lec04-2026.pdf`（67 页）；课程索引见 [`00_索引.md`](00_索引.md)。

---

## 7. 来源、页码对照与待确认

**来源**：`../lec/lec04-2026.pdf`（Computer Systems II，浙江大学，主讲 卢立 Li Lu），第 4 讲全部 67 页（§4.0–§4.3）。

**页码对照**：

| 内容 | 页码 |
|---|---|
| §4.0 三类冒险总览 | p.2 |
| §4.1 结构冒险（问题、单存储器例子、解法） | p.3–6 |
| §4.2 数据冒险（动机、检测、转发条件、双重冒险、load-use、数据通路、小结） | p.7–31 |
| §4.3 控制冒险（冲刷、3 拍代价、搬到 ID、分支数据冒险、预测、延迟槽、动态预测、BTB） | p.32–67 |

**讲义图片导出清单**（`assets/`，均为讲义原页，非自绘）：

| 文件 | 页码 | 内容 |
|---|---|---|
| `fig_p4_structural_hazard.png` | p.4 | 结构冒险：单存储器，4 条 `ld` 的 IF 与 MEM 争用（每段 200 ps） |
| `fig_p5_structural_hazard_solution.png` | p.5 | 结构冒险的解法：指令存储器与数据存储器分开同时工作 |
| `fig_p9_data_hazard_forwarding.png` | p.9 | 转发的基本动作：`add` 的 ALU output 直接送到 `sub` 的 EX |
| `fig_p11_dependencies_forwarding.png` | p.11 | 依赖与转发：`sub / and / or / add / sd` 的时空图与转发路径 |
| `fig_p14_forwarding_paths.png` | p.14 | 转发通路：Forwarding unit、ForwardA / ForwardB、`EX/MEM.Rd`、`MEM/WB.Rd` |
| `fig_p25_datapath_forwarding.png` | p.25 | 带转发的数据通路（标注 `IF/ID.Rs1/Rs2/Rd`、`EX/MEM.Rd`、`MEM/WB.Rd`） |
| `fig_p26_load_use_stall.png` | p.26 | load-use 数据冒险：need to stall for one cycle |
| `fig_p29_datapath_hazard_detection.png` | p.29 | 带冒险检测的数据通路：Hazard detection unit + Forwarding unit |
| `fig_p34_branch_flush.png` | p.34 | 分支结果在 MEM 才知道：冲刷已取指令（set control values to 0） |
| `fig_p36_stall_on_branch.png` | p.36 | 分支停顿时空图：Branch taken / untaken 对照 |
| `fig_p52_branch_delay_slot.png` | p.52 | 分支延迟槽的时空图（失败时空转、成功时填入目标指令） |
| `fig_p57_bht_1bit.png` | p.57 | Branch History Table：1 位预测器的两个状态 |
| `fig_p59_two_bit_predictor.png` | p.59 | 2 位预测器的四个状态与迁移条件 |
| `fig_p63_branch_target_buffer.png` | p.63 | 分支目标缓冲：BTB 表与 IF / ID / EX 判定流程 |

**待确认清单**：

1. **停顿时要清零的是哪一级的流水寄存器？（已向老师确认）** 本讲 p.28 写 **Force control values in `ID/EX` register to 0**，而第 3 讲 p.80–82 写的是 `EX/MEM` register。确认结论：清零的是 EX 这一级所需的那组控制信号，也就是把 `ID/EX` 流水寄存器清 0，使 EX / MEM / WB 三段都做 `nop`；以本讲 p.28 的 `ID/EX` 为准，第 3 讲那页的 `EX/MEM` 是旧写法。
2. **「3 个时钟周期」与时空图的口径不一致**：p.35 说分支停顿浪费 **3 clock cycles**，而 p.36 的表里 taken 情形是 `Object` 停 **2 拍**、p.43 的「优化后」只停 **1 拍**、p.46 的图里 `i+1` 连停 **4 拍**。四页的前提（分支结果在哪一级确定、是否把判断提前）不同，但页面本身没有写明前提，待确认。
3. **同一主题的幻灯片在讲义中反复出现且逐次加详**，本笔记按小节做了合并，页码在正文与上表中保留：§4.2 的双重冒险 p.20 → p.21 → p.22 与转发条件 p.15 / p.18 / p.19 / p.23 / p.24；§4.3 的「Reducing Branch Delay」p.45 与 p.51；p.31 与 p.55 均为 Summary / Review 页。
4. **p.21 的措辞**「Such an exception should be added into MEM hazards!」比较口语（指双重冒险要在 MEM hazard 上加例外），按原文记录；其正式写法见 p.23 / p.24 的条件式。
5. **p.13 用逗号连接** `EX/MEM.RegWrite , MEM/WB.RegWrite`（同页第二行用的是 `≠`），按上下文应是「两者都要求成立」，疑为板书简写，待确认。
6. **p.53 的 Code Scheduling 图**（画面为 `U B U / abD …` 一类字母块）为示意图，PDF 文本层无法可靠转写，本笔记只按 p.54 的时空图说明其含义（把有用指令填进延迟槽）。
7. **p.48 的 PC 相对分支**写作 `40+16*2=72`，即立即数按 2 字节为单位缩放；RISC-V 实际实现里分支立即数本身已左移 1 位，这里的 `*2` 与讲义原文一致，按原文记录（第 1 讲 §4 指令格式可对照）。
8. **p.44 / p.47 的「predict not taken」**与 p.45 / p.51 的「predict branch taken / untaken」是同一组选项的两种表述，讲义未说明 RISC-V 的默认预测器到底是哪一档（p.44 说 can predict not taken），待确认。
