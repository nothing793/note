# 密码学基础 · 笔记

「密码学基础」复习笔记的 Markdown 原件与配图。站点构建时会把本目录复制到生成目录，修改内容请改这里的文件，不要改生成副本。

## 目录内容

| 文件 | 主题 |
|---|---|
| `00_索引.md` | 入口：序言、覆盖范围、教材映射、文件列表、阅读顺序、维护记录 |
| `01_导论与密码学原则.md` | 密码学问题、Kerckhoffs 原则、密码系统要素、可证明安全、MPC 与 ZKP |
| `02_完美保密与一次性密码本.md` | 香农安全、完美安全、等价证明、Shannon 定理、OTP |
| `03_单向函数与伪随机生成器.md` | PPT、OWF 三档、大数分解、EAV、计算不可区分、PRG、PRG 的结构（稀疏结构与相邻种子反例） |
| `04_多消息安全与IND-CPA.md` | reuse、确定性加密的缺陷、IND-CPA、LR-CPA、hybrid argument |
| `05_伪随机函数与伪随机置换.md` | PRF 定义、PRF ⇒ PRG、PRF ⇒ IND-CPA、PRP、GGM 树、ECB / CBC / OFB / CTR、PRF 的输入结构 |
| `06_消息认证码MAC.md` | MAC 语法、EUF-CMA 与强不可伪造、PRF 定长 MAC、任意长消息的四次尝试、CBC-MAC、变长拼接攻击、长度前置修复 |
| `07_CCA安全与认证加密.md` | PKCS#7 padding oracle、IND-CCA 定义、AE 与不可伪造性、Encrypt-then-MAC、New Value 游戏与完整归约 |
| `08_哈希函数与Merkle-Damgård结构.md` | 哈希函数入门、抗碰撞与密钥化哈希族、MD 结构、生日攻击 |
| `09_数论基础与密码学硬假设.md` | 数论、Miller–Rabin、Factoring / RSA / DL / DDH |
| `10_密钥交换与Diffie-Hellman.md` | 密钥分发、KDC、DH、MITM |
| `11_公钥加密与ElGamal.md` | 公钥加密、RSA、Padded RSA、ElGamal |
| `12_习题一_OTP缺陷与OWF-PRG关系.md` | 作业一与解答 |
| `13_考试范围与复习要点.md` | 期末范围、复习大纲、历年卷回忆 |
| `14_期中试卷_25秋冬.md` | 25 秋冬期中卷转录与考点对照 |
| `assets/` | 配图，相对路径引用 |

## 资料来源

1. **课堂记录（主要来源）**：`../class_documentation/class_documentation.md`。`01`–`04` 与 `05` 的 PRF 部分按 11-02 前的课堂记录校准；`05` 的 PRP、GGM 与工作模式按 11-16 课堂记录重写；`06` 的 §1–§6.2 按 11-23 课堂记录重写，§6.3–§6.6 按 11-30 课堂记录重写；`07` 的 §1–§2 与 CCA 的课堂方向按 11-30 重写，§3–§5 按 12-07 重写，§6 按 12-14 补完（New Value 游戏与完整 CCA 归约）；`08` 的 §1 按 12-14 重写（哈希函数入门、抗碰撞与密钥化哈希族）。需要查原话时看 `../class_documentation/origin/` 中对应日期的课堂记录或原始转写。
2. **教材（核对用）**：Katz & Lindell, *Introduction to Modern Cryptography*（2007 年第 1 版），即 `../Introduction_to_Modern_Cryptography.pdf`。用于核对定义、定理编号和课堂没有展开的构造。
3. **延伸内容与 08（§2–§4）、09–14 篇**：`06` §6.5 的 ECBC-MAC、Hash-and-MAC，`07` §4.4 的理想预言机模型、§5.4 与 §6.6 的教材定理骨架，仍是教材/早期笔记的延伸，已在正文标注；`08` 的 §2–§4（Merkle–Damgård、生日攻击、Hash-and-MAC）以及 `09`–`14` 仍保留早期资料与教材对照，暂未按 `class_documentation.md` 重写。引用时先看该篇页首的来源说明。

## 写作约定

- 每篇结构：速览 → 定义与直觉 → 构造与证明 → 公式汇总 → 易混点 → 复习清单 → 关联知识点 → 来源。
- 公式用 LaTeX：行内 `$...$`，块级 `$$...$$`。
- 图片用相对路径引用，放在 `assets/`。
- 课堂记录没有说清的地方标「待确认」；整理者补的推导标「整理者补充 / 整理者核对」。
- 修改标题、文件名或拆分小节后，同步更新 `00_索引.md` 和相关链接。
- 笔记中的来源引用只写行内代码路径（如 `class_documentation/origin/2026-11-23.md`），不要写成 Markdown 链接。发布与链接检查只覆盖 `笔记/`，`../class_documentation/` 不在发布范围内；即使文件在仓库里存在，写成链接也会被判为断链。
