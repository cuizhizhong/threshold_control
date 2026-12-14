# 阈值控制投稿稿件

本文件供 Codex、Antigravity 和通过 `CLAUDE.md` 导入规则的 Claude Code 共用。当前工作树为 `paper/submission-ready`，先完成中文定稿，目标为 *Bulletin of Mathematical Biology* 类期刊。未经作者明确要求，不英译、不推送、不更新 `main`。子目录原有的 `AGENTS.md` 是历史记录，其中的清理、重算和旧稿操作不适用于本稿。

## 接手与执行

- 先核实工作树、分支、`git status --short`、相关 `git diff` 和 `git diff --cached`，再读[交接页](ai/SESSION_HANDOFF.md#resume)和目标文件。实际载入关系以[主稿](paper/flatten_curve_analysis_cn.tex)与[补充材料](paper/flatten_curve_supplement_cn.tex)的 `\input` 为准。文件分工见 [README](README.md)。
- 询问原因、判断正误或请求审阅时只读。明确要求修改就直接完成并核验。仅在要求逐句审稿时，先说明段落作用，再给“原句、改句、理由”对照表。要求先确认时等待确认，已授权写入的部分不重复询问。
- 涉及稿件先读[作者偏好与研究约定](ai/AUTHOR_REVISION_PREFERENCES.md)，核对相关正文、附录和补充材料。引用编号前核实完整且对应现稿的 `.aux` 或现行 PDF，不能按文件名或源码顺序推断。聊天用标准 LaTeX。

## 文件和研究边界

- 本稿可改 `paper/`、`nr_audit/` 下的现行核验、绘图入口与测试，以及 `ai/`、根 `AGENTS.md` 和 `README.md`。只改任务涉及的文件。
- `reproducibility/`、`r7_return/`、`code/`、`scenario1_*`、`c0_sensitivity/`、`xian_*`、`joint_control/`、`真实数据/`、`refs/`、历史图件和收据保持只读。不更改参照数或放宽容差来通过测试。存档源文件即使不再载入也保留。
- 普通改稿保持假设、结论、量词、严格与非严格不等式、证明逻辑、参数、初值和表值。涉及实质数学疑问、改义、新计算、重绘或新增文献时，核对本次授权。未授权部分列明差异、依据和草案，请作者裁定，其余工作继续。
- `nr_audit/params.py` 的历史 `XIAN.eta` 保持 $0.002N$。投稿稿件的设计阈值 $\eta=0.001N$ 在脚本中另行派生，不改 `params.XIAN`。

## 核验与交接

按[核验指南](ai/VERIFICATION.md)选择检查。规则整理查链接、事实和差异。局部改字检查上下文与受控哈希。公式、证明、标签或文献改动比较两份主入口。整章收尾或稿件提交前编译两份 PDF、检查受影响页并跑回归。涉及解除隔离计算或大阶段验收时，在独立副本做扩展测试。

同一工作树只由一个工具写入。交接前结束编译和测试，有实质进展时更新交接页。明确授权整章收尾并提交时，按显式路径合并为一次本地提交，稿源和两份 PDF 同步。规则整理单独处理，不与论文改动混提。
