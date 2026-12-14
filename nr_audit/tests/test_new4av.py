"""NEW-4av（N50）：第 8、9 章合并为“结论与讨论”一章；删去的内容在第 3、7 章与引言中仍有，标签保留。"""
import re

from conftest import SRC

ROOT = SRC.ROOT
BW = (SRC.HERE / 'results/new4bw_fig2.json').exists()


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def paragraphs(block):
    out = []
    for p in re.split(r'\n\s*\n', block.strip()):
        p = re.sub(r'^(\s*\\label\{[^}]*\}\s*\n)+', '', p)
        if p.strip() and not p.lstrip().startswith('\\') and not p.lstrip().startswith('%'):
            out.append(p.strip())
    return out


def test_merged_chapter_structure():
    main = text('paper/flatten_curve_analysis_cn.tex')
    assert '\\input{sections/08_discussion}' in main and '09_conclusion' not in main
    assert not (ROOT / 'paper/sections/09_conclusion.tex').exists()
    d = text('paper/sections/08_discussion.tex')
    assert re.findall(r'\\section\{([^}]*)\}', d) == ['结论与讨论'] and '\\subsection' not in d
    for lab in ('sec:discussion', 'sec:conclusion', 'sec:discussion:return', 'sec:dom:limits'):
        assert d.count(f'\\label{{{lab}}}') == 1, lab
    ps = paragraphs(d.split('\\label{sec:conclusion}')[1].split('\\FloatBarrier')[0])
    if BW:
        # NEW-4bw：第 8 章精简收紧为 5 个自然段（不分小节，保留 4 个标签）
        assert len(ps) == 5
        assert ps[0].startswith('本文在含密切接触者追踪与隔离的 SIR 型模型中')
        assert ps[3].startswith('正文利用 $S$ 的严格下降对各控制排序')
        assert ps[4].startswith('除隔离易感者不返回社区外') and '后续研究可重点围绕两方面展开' in ps[4]
        assert '\\label{sec:dom:limits}\n除隔离易感者不返回社区外' in d
    else:
        # 2026-12-11 第 8 章重排为 7 段（不分小节，保留 4 个标签）
        assert len(ps) == 7
        assert ps[0].startswith('本文在含密切接触者追踪与隔离的 SIR 型模型中')
        assert ps[4].startswith('正文利用 $S$ 的严格下降对各控制排序')
        assert ps[5].startswith('除隔离易感者不返回社区的假设外') and ps[6].startswith('后续工作可从以下三方面展开')
        # 局限一段：标签紧接在局限段之前
        assert '\\label{sec:dom:limits}\n除隔离易感者不返回社区的假设外' in d
    # NEW-4az（N54）：第 5.1 节删去与第 8 章展望段重复的半句，第 5 章不再引用该标签
    if not (ROOT / 'paper/revision_notes/NEW_4az_ch5.md').exists():
        assert '第~\\ref{sec:dom:limits}~节' in text('paper/sections/05_quadratic_cost.tex')


def test_removed_text_kept_elsewhere():
    d = text('paper/sections/08_discussion.tex')
    # 2026-12-11 第 8 章第 4 段恢复简短回扣既有联合优化文献 \cite{Zhou2024SPCI,Pollinger2023}（不复述方法细节）
    for gone in ('退出要求还限制了累计新增感染', '唯一确定', '0.7565', '下面讨论', '仍有待研究'):
        assert gone not in d, gone
    assert '\\cite{Zhou2024SPCI,Pollinger2023}' in d
    x = text('paper/sections/07_xian.tex')
    assert 'I_{\\rm cum}(t_2)\\ge\\beta(S_0-S_c)' in x and '根本原因在于退出条件不同' in x and '对任何使 $S$ 降至 $S_c$ 的控制都有硬下界' in x
    intro = text('paper/sections/01_introduction.tex')
    assert ('这些研究多以单一传播率刻画干预，沿容量运行时它由维持感染水平的条件唯一确定' if BW
            else '这些研究多以单一传播率表示干预，沿容量运行时，它由维持感染水平的条件唯一确定') in intro
    assert 'Pollinger\\cite{Pollinger2023}' in intro
    assert ('第~\\ref{sec:discussion}~节总结全文并讨论解除隔离的影响与局限' if BW
            else '第~\\ref{sec:discussion}~节总结全文，并讨论结果的意义、隔离易感者解除隔离返回社区的影响与局限。') in intro
    assert 'sec:conclusion' not in intro
    assert 'q_1\\approx0.7565' in text('paper/sections/03_single_control.tex')
