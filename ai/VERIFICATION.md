# 投稿稿件核验指南

从仓库根目录使用 PowerShell。先看 `git status --short`、`git diff` 和 `git diff --cached`，记下本轮基线和原有改动。规则或说明文件单独修改时，核对现行入口、命令、链接、差异及 `git diff --check` 即可，无需编译或改写收据。

## 环境与局部改稿

```powershell
$py = 'E:/anaconda/envs/thesis/python.exe'
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
& $py -B nr_audit/text_identity.py
if ($LASTEXITCODE -ne 0) { throw '受控哈希检查失败，请先核对差异' }
```

不使用 `conda run`。局部改字先核对语境、术语和相关引用。无参数的 [text_identity.py](../nr_audit/text_identity.py) 只检查[迁移收据](../nr_audit/manuscript_path_migration_NEW4g.json)点名的文件，含部分存档，不含两份主入口。

`& $py -B nr_audit/text_identity.py --refresh-current` 会重写清单内全部现稿哈希。仅在本轮确实改了受控稿件，且已逐项核对所有相关暂存及未暂存差异后使用。如果混有无关修改，先隔离它们，不能直接刷新。检查收据差异仅涉及预期的 `current_content_sha256`，再无参数复查。历史原始字节哈希保持不变。

## 公式、陈述、证明、标签或文献

以本轮修改开始前的版本为基线。以下比较未提交改动，跨提交比较时将 `HEAD` 换成起始提交。若开始时已有改稿，另核对本轮开始前的文件快照。

```powershell
$m = 'paper/flatten_curve_analysis_cn.tex'
$s = 'paper/flatten_curve_supplement_cn.tex'
$pair = '--old',"HEAD:$m","HEAD:$s",'--new',$m,$s
& $py -B paper/tools/check_tex.py @pair --bib paper/references.bib
$texStatus = $LASTEXITCODE
& $py -B paper/tools/statement_diff.py @pair --proofs
$statementStatus = $LASTEXITCODE
if ($texStatus -ne 0 -or $statementStatus -ne 0) {
    throw "稿件检查失败，check_tex=$texStatus，statement_diff=$statementStatus"
}
```

两份入口分别按旧版本和当前工作树展开。阅读报告，逐一核对标签缺失、悬空引用、重复定义、文献键与数字变动。陈述对照不能覆盖全部独立公式和附录证明，须结合源文件差异复核假设、量词、不等式和推理。退出码为零不足以确认稿件无变化。

## 整章收尾及稿件提交前

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File paper\build.ps1
if ($LASTEXITCODE -ne 0) { throw '编译失败，请查对应日志' }
& $py -B -m pytest nr_audit/tests -q -p no:cacheprovider --basetemp=paper/tmp/$([guid]::NewGuid())
if ($LASTEXITCODE -ne 0) { throw '常规回归未通过' }
```

[构建脚本](../paper/build.ps1)先编译补充材料，再编译主稿，会更新两份受跟踪的 PDF。交叉引用变化时重复构建至两份 `.aux` 的标签及页码稳定。检查辅助文件完整性、实际载入关系、两份 `.log` 和 `.blg`，并查看受影响页面。以零警告为目标，分别报告既有与新增问题。脚本摘要只统计部分问题，水平溢出的统计门槛为 10 pt。文件被阅读器占用时勿强杀进程。

## 解除隔离计算的扩展核验

涉及相关计算或大阶段验收时，在常规回归之外执行。扩展测试会向自身目录写结果和日志，`--basetemp` 不能隔离这些写入。以下在独立副本中运行，所需的 `_runtime` 须已在本机就绪。

```powershell
$r = 'nr_audit/return_optimal_control_14d'
$d = "paper/tmp/$([guid]::NewGuid())"
$runtime = (Resolve-Path "$r/_runtime" -ErrorAction Stop).Path
$prevPath = $env:PYTHONPATH
$prevThreads = $env:OMP_NUM_THREADS
New-Item -ItemType Directory -Path "$d/$r/results","$d/r7_return" -ErrorAction Stop | Out-Null
Copy-Item r7_return/params.py,r7_return/alloc.py "$d/r7_return" -ErrorAction Stop
Copy-Item "$r/*.py","$r/tests" "$d/$r" -Recurse -ErrorAction Stop
Copy-Item "$r/results/references","$r/results/starts" "$d/$r/results" -Recurse -ErrorAction Stop
try {
    $env:PYTHONPATH = $runtime
    $env:OMP_NUM_THREADS = '1'
    & $py -B -m pytest "$d/$r" -q -p no:cacheprovider
    if ($LASTEXITCODE -ne 0) { throw '扩展回归未通过' }
} finally {
    $env:PYTHONPATH = $prevPath
    $env:OMP_NUM_THREADS = $prevThreads
}
```

最后复查状态和差异，只处理能确认由本轮产生的文件。不要批量还原或清理已有工作。交付时区分实际通过、失败、未运行及待作者决定的事项。
