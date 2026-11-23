# 定理类陈述与证明的变化

- 旧稿：00f9ca1:paper/sections/05_quadratic_cost.tex 00f9ca1:paper/sections/03_single_control.tex 00f9ca1:paper/appendices/A_proofs_sensitivity.tex
- 新稿：paper/sections/05_quadratic_cost.tex paper/sections/03_single_control.tex paper/appendices/A_proofs_sensitivity.tex

带标签的陈述：旧稿 17 条，新稿 17 条；共同 17 条，其中未变化 11 条，有变化 6 条。

## 陈述有变化（逐条确认数学含义是否等价）

### thm:joint:cost-minimum

```diff
@@ -10,2 +10 @@
-\item 允许控制 $c_c$ 使 $J$ 达到最小值，当且仅当对几乎所有 $S$，$c_c(S)$ 是 $f(S,\cdot)$ 在允许区间上的最小点；
-\item 对每个 $S>S_c$，这样的最小点只能是端点 $c_0S_c/S$、$c_0$ 或区间内 $f(S,\cdot)$ 的驻点，驻点方程可化为关于 $c$ 的五次多项式方程（附录式\eqref{eq:joint:stationary}）。
+\item 允许控制 $c_c$ 使 $J$ 达到最小值，当且仅当对几乎所有 $S$，$c_c(S)$ 是 $f(S,\cdot)$ 在允许区间上的最小点。
```

### thm:joint:cost-structure

```diff
@@ -6,3 +6,3 @@
-\item 成本最优控制几乎处处等于连续的状态反馈函数 $c_c^*$。
-$S^*>S_{\rm sw}$ 时，它在 $S\ge S_{\rm sw}$ 上为仅隔离控制，并在 $S_{\rm sw}$ 处连续地转为两种措施并用。
-$S^*\le S_{\rm sw}$ 时，阈值控制期内部两种措施并用。
+\item 成本最优控制唯一，其状态反馈函数为 $c_c^*$。
+$S^*>S_{\rm sw}$ 时先仅隔离，在 $S_{\rm sw}$ 处连续地转为两种措施并用；
+$S^*\le S_{\rm sw}$ 时阈值控制期内部两种措施并用。
```

### prop:joint:global-structure

```diff
@@ -6,2 +6,2 @@
-\item 因此，$\mathcal A(\eta)$ 中的任一成本最优控制在几乎所有 $S\in(S_c,S^*]$ 上满足 $q_c^*(S)>q_0$。
-在几乎所有 $S\in(S_c,\min\{S_{\rm sw},S^*\})$ 上，它还满足 $c_0S_c/S<c_c^*(S)<c_0$，即两种措施同时强于常规水平。
+\item 因此，任一成本最优控制满足 $q_c^*(S)>q_0$，在 $S<S_{\rm sw}$ 时还满足 $c_0S_c/S<c_c^*(S)<c_0$，即两种措施同时强于常规水平；
+它的成本严格小于两种单控制的成本。
```

### prop:joint:terminal-allocation

```diff
@@ -1,10 +1 @@
-设 $w_c,w_q>0$，$c_c^*$ 为任一逐状态最小化选择。
-\begin{enumerate}
-\renewcommand{\labelenumi}{(\roman{enumi})}
-\item 存在 $\delta>0$，使 $S_c<S<S_c+\delta$ 时
-\begin{equation}
-\frac{c_0S_c}{S}<c_c^*(S)<c_0,
-\qquad q_0<q_c^*(S)<1,
-\end{equation}
-即两种干预均严格强于常规水平；
-并且
+设 $w_c,w_q>0$，则任一最小点 $c_c^*(S)$ 与相应的 $q_c^*(S)$ 满足
@@ -16 +7 @@
-\frac{(q_c^*(S)-q_0)/(1-q_0)}{1-S_c/S}&=\frac{w_c}{w_c+w_q};
+\frac{(q_c^*(S)-q_0)/(1-q_0)}{1-S_c/S}&=\frac{w_c}{w_c+w_q}.
@@ -19,2 +9,0 @@
-\item 最小成本严格小于仅减少接触与仅隔离控制各自的成本。
-\end{enumerate}
```

### prop:joint:minimum-threshold

```diff
@@ -2,2 +2 @@
-则在控制被触发的阈值范围内，$J_{\min}$ 随 $\eta$ 严格下降；
-对其中任意两个阈值，可以选取成本最优控制，使二者在共同经过的易感者状态上取相同的 $c_c^*(S)$ 与 $q_c^*(S)$。
+则在控制被触发的阈值范围内，$J_{\min}$ 随 $\eta$ 严格下降，且每个状态上 $f(S,\cdot)$ 的最小点与 $\eta$ 无关。
```

### prop:joint:weight-monotone

```diff
@@ -1,2 +1,2 @@
-固定 $w_c>0$。
-对 $r=w_q/w_c$，记 $c_r^*$ 为任一逐状态最小化选择，$q_r^*$ 为相应的隔离比例。
+设条件\eqref{eq:model:trigger}成立，固定 $w_c>0$。
+对 $r=w_q/w_c$，记 $c_r^*(S)$ 为任一最小点，$q_r^*(S)$ 为相应的隔离比例，则
@@ -5,4 +5,4 @@
-\item 若 $0<r_1<r_2$，则对每个 $S\in(S_c,S^*]$ 有 $c_{r_2}^*(S)\le c_{r_1}^*(S)$、$q_{r_2}^*(S)\le q_{r_1}^*(S)$。
-因此，成本最优控制的控制时长与阈值控制期累计新增感染随 $r$ 不减，新增隔离易感者人数随 $r$ 不增。
-最小成本 $J_{\min}/w_c$ 是 $r$ 的凹且不减的函数。
-\item 固定 $r$，$q_r^*(S)$ 随 $S$ 不减，即隔离比例在阈值控制期内随时间不增。
+\item 若 $0<r_1<r_2$，则对每个 $S\in(S_c,S^*]$ 有 $c_{r_2}^*(S)\le c_{r_1}^*(S)$、$q_{r_2}^*(S)\le q_{r_1}^*(S)$；
+\item 固定 $r$，$q_r^*(S)$ 随 $S$ 不减，即隔离比例在阈值控制期内随时间不增；
+\item 成本最优控制的控制时长与阈值控制期累计新增感染随 $r$ 不减，新增隔离易感者人数随 $r$ 不增。
+最小成本 $J_{\min}/w_c$ 是 $r$ 的凹且不减的函数，它与仅隔离控制的成本之比 $J_{\min}/J[c_0]$ 随 $r$ 不增。
```

## 证明

有证明的陈述：旧稿 10 条，新稿 10 条；证明有变化 2 条。

- prop:joint:global-structure：汉字 85 → 120
- prop:joint:minimum-threshold：汉字 72 → 53
