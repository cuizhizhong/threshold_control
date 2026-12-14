"""NEW-4ax（N52）：外部审阅意见的局部修订与删去人口缩放命题；不新增计算，新读数可追溯到表中已有数值。"""
import json
import re
import subprocess

import pytest

from conftest import SRC
from text_identity import content_sha256

ROOT = SRC.ROOT
RES = SRC.HERE / 'results'
BV = (RES / 'new4bv/xian_theta_delta1p8.json').exists()
BW = (RES / 'new4bw_fig2.json').exists()


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


@pytest.fixture(scope='module')
def rec():
    return json.loads((RES / 'new4ax_scope.json').read_text(encoding='utf-8'))


def paper_text():
    main = text('paper/flatten_curve_analysis_cn.tex') + text('paper/flatten_curve_supplement_cn.tex')
    for d in ('paper/sections', 'paper/appendices', 'paper/supplement_sections'):
        for p in sorted((ROOT / d).glob('*.tex')):
            main += p.read_text(encoding='utf-8')
    return main


def test_removed_labels_absent_and_source_recorded(rec):
    s6 = text('paper/supplement_sections/S6_xian.tex')
    supp = text('paper/flatten_curve_supplement_cn.tex')
    for lab in rec['removed_labels']:
        assert '{' + lab + '}' not in s6, lab
    for f in ('paper/sections/08_discussion.tex',):
        assert 'prop:scaling' not in text(f)
    assert '人口缩放' not in s6 and '人口缩放' not in supp and 's=S/N' not in supp
    src = rec['removed_source']
    old = subprocess.run(['git', 'show', f"{src['commit']}:{src['path']}"], cwd=ROOT, capture_output=True).stdout
    assert content_sha256(old) == src['content_sha256'] and b'\\label{prop:scaling}' in old
    assert rec['scientific_activity'] == dict(ode_solves=0, optimization_solves=0, fits=0, redraws=0)


def test_new_readings_from_tables():
    xt = text('paper/sections/07_xian.tex')
    s6 = text('paper/supplement_sections/S6_xian.tex')
    summ = xt.split('\\label{tab:xian_summary}')[1].split('\\end{table}')[0]
    assert re.search(r'TDINN 控制 & 153 &', summ)
    if BV:
        assert r'\approx\num{16558}' in xt
    else:
        assert r'0.001N=\num{13163}' in xt
    # NEW-4ay（N53）：86 倍（感染者人数之比）改为每日追踪隔离人数的上下界
    if not (RES / 'new4ay_scope.json').exists():
        assert round(13163 / 153) == 86 and '约为 TDINN 峰值 $153$ 的 $86$ 倍' in xt
    assert '152.55' not in summ and '2105.63' not in summ
    if BV:
        assert r'表~\ref{tab:sup:five-regions}、\ref{tab:xian:joint-compare}' in s6
        assert '量级相同' not in s6 and '统一采用 2021 年分省每 10 万人重症监护床位数' in s6 and '按陕西省每 10 万人 $3.57$ 张' in s6
    else:
        # NEW-4bg（N61）：“这里采用全国的床位密度”改为“按全国的床位密度换算”
        national = '按全国的床位密度换算' if (ROOT / 'paper/revision_notes/NEW_4bg_supp.md').exists() else '这里采用全国的床位密度'
        assert '量级相同' not in s6 and national in s6


def test_text_fixes():
    xt = text('paper/sections/07_xian.tex')
    d = text('paper/sections/08_discussion.tex')
    j = text('paper/sections/04_joint_control.tex')
    # NEW-4au 追加第 20 节（N49）：上界改为直接写隔离比例的上界与接触率的下界
    au20 = '## 20 ' in text('paper/revision_notes/NEW_4au_ch4.md')
    bound = r'接触率都不低于仅减少接触启动时的 $\frac{c_0S_c}{S^*}$' if au20 else '两种措施的强度有共同的上界'
    assert '两种措施的最大强度都出现在启动时' not in j and bound in j
    # NEW-4bi（N63）：r_cont 改记 r_*；NEW-4bw 收紧第 8 章为 5 段
    assert ('隔离相对权重 $r\\le r_*$ 且 $S^*>S_{\\rm sw}$ 时' if BW else '当 $0<r\\le r_*$ 且 $S^*>S_{\\rm sw}$ 时') in d
    for m in ('nrRwBaseDiffPctNoret', 'nrRwBaseDiffPct', 'nrRwXianDiffPctNoret', 'nrRwXianDiffPct'):
        assert '\\' + m + '\\%' in d, m
    s6 = text('paper/supplement_sections/S6_xian.tex')
    assert '病例数据由 He、Tang 和 Xiao 提供' in s6
    assert '两类策略的差别不在强度' not in xt
    assert (r'图~\ref{fig:scenario1_summary_eta}' if BW else r'图~\ref{fig:scenario1_summary_eta}及补充材料第~\ref*{sec:sup:baseline-scan}~节') in d
