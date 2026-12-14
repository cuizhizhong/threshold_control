"""NEW-4bw（2026-12-14）：正文图 2 精简为 2×2、四处实质性硬伤修正、移除附录 B 载入与全文主线精简核验。"""
import hashlib
import json
import math
import re

import pytest

from conftest import SRC

ROOT = SRC.ROOT
RES = SRC.HERE / 'results'
RECEIPT = RES / 'new4bw_fig2.json'
TEXT_WIDTH_MM = 452.9679 / 72 * 25.4


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_new4bw_fig2_receipt_fonts_and_use():
    rec = json.loads(RECEIPT.read_text(encoding='utf-8'))
    out = rec['output']
    assert out['pdf'] == 'paper/figures/new4bw/Fig2.pdf'
    assert sha(out['pdf']) == out['sha256']
    assert rec['superseded']['path'] == 'paper/figures/new4bj/Fig2.pdf'
    assert sha(rec['superseded']['path']) == rec['superseded']['sha256']
    assert abs(out['size_mm'][0] - TEXT_WIDTH_MM) < 0.05
    assert out['fonts'] and all(re.search(r'TimesNewRoman|STIXGeneral', f) for f in out['fonts']), out['fonts']
    assert min(float(s) for s in out['text_sizes_pt']) >= 8.5
    c = rec['checks']
    assert abs(c['t1'] - 3.175) < 5e-4 and abs(c['q1'] - 0.7565) < 5e-5
    assert abs(c['dt'] - 5.903) < 5e-4 and abs(c['I_peak_base'] - 300.4) < 0.05
    assert c['I_dev_on_arc'] < 1e-6 and c['Sq_end_ctrl'] > 6 * c['Sq_end_base'] > 0
    ch3 = text('paper/sections/03_single_control.tex')
    assert r'\includegraphics[width=\textwidth]{figures/new4bw/Fig2.pdf}' in ch3
    assert 'figures/new4bj/Fig2.pdf' not in ch3
    assert '(a)–(d) 依次为 $I$、$S$、$S_q$、$q$' in ch3


def test_four_substantive_fixes():
    xt = text('paper/sections/07_xian.tex')
    s6 = text('paper/supplement_sections/S6_xian.tex')
    # 1. r_* 与 r_hat 均随 b = (1-β)(1-q0) 严格递增（数值验证 + 文本修正）
    bs = [0.1, 0.25, 0.4, 0.55, 0.7, 0.85]
    r_stars = [16.0 / (b + math.sqrt(b * b - 8.0 * b + 8.0)) ** 2 for b in bs]
    z_sws = [(3.0 + math.sqrt(9.0 - 8.0 * b)) / 2.0 for b in bs]
    r_hats = [(z / (z - 1.0)) ** 2 for z in z_sws]
    assert all(a < c for a, c in zip(r_stars, r_stars[1:]))
    assert all(a < c for a, c in zip(r_hats, r_hats[1:]))
    assert '均随 $b=(1-\\beta)(1-q_0)$ 严格递增' in xt
    assert '均随 $b=(1-\\beta)(1-q_0)$ 递减' not in xt

    # 2. 拆清 1/delta_q 抬高最大阈值比例与 q0 通过常规控制再生数和切换条件影响干预过程
    assert '缩短隔离感染者的平均停留时间可以提高阈值比例 $\\theta_{\\max}$，常规隔离比例则通过改变常规控制再生数和最优控制的切换条件影响干预过程' in xt
    assert '提高常规追踪隔离比例并缩短隔离感染者的平均停留时间，既有助于抬高允许阈值' not in xt

    # 3. 表 2 表注改引式 (2.11) 被积函数在 [0, t_end] 积分，不再误引状态积分式 (5.1)
    assert r'$J$ 按式\eqref{eq:cost:J}的被积函数在同一权重下自 $t=0$ 积分至清零' in xt
    assert r'$J$ 按式\eqref{eq:joint:cost}' not in xt

    # 4. 校验五地数据仍满足 2b < S^*/S_c，且补充表 S1 已移除 2b 拐点注记与总病例相对误差行
    five = json.loads((RES / 'new4bv/five_regions_summary.json').read_text(encoding='utf-8'))
    for r in five['regions']:
        st = r['structure']
        assert st['two_b'] < st['z_star']
        assert st['has_inflection'] == (1.0 < st['two_b'] < st['z_star'])
    assert '总病例相对误差 &' not in s6 and '$2b$' not in s6 and '内部拐点充要条件' not in s6


def test_streamlining_and_preserved_archives():
    # 附录 B 不再载入主稿，但历史源文件只读保留
    main = text('paper/flatten_curve_analysis_cn.tex')
    assert 'B_control_cost' not in main
    assert (ROOT / 'paper/appendices/B_control_cost.tex').exists()
    app_a = text('paper/appendices/A_proofs_sensitivity.tex')
    for gone in ('app:cost', 'eq:s1:Sstar-beta-sign', 'eq:s1:Sstar-q0-sign', '引理~\\ref{lem:model:balance}的证明'):
        assert gone not in app_a, gone

    # 第 2 节保留引理 2.2 且证明在正文；推论 2.3 改为随文陈述；补充 S1 同步更新引用
    m2 = text('paper/sections/02_model.tex')
    assert r'\label{lem:model:balance}' in m2 and '即式\\eqref{eq:model:balance}几乎处处成立。' in m2
    assert 'cor:model:below-threshold' not in m2
    s1 = text('paper/supplement_sections/S1_medical.tex')
    assert 'cor:model:below-threshold' not in s1 and r'\ref*{sec:model:control-class}' in s1

    # 引言删去滑模旁支；第 3 节保留式 (3.9) 与推论 3.7；第 5 节保留 r_*(b) 导数；第 8 节删去 S_hat 解析式展望
    intro = text('paper/sections/01_introduction.tex')
    assert 'Xiao2012Sliding' not in intro and '滑模' not in intro
    ch3 = text('paper/sections/03_single_control.tex')
    assert r'\label{eq:s1:q-time-explicit}' in ch3 and r'\label{cor:s1:threshold-infections}' in ch3
    ch5 = text('paper/sections/05_quadratic_cost.tex')
    assert r'1-\frac{4-b}{\sqrt{(4-b)^2-8}}<0' in ch5
    d8 = text('paper/sections/08_discussion.tex')
    assert '切换状态 $\\hat S$ 的存在唯一性' not in d8 and '后续研究可重点围绕两方面展开' in d8
    xt = text('paper/sections/07_xian.tex')
    assert '同一权重 $r=2.63$ 恰好在五地同时呈现出第~\\ref{sec:joint:cost-structure}~节所述的全部三类最优控制结构' in xt
    assert '在暴发初期病例较少时果断实施早期压制更具优势' in xt
    assert '只要常规控制再生数显著大于 $1$' in xt
    ch6 = text('paper/sections/06_numerics.tex')
    assert '直接跳变时高组合为仅隔离控制，内部跳变时两侧均为两种措施并用' in ch6
    assert '同一 $S$ 上，$r$ 越大接触率与隔离比例均不增' in ch6
    assert '基准模型假设隔离易感者在清零前不释放' in m2
