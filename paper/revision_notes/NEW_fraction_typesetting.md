# 全文分式排版

以 2026-11-29 的现行工作稿为基准，包含工作区已有的 NEW-4bm 和 NEW-4bn 改动。

- 按两份入口实际引用的源文件逐处检查。12 个源文件共做 73 处分式排版替换。行内短比值如 $S/S_c$、$\eta/N$ 和 $w_q/w_c$ 保留斜杠。指数、极值下限与现有分式内部的短比值也保留紧凑写法。
- 第 5.1 节的隔离归一化强度等式改为不编号的独立式。图 4 的浮动体移到第 6.2 节首次具体讨论该图的段落之后，使图 4 和表 1 同页。两份 PDF 的页数仍为 32 页和 13 页。
- 陈述对照共 33 条，`prop:joint:terminal-allocation`、`prop:sup:rhat` 与 `prop:sup:jump` 的差异为分式排版。脚本报告的 10 处证明差异均为分式排版。数字字面量、标签、公式编号和文献引用顺序前后一致。
- 由于 Windows 未能启动 Biber，使用既有 `.bbl` 在隔离目录构建两份 PDF。XeLaTeX 的交叉引用和书签在连续两遍中一致，日志无未定义引用、重复标签或 `Overfull`。对全部渲染发生变化的页面做了版面检查。`test_new4*.py` 非慢速测试 222 项通过，其中 6 个测试文件的原有断言同步到新版分式。
- 变更前的工作稿快照、源文件补丁及详细检查报告保存于 `paper/tmp/fraction_baseline_20261129/`。本轮暂未提交。

## 接触率下界的统一

- 追加将 20 处 $c_0S_c/S$ 改为 $\frac{c_0S_c}{S}$。同一表达式在 $S'$ 与 $S^*$ 处的两种写法也改为上下式，分母分别为 $S'$ 和 $S^*$。
- 本次涉及的 5 条陈述和 4 处证明差异均为分式排版。数字和标签没有增删，222 项相关测试通过。使用既有 `.bbl` 重新编译主稿与补充材料，页数仍为 32 页和 13 页。交叉引用、书签和受影响页面已核对。
- 追加修改前的工作稿及对照报告位于 `paper/tmp/contact_fraction_baseline_20261129/`。

## Biber 启动排查与完整构建

- 同一 TeX Live Biber 可执行文件在 Codex 沙箱内由 Windows 返回 `WinError 623`，在沙箱外可启动并报告版本 2.21。
- 在沙箱外的独立构建目录运行原 `paper/build.ps1`，Biber 从 `references.bib` 为补充材料与主稿分别生成新的 `.bbl`。两份文献日志均无警告或错误，编译后仍为 13 页和 32 页。新旧参考文献文件、交叉引用、书签和页面渲染逐一核对一致。
- 后续排查确认沙箱内 `ForceRelocateImages`、`RequireInfo` 均为 `ON`，普通 Windows 进程两项均为 `OFF`。TeX Live 的 Biber 启动程序缺少 PE 重定位表，换路径和缓存仍报 `WinError 623`。
- `paper/build.ps1` 遇到该启动错误时自动选用 `paper/.local-tools/biber/` 中的本机 Biber 2.21。该目录存放带重定位表的启动程序、原发行版的 Perl 运行时和 Biber 模块，以及构建来源记录。现有沙箱策略保持有效。
- 在沙箱内直接执行 `powershell -NoProfile -ExecutionPolicy Bypass -File paper\build.ps1` 已完整通过。两份 `.bbl` 对照沙箱外官方可执行文件的输出逐字节一致，PDF 页面渲染一致。
