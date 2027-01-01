# COCS 科研档案

[English](README.md) · [计算结果归档](https://github.com/Tnmying/COCS-Research-Archive/releases/tag/cocs-compute-20270102) · [同步零迫复算](reproduce.py)

同步零迫的复算程序和参考输出保留在仓库内。其余计算数据集中放在 [Release](https://github.com/Tnmying/COCS-Research-Archive/releases/tag/cocs-compute-20270102)，共 **6,948 个文件、79 个分卷**。其中有探索记录、未发表结果和中途停止的计算。校验值用来确认文件内容，数学结论还需查看对应的证明和复核记录。

| 研究内容 | 恢复时使用的组名 | 文件数 |
| --- | --- | ---: |
| 树边收缩、度数限制与独立集计数 | `phase`、`tree`、`shift` | 6,309 |
| 森林峰位与早期探索 | `peak`、`explore` | 459 |
| 调度与车辆路径实验 | `early` | 125 |
| 同步零迫 | `zero` | 29 |
| 谱独立性及相关计算检验 | `spectral` | 26 |

### 按需取回计算结果

把 [restore.py](https://github.com/Tnmying/COCS-Research-Archive/releases/download/cocs-compute-20270102/restore.py) 和 [manifest.json.gz](https://github.com/Tnmying/COCS-Research-Archive/releases/download/cocs-compute-20270102/manifest.json.gz) 放在同一目录，用 Python 3.14 或更高版本运行。第一条命令只列出文件，第二条只下载恢复指定表所需的分卷。程序自动校验分卷和原文件，遇到内容不同的同名文件会停止。

```sh
python -B restore.py --group phase --match "cut4*.bin" --list
python -B restore.py --match cut4s.bin --to restored
```

[校验清单](https://github.com/Tnmying/COCS-Research-Archive/releases/download/cocs-compute-20270102/SHA256SUMS.txt) · [格式与恢复说明](https://github.com/Tnmying/COCS-Research-Archive/releases/download/cocs-compute-20270102/README.txt)

---

## 同步零迫的最小圈秩与最快完成时间

[English](README.md) · [入门模拟器](basics/zero_forcing.py) · [完整复算入口](reproduce.py) · [参考结果](results/profile_paper_audit_2026-11-22.json)

**如果规定每个顶点在哪一轮变蓝，还规定当时有几个点能让它变蓝，最少需要多少条额外的边？** 这里的“额外”以连通图的一棵生成树为基准。这个仓库给出了判定方法、构图程序和可复算的有限检验。下文先用四个顶点说明问题，再介绍怎样运行程序和读懂输出。

## 1. 一条边为什么会改变答案

在一张简单无向图上，初始时选出若干蓝点，其余点为白色。每一轮开始时，若一个蓝点恰好有一个白色邻点，它就能迫使这个邻点变蓝。把所有这样的蓝点称为本轮的**施力源**。所有颜色在一轮结束时同时更新，刚变蓝的点要等到下一轮才能施力。

看下面这条路径。初始蓝点是 `x` 和 `y`。

```text
x ── u ── y ── v
蓝   白   蓝   白
```

第一轮，`x` 只能看到一个白点 `u`。`y` 同时看到两个白点，暂时不能施力。第二轮，`v` 成为 `y` 的唯一白色邻点，过程结束。

现在补一条边 `uv`。第一轮完全相同，第二轮 `u` 和 `y` 都能迫使 `v` 变蓝。即使有两个施力源，`v` 也只计作一个新蓝点。

| 图 | 第一轮的施力源 | 第二轮的施力源 | 逐轮来源数 | 实现这些数据的最小圈秩 |
| --- | --- | --- | --- | ---: |
| 原路径 | `x → u` | `y → v` | `((1,), (1,))` | 0 |
| 补上 `uv` | `x → u` | `y → v` 和 `u → v` | `((1,), (2,))` | 1 |

两张图都需要两轮。保留每个目标的全部施力源后，第二组数据已经无法在任何一棵树上实现。第 3 节给出计算过程。

## 2. 在本机复算

需要 Python 3.10 或更高版本。全部程序使用标准库，无需安装其他依赖。下载并解压仓库后，在能看到 `reproduce.py` 的目录打开终端。如果已经安装 Git，也可先运行

```sh
git clone https://github.com/Tnmying/COCS-Research-Archive.git
cd COCS-Research-Archive
```

**快速检查**适合先看看程序能回答哪些问题。

```sh
python -B reproduce.py --quick
```

程序先输出五个小例子，再对 0 至 5 个顶点的全部标号简单图和初始蓝点集组合比较两种模拟方法，共 33,867 组。`minimum cycle rank 0` 表示可以用树实现，`infeasible` 表示给定数据无法实现。

**完整复算**会继续运行五组研究核验和失效集合测试。

```sh
python -B reproduce.py
```

每行 `matched` 表示本次输出与存档中的相应结果一致。最后看到 `All checks passed.` 即为全部通过。Windows 上若只有 `py` 命令，可将 `python` 换成 `py -3`。请保留断言，避免使用 `-O` 或 `-OO`。

只想看普通零迫过程时，可从仓库根目录运行 `python -B basics/zero_forcing.py`。在五个点的路径上，从一端开始需要 4 轮，从两端同时开始需要 2 轮，单独从中点开始会停在第一步。模拟器用 `None` 表示仍有白点且无法继续。

## 3. 从逐轮来源数算出最小圈秩

连通图的圈秩为 $|E|-|V|+1$。设初始蓝点数为 $k\ge 1$，共有 $t$ 轮。用一个元组表示一轮，其中每个正整数对应一个新蓝点的施力源个数。例如，`(1, 2)` 表示本轮新增两个蓝点，一个有 1 个施力源，另一个有 2 个。

| 记号 | 含义 | 如何计算 |
| --- | --- | --- |
| $b_j$ | 第 $j$ 轮新增的蓝点数 | 该行的长度 |
| $a_j$ | 第 $j$ 轮所有施力源的总数 | 该行各数之和 |
| $c_j$ | 第 $j$ 轮后还没有当过施力源的蓝点数 | $c_{j-1}-a_j+b_j$ |

令 $b_0=c_0=k$。一个蓝点施力之后，所有邻点都已经变蓝，以后再也不能施力。因此每轮必须满足 $a_j\le c_{j-1}$。这组条件同时也足以保证存在连通实现。

对可实现的数据，记 $q=c_t$，并令

```math
W=\sum_{j=1}^{t}\max(0,a_j-b_{j-1}).
```

这里 $W$ 统计了至少有多少次施力必须用到更早就已经变蓝的点。最小圈秩为

```math
h_{\ast} = \max\Bigl(\lbrace 0,\ W+1-q \rbrace \cup \lbrace c_{\ell}-b_{\ell}+1-q \mid 1 \leq \ell \leq t-1 \rbrace\Bigr).
```

回到补边后的四顶点例子。初始 $k=2$，两个目标分别有 1 和 2 个施力源，所以 $c_1=2$、 $c_2=q=1$、 $W=1$。代入得到 $h_{\ast}=1$。在原路径中，第二轮只有一个施力源，此时 $q=2$、 $W=0$，公式给出 $h_{\ast}=0$。

### 自己构造一张达到最小圈秩的图

从仓库根目录执行 `cd code`，再运行 `python -B`，粘贴下面的代码。

```python
from minimum_rank_realization import realize_minimum_rank
from verify_cycle_rank_profiles import minimum_rank, observe

k = 2
profile = ((1,), (2,))
print(minimum_rank(k, profile))        # 1
graph = realize_minimum_rank(k, profile)
print(graph)                            # ((2,), (2, 3), (0, 1, 3), (1, 2))

adj = tuple(sum(1 << v for v in row) for row in graph)
print(observe(adj, (1 << k) - 1))       # ((1,), (2,))
```

`graph` 是邻接表。顶点从 0 开始编号，前 $k$ 个是初始蓝点，其余点按各轮输入顺序编号。最后两行把邻接表转成观察程序需要的位集合，再从头模拟一遍。观察程序会将每一轮的来源数按从小到大排列。

如果改用其他输入，请先调用 `minimum_rank`。它返回 `None` 时无需再调用构造程序。

## 4. 让施力源个数的乘积达到最大，最快需要几轮

设白点数为 $w$，取整数 $d\ge 2$、 $1\le r\le w-1$，初始蓝点数取 $k=1+(d-1)w+r$。所有目标的来源数相乘，最大值为 $d^{w-r}(d+1)^r$。恰好有 $w-r$ 个目标各有 $d$ 个施力源，其余 $r$ 个目标各有 $d+1$ 个。

要在达到这个乘积的同时尽早结束，可以按以下递推计算最少轮数。第一个满足 $s_i\ge w$ 的 $i$ 就是答案。

```math
s_0=0,\qquad s_{i+1}=1+d s_i+\min(r,s_i).
```

例如 $d=3$、 $w=67$、 $r=5$ 时，初始有 140 个蓝点。递推依次得到 $0,1,5,21,69$，需要 4 轮。能否在 4 轮内同时达到最大乘积并只多用一条边？可以接着在刚才的 Python 会话中试算。

```python
from mixed_fastest_rank import fastest_profile

print(fastest_profile(3, 67, 5, 1))  # None
print(fastest_profile(3, 67, 5, 2))  # ((46, 138), (16, 48), (4, 16), (1, 4))
```

这里每对数表示**该轮的目标数和施力源总数**。例如第一轮新增 46 个蓝点，共用 138 个施力源。第二轮需要 48 个施力源，比上一轮新增的点多 2 个。结果表明在最快时限下，圈秩预算 1 不够，预算 2 刚好可行。

当两种来源数在所有目标中的占比都至少为 $\eta$ 时，固定 $d$，让 $\eta$ 趋于零，最快时限所需最小圈秩的最坏情况按 $\Theta_d(\log(1/\eta))$ 增长。仓库保存了可复算的例子与有限范围的检验，完整理论证明见研究稿。

## 5. 哪些点失去施力能力后，着色时序仍然不变

失效点仍能被其他点染蓝，但从始至终不能迫使别人变蓝。这里要求**每一轮新变蓝的顶点集合都与原过程一致**。即使最后能把所有点染蓝，过程中只要有一个目标推迟一轮，就不计入成功。

在补边后的四顶点图中，若只有 `y` 失效，第二轮还能靠 `u` 让 `v` 变蓝。若 `u` 和 `y` 同时失效，第二轮就无法完成。程序会枚举失效点集合，把实际模拟结果与按来源数计算出的结果对照。

## 6. 程序和结果对照表

| 想核对什么 | 程序 | 核验范围 |
| --- | --- | --- |
| 模拟器是否按同步规则工作 | [基础测试](basics/test_zero_forcing.py) | 33,867 组图与初始集 |
| 公式给出的圈秩是否最小 | [枚举连通图](code/verify_cycle_rank_profiles.py) | 1 至 6 个顶点的标号连通简单图和非空初始集 |
| 能否实际构造出所需的图 | [构造与回放](code/verify_minimum_rank_realization.py) | 至多 12 个顶点的 25,876 组数据，另有 1,000 组固定随机种子样例 |
| 能否按期达到最大乘积 | [可行区间比较](code/verify_mixed_ceiling.py) | 15,680 次区间比较、3,468 个紧凑构造 |
| 最快时限下的圈秩预算 | [独立算法交叉核对](code/verify_mixed_fastest_rank.py) | 950 组参数及若干构造族 |
| 浅子树怎样影响安排 | [浅子树核验](code/verify_mixed_shallow_subtrees.py) | 3,990 棵来源树、468 次图模拟 |
| 失效后能否逐轮保持一致 | [失效集合回放](code/verify_layer_preserving_leaks.py) | 13,896 组成功的图与非平凡初始集，共 438,488 个失效集合，另有 64 个附加测试 |

[参考结果目录](results/)保留四份分项结果和一份汇总报告。汇总报告中 `suites` 的五个条目对应上表中从“枚举连通图”到“浅子树核验”的五组程序。基础测试和失效集合由入口脚本单独检查。

[返回英文主页](README.md)
