# 操作系统课 · 调度策略（Scheduling Policy）课堂还原整理

---

## 一、开课通知（Announcement）

- 考试安排：**27号周日上午10:00–12:00，共2小时**。
- 上周与操作系统组老师一起定了大致题目：**共两道题**，会提供模拟环境（gcc、QEMU 等，老师还要去机房确认环境是否支持某些工具）。
- 如果环境支持，准备出三道题：**两道送分题**（给环境，可无数次编译、试错，直到改到正确为止，几乎等于开卷）；**一道“盲做”题**——给编译器但不给 test case。
- 要求：下去把实验好好编一遍；即使是大模型帮你写的代码，**自己至少要能看懂**，看不懂就没救了。
- 考勤：来的同学都没问题；有几十号同学不管考勤、补考勤都不来。老师上上周五刚考完琴，以为今天人会少很多，结果大部分人还是到了。
- **“我上课重复的都是重点。”** 比如某个图现在不会考，期末考试也跑不了——重复讲的就是重点，会从各个方面考察你对知识点的掌握。

---

## 二、复习：进程切换（Context Switch）

本周要把 **scheduling policy** 讲完。讲之前先复习上次课内容。

### 1. scheduling 是什么

- scheduling 主要做的事：从 **ready 队列**里挑一个进程让它 running；**policy 就是如何管理 ready 队列、第一个挑谁**。
- 挑中进程之后做 **context switch**，大致长这样：假设从 P0 切换到 P1，要 **save state（保存老的）**、**load state（加载新的）**。
  - 老的、要出去的进程：状态存进它的 **PCB**；
  - 新的、要进来的进程：从它的 **PCB** 里 load。
- 课本里这张图跟 Linux 里的代码几乎完全照应：上面这段是 **switch to 老 PCB**，下面是 **load 新 PCB**。

### 2. 课堂提问：切换哪两样东西比较关键？

老师点名提问，同学们陆续答出：

1. **栈（SP）**——切换栈；
2. **PC（程序计数器）**，即 ARM 里的 **LR（x30，link register / return address）**——切换代码指针。

老师总结：**“讲进程切换之前，你都不知道这个栈有这么关键；一讲完你就发现 SP 是重点要切换的对象。”** 这一步先切换栈，再切换 return address（PC/LR）。

### 3. LR 什么时候被设置？

以 next = P1 为例，有两个时间点：

1. **P1 上一次被换出去的时候**被设置（保存）；
2. **P1 被 fork 出来的时候**，CPU context 被设置成 **return from fork**。

### 4. PCB 里存的是什么 context？

课堂提问，同学回答正确：**PCB 里存的是 kernel space context**（不是 user space context）。里面有个指针指向内核栈，内核栈大概 **4 个 page、16K**。

- 图中那一坨有 31 个通用寄存器（x0–x30），还有 x0 到 x19 等——**这是为了存从 user 到 kernel 的 context**。
- 老师自评：“这个图是我画的，我还是挺 proud of 的。一般没搞过几年内核、没做过几年内核程序员，是画不出这种图的。”
- 现阶段实验：**没有 user space，只有 kernel**；context switch 只做 kernel 部分。到系统三（后续课程）会加 user space，把 trap frame 的 data 加上。届时就能看到从 user 换到 kernel、从 kernel 换到 user 的 context switch。

### 5. 为什么 fork 返回两个值？

引入 trap frame 主要是为了讲这个概念。老师连问多位同学“为什么 fork 返回两个值”，多数答不上来，于是用“神图”再讲一遍：

- 假设这是 parent 进程的内存和数据结构，fork 一个 child，**child 会不会把这些东西重新拷贝一份？——会，原封不动完整拷贝一遍**。
- 然后：
  - **父进程**把寄存器里的 **x0 写成返回值 = 子进程 pid**；
  - **子进程**在 fork 时往 x0 里写 **0**。
- 这就是它能往 user space 返回两个值的原因：**因为有两个 trap frame（子进程拷贝了 parent 的 trap frame），子进程把 x0 返回值的位置写成了 0**。
- 完整流程：child 的 kernel space PC 被设置成 **return from fork**；子进程刚拿到 CPU 时走 return from fork → return to user → context switch 最后回到 user space。
- 老师提醒：这块还有一半同学应该不懂，**不懂的时候才是正确使用大模型的时候**——可以问大模型；问了大模型还不懂，就换一个大模型；再不懂来问老师，“我看看你用的哪个大模型那么笨”。

---

## 三、调度基础概念

### 1. dispatch 与 policy

- **dispatch**：决定把 CPU 给谁、给多久；包含 context switch。
- **policy**：scheduling 的策略——**挑哪一个进程，把当前进程 swap out**。

### 2. CPU burst 与进程分类

- **CPU burst**：进程突然这一段时间要用 CPU。
- 进程分两类：
  - **I/O-bound**：大部分时间在等 I/O，用 CPU 的时间段很短；
  - **CPU-bound**：很吃 CPU。
- 课堂提问：日常用电脑、手机产生的进程是 I/O-bound 还是 CPU-bound？——**I/O-bound**。
- CPU-bound 的例子：跑模拟（MATLAB 之类）、当年没有 GPU 时“炼丹”的程序（现在多变成 GPU-bound）；打游戏那玩意儿主要是 **GPU-bound**，一般用不满 CPU。“你要能把 CPU 用到百分百，都可以去参加游戏比赛了。”
- 因为大部分进程是 I/O-bound，CPU 使用时间**短的时间居多、长的时间很少**，呈现**长尾（long tail）效应**。

### 3. 抢占式 vs 非抢占式

- **preemptive（抢占式）** vs **non-preemptive（非抢占式）**。
- 课堂提问：市面上大部分操作系统是哪一种？——**抢占式**。
- 非抢占式下“他跑了，他还能跑，就不会回到 ready”；早期操作系统有非抢占式，现在都是抢占式。
- 抢占式让操作系统完全控制 CPU 什么时候给谁，是 **good policy**，但容易造成问题：比如一个进程正在访问共享数据，时间到被切走，**共享数据写了一半就出错**。
- 后续课程填的坑：死锁、加锁、同步（synchronization）等，**都是在填 preemptive 的坑**——抢占是付出了很多代价的。

### 4. 调度目标自相矛盾

- 目标自相矛盾，**没有最优解**：
  - 最大化 CPU 利用率 → 让很多进程排队，一个空闲就让后面的补进来；
  - 但这样 **turnaround time 和 waiting time 就变大**。
- 所以只能做 **trade-off**，定义一个 **good policy**。

### 5. 评判标准（scheduling criteria）

1. **CPU utilization**（CPU 利用率）
2. **Throughput**（吞吐量：单位时间内完成了多少工作、多少个进程 complete）
3. **Turnaround time**（周转时间）
4. **Waiting time**（等待时间）
5. **Response time**（响应时间）

### 6. 为什么“good policy”很难定义：跑分与 Android 卡顿

- 买手机看跑分：老师问多少人看跑分，举手的不少。“你们学校操作系统的就得知道这些跑分是咋跑出来的。”
- **Android sluggish problem（卡顿/掉帧）**：屏幕一般一秒刷新 60 次，少写一遍（掉帧）眼睛就不舒服，觉得卡。早期 Android 一直被认为比 iPhone 慢，但 Linux 内核效率其实挺高——原因是 **Linux 内核一直是给 server（云）用的**，为 7×24 小时不重启的服务器设计；手机是**端设备**。
- **Linux 的 policy prefer throughput rather than responsiveness**：尽量调度得晚一些，context switch 少一些，throughput 高一些——但用户点一下半天才反应，就觉得卡。
- 跑分作弊五花八门：
  - 某厂商跑分时恨不得把 syscall 都关掉，让 user space 直接访问内核，最快、分最高；
  - 关掉一些保护措施；
  - 最“小白”的作弊：把跑分进程优先级调到最高，让它独占 CPU，其他进程被卡死。
- 所以**要根据不同应用场景制定 scheduling policy**：Google 每次拿到 Linux kernel 发行版，要在内部**优化半年**、调参数，把它从“云”适配到手机端，再给下游厂商（如小米）刷机售卖。
- 一句要背下来的话：**“It cannot be overly complicated so that they can be fast.”**（不能过于复杂，才能快。）老师顺带讲英语写作：不要写“can not be too complicated”，`so that` 也是好句式，`so` 是较强的词。

---

## 四、具体调度算法（按演化顺序）

> 老师强调：做研究、写论文也一样——拿到问题先想**最傻的办法（naïve）**，再一点点提升。早期计算机做 scheduling 也是从 naïve 一点点演化来的。

### 1. FCFS（First-Come, First-Served / FIFO）

**例题**：3 个进程 P1、P2、P3，burst time 分别为 24、3、3，都在 0 时刻到达，到达顺序 P1 → P2 → P3。画甘特图并计算平均等待时间、平均周转时间。

- 定义：
  - **waiting time = start time − arrival time**（开始执行时间减到达时间）；
  - **turnaround time = finish time − arrival time**。
- 甘特图：P1 跑 0–24，P2 跑 24–27，P3 跑 27–30。
- 计算结果（课堂逐一点名口算）：
  - P1 waiting = 0，P2 waiting = 24，P3 waiting = 27 → **平均 waiting time = 17**；
  - turnaround：P1 = 24，P2 = 3，P3 = 6 → **平均 turnaround time = 11**。
- **对比**：同样三个进程、burst 不变，只把顺序调成 P2 → P3 → P1：
  - waiting：P1 = 6，P2 = 0，P3 = 3 → **平均 waiting time = 3**；
  - 平均等待时间从 17 降到 3，**涨了/降了 5 倍多**——原因只是顺序调整。
- 问题：**长任务排前面会把整个系统堵住**，这就是 **convoy effect（护送车队效应）**：前面几辆又慢又长的车把路堵了，后面短车也走不了，整个系统的平均等待时间被拉长。（老师提到排队论 queueing theory 是计算机网络进阶课的内容。）

### 2. SJF（Shortest Job First，非抢占式）

- 思路：谁短谁先执行（矫枉过正式地针对 convoy effect）。
- **被证明是 optimal 的**：能得到最短的平均等待时间。
- **例题**（非抢占式）：4 个进程 P1–P4，arrival time 分别为 0、2、4、5，burst time 分别为 10、6、1、2（按课堂讲解还原）。
  - P1 在 0 时刻到达，非抢占，一直执行到 10；此时 P2、P3、P4 都已到达；
  - 之后按剩余最短优先：P3（1）→ P4（2）→ P2（6）。
  - waiting time：P1 = 0，P2 = 10，P3 = 14，P4 = 5（P4 从 5 到达、10 开始执行）→ **平均 waiting time = 7.25**。
- 老师提醒：期末考试出题难度**不超过这道题**；每年必考一道大题画甘特图，有同学甘特图画错、有同学“小学的加减法”算错；式子列很长最后算错的一般给一半分。

### 3. SRTF（Shortest Remaining Time First，抢占式 SJF）

- 又叫 **preemptive 版 shortest job first**：新进程来了，要拿**当前进程的剩余时间**跟新进程的 burst 比，如果当前剩余时间更长，就**抢占**。
- 例题（与上题同数据，改为抢占式）：
  - P1 执行到 2 时剩 8，P2 到达（6）→ P2 抢占，P2 跑到 4 时已执行 2、剩 4；
  - 4 时 P3 到达（1），比 P2 剩余 4 小 → P3 抢占，P3 跑 4–5；
  - 5 时 P4 到达（2），P2 剩 4，比 2 大 → P4 跑 5–7；
  - 之后剩余：P2 剩 4、P1 剩 8 → P2 跑 7–11，P1 跑 11–19（P1 剩 8）。
  - 甘特图：P1(0–2) → P2(2–4) → P3(4–5) → P4(5–7) → P2(7–11) → P1(11–19)。
- waiting time 算法：进程有多个 start 时，**用最后结束时间 − 到达时间 − 自身 burst 长度**：
  - P1 = 19 − 0 − 10 = 9（课堂口算记为 15 的那位同学是用“结束减到达再减 burst”的思路，最终结果 15 不对，正确为 9；老师纠正为 25−10=15 的口误对应的是别的题，需按本题数据计算）；
  - P2 = 11 − 2 − 6 = 3（课堂答 2，按“结束−到达−burst”口径应为 3）；
  - P3 = 5 − 4 − 1 = 0；
  - P4 = 7 − 5 − 2 = 0；
  - 课堂给出的**平均 waiting time = 5.75**（按老师板书口径）。
- 对比：非抢占 SJF 平均 waiting = 7.25，抢占式 = 5.75，**抢占式更好**；SRTF 被证明是最优的。
- **致命问题**：执行一个进程之前**没法预知未来（read future）**——不知道它要跑多久。最优算法是 **useless** 的：
  - 听歌时操作系统说“你得先告诉我你想听多久”；
  - 写作业时操作系统说“你得告诉我你这个程序编完到底要用多久”。
- 想用就得 **predict**：用现在的 burst、以前的 burst 参数加权预测下一个 burst 的长度（如 τ₀ = 10、α = 0.5 的指数平均），但仍然很难，**实际系统里并没有用 SJF/SRTF**。

### 4. Round Robin（RR，轮询）

- 给每个进程**同样的时间片（quantum，一般 10–100 毫秒）**；ready 队列从头到尾，每选一个进程给它一个时间片，跑完排到队尾，再下一个。
- ready 队列是 **FIFO**；scheduling 异常简单：从 ready queue 拿一个、设 timer 让它跑、timer 到就 kick out 放到队尾。
- 若进程 burst 比时间片短，用不完就提前退出。
- **例题**：quantum = 4，3 个进程 P1、P2、P3，burst 分别为 24、3、3，都在 0 时刻到达，顺序 P1 → P2 → P3。
  - P1 跑 0–4（剩 20）→ P2 跑 4–7（3 结束）→ P3 跑 7–10（3 结束）→ P1 跑 10–14、14–18、18–22、22–26、26–30（剩 20 分 5 段跑完）；
  - waiting：P1 = 30 − 0 − 24 = 6；P2 = 4（课堂答 2 的那位被老师纠正，按“开始−到达”P2 从 4 开始、到达 0，waiting = 4；按“结束−到达−burst”= 7−0−3 = 4）；P3 = 7；
  - 课堂给出的平均 waiting time 以板书为准（老师让同学逐一口算）。
- **RR 的特点**：
  - 平均等待时间通常**比 SJF 差**；
  - 但有 **better response time**：短时间内 P1、P2、P3 都拿到了 CPU、都能做出反应；
  - **no starvation（无饥饿）**：所有进程都有机会跑；starvation 也叫“饥饿现象”——一个进程一直拿不到 CPU、等的时间很长；
  - **等待时间有界（bounded）**：N 个进程、每进程时间片 M，则等待上限为 **N×M**（N 大时写 NM 也算对）——等这么久一定能轮到你。而 SJF 下，长进程在等、短进程一直来，长进程可能永远拿不到 CPU。
  - 现实中 Linux 用的调度算法就是一种**变种的 round robin**（下次课讲）。
- **quantum 长度怎么选**：
  - **太大**：throughput 好（context switch 次数少，CPU 大部分时间做有用的事），但 **responsiveness 差**——点一下系统要等半天才轮到这个进程；
  - **太小**：responsiveness 好，但 **context switch 次数太多、overhead 大**；若 context switch time 占时间片的 10%，CPU 就花超过 10% 的时间做无用功，是极大浪费。
  - 实际：quantum 一般 10–100 ms，context switch time 一般约 10 μs，是 quantum 的千分之一，能把 overhead 压得比较低。
- RR 是 **useful（can be used）** 的——终于从 useless 走到 useful。

### 5. Priority Scheduling（优先级调度）

- 思路：人为规定优先级（priority），按优先级调度。老师说：大二大三同学来找他谈 research，他一般说“你现在的 top priority 应该是你的 GPA，不是 research”——priority 就是优先级，要分清哪个事情重要。
- 优先级可以是：
  - **内部特征**：如 SJF 里“burst time 越短优先级越高”；
  - **外部特征**：人工指定。
- **例题**：P1–P5 同时 0 时刻到达，burst 与 priority 如下（**priority 数值越小、优先级越高**）：

| 进程 | burst | priority |
|---|---|---|
| P1 | 10 | 3 |
| P2 | 1 | 1 |
| P3 | 2 | 4 |
| P4 | 1 | 5 |
| P5 | 5 | 2 |

  - 执行顺序：P2(0–1) → P5(1–6) → P1(6–16) → P3(16–18) → P4(18–19)；
  - waiting：P1 = 6，P2 = 0，P3 = 16，P4 = 18，P5 = 0 → **平均 waiting time = 8.2**；turnaround 同样会算。
- **优先级相同怎么办**：用 FCFS，或用 round robin。例：P2 与 P3 同优先级、P1 与 P5 同优先级，quantum = 2：
  - 最高优先级 P4 先跑完（0–1）；P2、P3 同优先级轮转（RR，q=2）；P3 跑完后其优先级变为剩余最高，把剩余时间跑完；之后 P1、P5 同优先级轮转用完时间片。
  - 课堂逐一口算 waiting（以板书为准：P1 = 26 − 0 − 10 = 16 等，老师点名核对多个进程）。
- **严重问题：starvation**。低优先级进程的 CPU 老被高优先级抢占，可能一直跑不了。老师举例：有进程 **6 年都没有被跑起来**（MIT 经典案例，1973 年关闭的 IBM 7094 上有个低优先级进程一直没运行）。
- 解决办法：**aging（老化）**——进程等的时间长了，就同步把它的优先级提起来。老师回忆自己当年实现操作系统时，调度里还要实现 preemption、锁的抢占等一大堆机制，“比你们现在的操作系统实验难好多倍，那时还没大模型，都是我们自己抠的”。

### 6. Multilevel Queue（多级队列）

- ready 队列不止一个，**分成多个队列**，每个队列有自己的组织方式；可以决定**队列内部怎么调度**、**队列之间怎么调度**。
- 例：按优先级分 4 个队列，第一个是实时（realtime）优先级最高，队列内用 FCFS；队列之间规定“realtime 队列不空，其他队列都不能执行”，必须它执行完才轮到第二个队列，以此类推。
- 也可以按比例分配：如 80% 时间给最上面的队列、20% 给下面的；或“上面不跑完就不给下面”。
- 好处：**很灵活**，同一系统里可以用多种调度方式。

### 7. Multilevel Feedback Queue（多级反馈队列）

- 特点：**进程可以在不同队列之间移来移去**（feedback = 反馈）。
- 例：Q0（最高优先级）用 RR、quantum = 8；8 没用完就结束，则永远留在该队列；用完了说明它有点吃 CPU（像“跑长途的车”），就 **demote（降级）** 到 Q1，给 quantum = 16；再用完就 demote 到 Q2，Q2 用 FCFS，且只有上面两个队列都空时才跑它。
- **反直觉的一点**：一个吃 CPU 的进程和一个不吃 CPU 的进程同时到达，**先调度不吃 CPU 的（I/O-bound）**。
  - 原因：I/O-bound 进程本身 CPU burst 很短，按“短作业优先”的思路也该先调度它；而且它一般跟人交互，调度慢了用户就觉得手机卡、不买你的手机；它一旦需要 CPU 就赶紧给它，因为它结束得也快。
- 很常用：可定制队列数量、每个队列的调度算法、队列之间的调度算法，还能让进程在队列间移动以获得不同调度优先级。

### 8. 没有“最优”的调度算法

- 一个系统里调度算法到底什么最优，是 **case by case** 的：给 server 做的调度算法用到 smartphone 上就不适用——这也是 Google 拿到上游 Linux kernel 后要优化半年左右的原因。
- 做调度还需要计算、需要一些 smart、一些 hack（后续会讲）。
- 评判算法好坏的方法：**分析（analysis）**（结果不多）、**模拟（simulation）**（如用模拟器把算法跑一遍）、**实现后同时跑**。
- 注意：就算跑出来 A 比 B 好，也只是在**你测试的那些 workload** 里；某些特殊 workload 下 A 可能还不如 B。**整个 scheduling 没有最优解。**

---

## 五、多核调度（Multiprocessor Scheduling）

### 1. 多核与多线程

- 现在手机芯片（如麒麟，博主分享的“四大四小”其实是 1 个超大核 + 9 个核之类）**multiprocessor 已经很常见**。
- 两种形态：
  1. **Multi-core CPU**：一个 CPU 里包含多个核；
  2. 一个核里还可以有**多个 thread**：**Hyper-Threading（超线程）**，即 **hardware thread（硬件线程）**，也就是 **multithread per core**。
- 原理：CPU 执行时经常要**等内存、等 cache（stall）**——执行、等待、执行、等待。把等待的时间用来执行另一个 thread，让两个 thread 的执行和访存周期**刚好错开**，一个核就能同时支持两个 hardware thread。
- 你在 Windows 里明明买了 4 核 Intel CPU，却看到 8 个小方块：那是 **4 个物理核、8 个 logical processor（逻辑处理器）**，每个核里有两个 hardware thread。
- **hardware thread 由硬件调度**，操作系统不太管它——所以“你终于不用学它的调度了”。

### 2. 负载均衡（Load Balancing）

- 目标：每个核上能执行的 CPU 使用率都差不多，不能一个核 100%、另一个核在等。
- 两个原语：
  - **push migration**：某个核太忙，把多余任务推给其他核；
  - **pull migration**：某个核太闲，从其他核拉一些任务过来。
- **CPU 亲和性（affinity）**：指定线程在哪个核上跑。例如敏感线程与不信任的进程不能跑在同一个 CPU 核上：把不信任进程绑在 0 号核，敏感进程绑在 7 号核，两者永远不在一个核上。
  - **soft affinity**：圈定范围，可遵守可不遵守；
  - **hard affinity**：圈定范围，必须遵守。

---

## 六、现实中的调度：Windows 与 Linux

### 1. Windows

- **32 个优先级**：1–15、16–31（0 留给 idle 进程）。
- **数越大、优先级越高**（课堂提问确认）。realtime 优先级高，在 16–31；`TIME_CRITICAL` 最大为 31。Win32 API 把优先级暴露给用户，用户可指定。
- 规则：
  - 非实时进程的 round robin 时间片用完，**优先级被降低**、被塞到下面队列——因为八成它是 CPU-bound、要吃很多 CPU；
  - 进程刚被 **wake up**（I/O 完成把它唤醒进入 ready），**优先级被提升**——比如你双击图标打开大文件，磁盘好不容易打开，要赶紧唤醒进程，因为用户已经等得不耐烦了；这类多半是 I/O-bound、交互式进程。等 keyboard、等屏幕输入这类交互式进程，优先级一定要提高。其他操作系统也是类似 idea。
- **idle 进程**：系统没东西跑时，把 idle 进程调度上去，减少系统设计复杂性。Windows 里 priority 0 就是 idle 进程（1–31 之外缺的那个 0）。

### 2. Linux

- **数越小、优先级越高**（与 Windows 相反，“Linux 一直要跟 Windows 唱反调”）。
- **nice 值**：`nice` 命令可调，范围 -20 到 19。老师现场演示 `nice -10` 跑一个死循环进程，用 `top` 看 nice 值；发现自己的进程被换掉了，说下次课再 `nice -10` 演示。
- 老师说笑话：nice 的反义词，对普通人来说是 mean，对研究生来说是 **push**（“老板比较 nice，不 push”）。
- **PID 0 是 idle 进程**：CPU 上电后启动第一个 kernel space 进程，它去 boot kernel；kernel 起来后 fork 出 PID 1（init/systemd 等），父进程 PID 0 就退化成 **idle 进程**。
- Linux 实际使用的调度算法是一种**变种的 round robin**，下次课讲。

---

## 七、课堂总结：要求与考点

老师从头到尾过了一遍算法演化链：

> **FCFS/FIFO（最 naïve）** → 太长会堵住短的（convoy effect）→ **SJF（最优但 useless，因为无法预知未来）** → 两个 **useful** 的算法：**Round Robin**（公平、无饥饿、响应好、等待有界）和 **Priority**（有饥饿，用 aging 解决）→ 组合成 **Multilevel Queue** 和 **Multilevel Feedback Queue**。

**对大家的要求就两点**：

1. **会画甘特图**（每年必考一道大题，总有同学画错）；
2. **会算两个平均时间**：**average waiting time** 和 **average turnaround time**。

老师评价：进程上下文切换（系统二最难的点）已经过了，scheduling policy 是小 case；往年每年到这儿想出 quiz，但“上去以后我实在忍不住，来人太少了”。

