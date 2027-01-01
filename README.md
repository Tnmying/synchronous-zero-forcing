# COCS Research Archive

[中文索引](README.zh-CN.md) · [Computational archive](https://github.com/Tnmying/COCS-Research-Archive/releases/tag/cocs-compute-20270102) · [Zero forcing checks](reproduce.py)

The repository contains code for synchronous zero forcing and a separate collection of computational outputs from several research projects. The [release](https://github.com/Tnmying/COCS-Research-Archive/releases/tag/cocs-compute-20270102) holds **6,948 files** in 79 compressed volumes. It includes exploratory and unfinished runs. The checksums verify file contents. Mathematical claims require separate review.

| Research area | Archive groups | Files |
| --- | --- | ---: |
| Tree edge contraction, degree bounds and independent set counts | `phase`, `tree`, `shift` | 6,309 |
| Forest peak positions and exploratory computations | `peak`, `explore` | 459 |
| Scheduling and vehicle routing experiments | `early` | 125 |
| Synchronous zero forcing | `zero` | 29 |
| Spectral independence and related checks | `spectral` | 26 |

### Restore selected files

Save [restore.py](https://github.com/Tnmying/COCS-Research-Archive/releases/download/cocs-compute-20270102/restore.py) and [manifest.json.gz](https://github.com/Tnmying/COCS-Research-Archive/releases/download/cocs-compute-20270102/manifest.json.gz) in the same folder. Python 3.14 or later includes the required Zstandard support. The first command lists records. The second restores a single table into a new directory. The script fetches the necessary volumes, checks their SHA-256 digests and verifies the restored files. It refuses to overwrite different contents.

```sh
python -B restore.py --group phase --match "cut4*.bin" --list
python -B restore.py --match cut4s.bin --to restored
```

[File checksums](https://github.com/Tnmying/COCS-Research-Archive/releases/download/cocs-compute-20270102/SHA256SUMS.txt) · [Format and recovery notes](https://github.com/Tnmying/COCS-Research-Archive/releases/download/cocs-compute-20270102/README.txt)

---

## Synchronous zero forcing

[**中文说明与复算指南**](README.zh-CN.md) · English

How many edges beyond a spanning tree are necessary to reproduce a prescribed coloring history? When several sources can force one target in the same round, recording every source changes the answer.

The code in this repository accompanies the research manuscript *Minimum Cycle Rank for Prescribed Source Counts in Synchronous Zero Forcing and a Sharp Logarithmic Bound at the Fastest Deadline*. It contains the construction algorithms, verification programs and reference outputs. The finite checks test the formulas on explicit inputs. The proofs are outside this archive.

[Worked example](#a-four-vertex-example) · [Minimum cycle rank](#minimum-cycle-rank) · [Fastest deadline](#fastest-deadline) · [中文简介](#中文简介)

## Reproduce the checks

Use Python 3.10 or later with the standard library. From the repository root, run either command with assertions enabled.

```sh
python -B reproduce.py --quick
python -B reproduce.py
```

The quick run tests five profiles and compares two simulators on 33,867 labeled graph and initial-set pairs. The full run also checks the five suites against the [saved JSON report](results/profile_paper_audit_2026-11-22.json) and tests layer preservation under leaks. A successful full run ends with `All checks passed.`

| Question | Verification | Coverage |
| --- | --- | --- |
| What is the least possible cycle rank? | [Enumerate graphs](code/verify_cycle_rank_profiles.py) | Connected labeled simple graphs through 6 vertices, with every nonempty initial set |
| Can the predicted rank be attained? | [Construct and replay](code/verify_minimum_rank_realization.py) | 25,876 profiles through order 12 and 1,000 seeded random profiles |
| Can the largest product be attained on time? | [Compare feasible intervals](code/verify_mixed_ceiling.py) | 15,680 interval comparisons and 3,468 compact witnesses |
| What rank is needed at the fastest deadline? | [Check optimality](code/verify_mixed_fastest_rank.py) | 950 grid cases, plus family and threshold checks |
| How do shallow subtrees affect the schedule? | [Check constructions](code/verify_mixed_shallow_subtrees.py) | 3,990 source trees and 468 graph simulations |
| Which leaks leave every coloring round unchanged? | [Replay leak sets](code/verify_layer_preserving_leaks.py) | 438,488 sets on successful nontrivial inputs through order 5, plus 64 sets on one mixed example |

## A four-vertex example

A blue vertex with exactly one white neighbor forces that neighbor. Count all such sources using the colors at the start of the round, then apply all the changes together. Each row of a **profile** lists one positive source count per newly blue target.

Start with the path `x — u — y — v` and blue vertices `x,y`. In round one, `x` forces `u`. In round two, `y` forces `v`. Adding the edge `uv` lets `u` force `v` alongside `y` in round two. The coloring times stay the same.

| Graph | Round 1 | Round 2 | Least cycle rank for this profile and two seeds |
| --- | --- | --- | --- |
| Path | `(1,)` | `(1,)` | 0 |
| Path plus `uv` | `(1,)` | `(2,)` | 1 |

To build a graph for the second row, run this snippet **from [code/](code/)**.

```python
from minimum_rank_realization import realize_minimum_rank
from verify_cycle_rank_profiles import minimum_rank, observe

k = 2
profile = ((1,), (2,))
print(minimum_rank(k, profile))  # 1
graph = realize_minimum_rank(k, profile)
adj = tuple(sum(1 << v for v in row) for row in graph)
print(observe(adj, (1 << k) - 1))  # ((1,), (2,))
```

The constructor labels the seeds first, followed by targets in row order. The observer sorts each row. For a standalone introduction to propagation time, see [basics/](basics/).

## Minimum cycle rank

For a connected simple graph the cycle rank is $|E|-|V|+1$. Start with $k\ge1$ blue vertices. Let $b_j$ count targets and $a_j$ count sources in round $j$. Set $b_0=c_0=k$ and $c_j=c_{j-1}-a_j+b_j$. Here $c_j$ counts blue vertices that have yet to serve as sources.

The feasibility test is $a_j\le c_{j-1}$ in every round. For a feasible profile with $t$ rounds, put $q=c_t$ and $W=\sum_{j=1}^t\max(0,a_j-b_{j-1})$. The minimum rank tested by the code is

```math
h_{\ast} = \max\Bigl(\lbrace 0,\ W+1-q \rbrace \cup \lbrace c_{\ell}-b_{\ell}+1-q \mid 1 \leq \ell \leq t-1 \rbrace\Bigr).
```

Thus only the width and the sum of each row enter the rank formula. The [constructor](code/minimum_rank_realization.py) still realizes the individual entries. It assigns sources, uses matching to place edges that prevent premature forces and connects remaining components through seeds.

## Fastest deadline

Fix $d\ge2$, $1\le r\le w-1$ and $k=1+(d-1)w+r$. With $k$ seeds and $w$ targets, the largest possible product of source counts is $d^{w-r}(d+1)^r$. The earliest round at which a process attaining this product can finish is the first $i$ with $s_i\ge w$, where

```math
s_0=0,\qquad s_{i+1}=1+d s_i+\min(r,s_i).
```

The [budget test](code/mixed_fastest_rank.py) searches for a profile attaining that product at that deadline within a given cycle rank. For example, $(d,w,r)=(3,67,5)$ needs rank 2 at round 4. With $(4,128,6)$ the answer rises to 3 at round 4.

When both source counts each occur on at least a fraction $\eta$ of the targets, the manuscript gives a worst-case minimum rank of order $\Theta_d(\log(1/\eta))$ as $\eta$ tends to zero. The [example families](results/mixed_shallow_subtrees_2026-11-22.json) include cases where one count occurs just once.

## 中文简介

[阅读完整中文说明](README.zh-CN.md)，包括四顶点图解、最小圈秩的计算、如何构图，以及怎样解读复算结果。

本节介绍同步零迫研究的复算代码与参考输出。每一轮同时更新颜色，并记录每个新蓝点有几个合法施力源。上面的四顶点例子说明，即使每个点变蓝的时刻完全相同，施力源数量的变化也可能迫使图中出现一个环。

只想看例子可运行 `python -B reproduce.py --quick`。完整核验使用 `python -B reproduce.py`，会比较五组存档结果，另行检查哪些施力失效集合能保留每一轮的着色结果。所有程序只依赖 Python 标准库。
