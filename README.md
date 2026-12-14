# 基于医疗容量的阈值策略下接触与追踪隔离的最优控制

研究纳入密切接触者追踪与隔离的 SIR 型模型，在给定阈值策略下比较接触控制与追踪隔离的组合。主模型给出解析解、状态参数化、不同目标下的最优控制及二次干预强度成本最优控制的结构；补充材料分析解除隔离返回社区情景下的数值影响。西安部分是固定参数情景。当前分支整理中文审阅版，英译和 `main` 更新另行执行。

## 目录

| 目录 | 内容 |
|---|---|
| `paper/` | 正式稿（中文）、参考文献、模板、图、编译脚本，以及 `revision_notes/` 中的修改记录 |
| `reproducibility/` | 计算代码与数值结果（见该目录 README） |
| `code/`、`scenario1_*`、`c0_sensitivity/`、`xian_control_comparison/`、`xian_dom/`、`joint_control/` | 各计算模块与冻结的 20261002 交付包 |
| `真实数据/` | 西安原始数据 |
| `refs/` | 参考文献 |

规则与写作规范见 `AGENTS.md`（Codex、Antigravity 共用；`CLAUDE.md` 指向同一文件，供 Claude Code 读取）。

## 稿件的内容分工

[正文](paper/flatten_curve_analysis_cn.tex)给出模型、阈值策略、主要结论及数值比较，附录收录证明与两种单控制的成本积分。[补充材料](paper/flatten_curve_supplement_cn.tex)当前载入以下文件。显示节号与历史文件名不同，修改时以主入口和现行 PDF 为准。

| 显示节号 | 文件 | 内容 |
|---|---|---|
| S1 | [S1_medical.tex](paper/supplement_sections/S1_medical.tex) | 阈值与医疗需求 |
| S2 | [S2_single_control.tex](paper/supplement_sections/S2_single_control.tex) | 仅隔离控制的补充结果 |
| S3 | [S5_weight_structure.tex](paper/supplement_sections/S5_weight_structure.tex) | 权重边界、跳变结构与控制时间轨迹 |
| S4 | [S6_xian.tex](paper/supplement_sections/S6_xian.tex) | 西安算例的设计阈值与阈值扫描 |
| S5 | [S7_return.tex](paper/supplement_sections/S7_return.tex) | 隔离易感者解除隔离 |

`S3_inflection.tex`、`S4_explicit_control.tex`、`S8_numerics.tex` 均为存档，不载入，保留原文件。

## 编译

Windows 使用 PowerShell，先编译补充材料，再编译主稿。分级检查与回归命令见[核验指南](ai/VERIFICATION.md)。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File paper\build.ps1
```

Linux/macOS：`bash paper/build.sh`。需要 xelatex 与 biber。

## 计算代码的现状

`nr_audit/` 是当前无回流核验与发布适配入口，依赖安装、轻量检查、完整回归和固定回流输入的导入方式见该目录README。`r7_return/` 是按固定提交引入的只读回流计算来源，含结果与容差记录；本稿不运行它的旧宏生成器。

`reproducibility/` 和其他旧模块只读，部分旧绘图程序仍指向历史结构。核对现稿图表时，从实际载入的章节查找 `\includegraphics` 和表格标签，再核对绘图入口、输入数据与对应收据。`nr_audit/results/figure_table_sources.csv` 是历史索引，部分路径与现稿不同。

新工作树初次构建或跨文档编号改变时，主稿与补充相互引用需要运行完整构建至两份辅助文件中的标签编号与页码稳定。两份正式稿PDF随相应源文件修改入Git；编译中间产物不入Git。数据许可、公开链接和最终投稿信息由作者确认，本分支不自动发布。

## 历史

2026-10-06 之前的完整状态（含稿件控制与审计管线、讨论记录、旧稿及各轮修订目录）保存在标签 `pipeline-final-20261006`：

```powershell
git show pipeline-final-20261006:<路径>                          # 查看某个旧文件
```
