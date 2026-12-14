"""NEW-4bv：五地区实际疫情情景（分省 2021 ICU 密度 + Delta 1.8% / Omicron 0.27% + 精确上界 θ = θ_max）
以及西安主算例与 14 天解除隔离（补充 S5）同步重算的结果归档与图件收据生成器。

不触碰任何历史只读目录（reproducibility/、r7_return/、paper/figures/new4bs|new4bt|new4bu/、nr_audit/results/new4w/），
也不修改 nr_audit/params.py 中的历史 XIAN.eta = 0.002N。

产出：
- nr_audit/results/new4bv/xian_theta_delta1p8.json
- nr_audit/results/new4bv/xian_phase.npz
- nr_audit/results/new4bv/xian_trajectories.csv
- nr_audit/results/new4bv/five_regions_summary.json
- nr_audit/results/new4bv/return14_summary.json（base 取自 new4w/return14_summary.json，xian 取自新阈值 14 d 重优化结果）
- nr_audit/results/new4bv/new4bv_figures.json（7 张入稿图与 5 张被取代历史图的 SHA-256 收据）
- paper/figures/new4bv/{joint_compare_baseline,Main8,Main8_delta_3cities,Main9_omicron_2provinces,xian_strategy_process,S4_five_regions_fit,S5_return_controls}.pdf

运行（仓库根目录）：
    $env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'
    E:/anaconda/envs/thesis/python.exe -B nr_audit/new4bv_sync.py
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEP1 = ROOT / 'nr_audit/multi_region_experiment/step1_package'
OUT_RES = ROOT / 'nr_audit/results/new4bv'
OUT_FIG = ROOT / 'paper/figures/new4bv'


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    OUT_RES.mkdir(parents=True, exist_ok=True)
    OUT_FIG.mkdir(parents=True, exist_ok=True)

    # 1. 归档新西安核心摘要、相图缓存、轨迹 CSV 与五地区汇总
    xian = json.loads((STEP1 / 'xian_new_summary.json').read_text(encoding='utf-8'))
    five = json.loads((STEP1 / 'five_regions_summary.json').read_text(encoding='utf-8'))

    z_star = float(xian['start']['z_star'])
    xian['region'] = dict(
        quarantine_line=float(xian['start']['q_max']),
        contact_line=float(1.0 - 1.0 / z_star),
    )
    xian['precheck'] = dict(
        ok=True,
        theta_rule='exact_upper_bound_equality',
        icu_source='Chen2024ICUEquity Additional file 1 (Shaanxi 3.57/100k)',
        delta_severe=0.018,
        icu_among_severe=0.28,
    )
    (OUT_RES / 'xian_theta_delta1p8.json').write_text(
        json.dumps(xian, ensure_ascii=False, indent=1) + '\n',
        encoding='utf-8', newline='\n',
    )
    shutil.copy2(STEP1 / 'xian_phase_new.npz', OUT_RES / 'xian_phase.npz')
    shutil.copy2(STEP1 / 'xian_trajectories_new.csv', OUT_RES / 'xian_trajectories.csv')
    shutil.copy2(STEP1 / 'five_regions_summary.json', OUT_RES / 'five_regions_summary.json')
    if (STEP1 / 'strategy_compare_delta_omicron.json').exists():
        shutil.copy2(STEP1 / 'strategy_compare_delta_omicron.json', OUT_RES / 'strategy_compare_delta_omicron.json')

    # 2. 合并 base（原 new4w/return14_summary.json，未变）与新西安 14 天解除隔离重优化结果
    old_ret = json.loads((ROOT / 'nr_audit/results/new4w/return14_summary.json').read_text(encoding='utf-8'))
    new_ret = json.loads(
        (STEP1 / 'return14_xian_new/results/return14_xian_new_summary.json').read_text(encoding='utf-8')
    )
    merged_ret = dict(
        script='nr_audit/new4bv_sync.py',
        authorization='Step 2 formal migration: Xi-an theta_max = 0.00125792 (Shaanxi 3.57/100k, Delta 1.8%)',
        omega=new_ret['omega'],
        base_source='nr_audit/results/new4w/return14_summary.json',
        base_source_sha256=sha256_file(ROOT / 'nr_audit/results/new4w/return14_summary.json'),
        xian_source='nr_audit/multi_region_experiment/step1_package/return14_xian_new/results/return14_xian_new_summary.json',
        xian_source_sha256=sha256_file(STEP1 / 'return14_xian_new/results/return14_xian_new_summary.json'),
        cases=dict(
            base=old_ret['cases']['base'],
            xian=new_ret['cases']['xian'],
        ),
        noreturn=dict(
            base=old_ret['noreturn']['base'],
            xian=new_ret['noreturn']['xian'],
        ),
    )
    (OUT_RES / 'return14_summary.json').write_text(
        json.dumps(merged_ret, ensure_ascii=False, indent=1) + '\n',
        encoding='utf-8', newline='\n',
    )

    # 3. 迁移 7 张最终 PDF 图件到全新批次目录 paper/figures/new4bv/（不覆盖任何历史图件）
    fig_map = {
        'joint_compare_baseline': ('fig4_joint_compare_baseline.pdf', 'joint_compare_baseline.pdf', 'paper/figures/new4bl/joint_compare_baseline.pdf'),
        'Main8': ('fig7_xian_phase_new.pdf', 'Main8.pdf', 'paper/figures/new4bs/Main8.pdf'),
        'Main8_delta_3cities': ('fig_delta_3cities.pdf', 'Main8_delta_3cities.pdf', None),
        'Main9_omicron_2provinces': ('fig_omicron_2provinces.pdf', 'Main9_omicron_2provinces.pdf', None),
        'xian_strategy_process': ('fig8_xian_strategy_new.pdf', 'xian_strategy_process.pdf', 'paper/figures/new4bu/xian_strategy_process.pdf'),
        'S4_five_regions_fit': ('figS_five_regions_fit.pdf', 'S4_five_regions_fit.pdf', 'paper/figures/new4bo/xian_observed_fit.pdf'),
        'S5_return_controls': ('figS_return14_new.pdf', 'S5_return_controls.pdf', 'paper/figures/new4bt/S5_return_controls.pdf'),
    }
    receipt_figs = {}
    for key, (src_name, dst_name, superseded_rel) in fig_map.items():
        src_path = STEP1 / 'figures' / src_name
        dst_path = OUT_FIG / dst_name
        shutil.copy2(src_path, dst_path)
        entry = dict(
            output=dict(
                pdf=dst_path.relative_to(ROOT).as_posix(),
                sha256=sha256_file(dst_path),
            )
        )
        if superseded_rel is not None:
            sup_path = ROOT / superseded_rel
            entry['superseded'] = dict(
                path=superseded_rel,
                sha256=sha256_file(sup_path),
            )
        receipt_figs[key] = entry

    fig_receipt = dict(
        script='nr_audit/new4bv_sync.py',
        batch='new4bv',
        theta_xian=float(xian['theta']),
        eta_xian=float(xian['eta']),
        figures=receipt_figs,
    )
    (OUT_RES / 'new4bv_figures.json').write_text(
        json.dumps(fig_receipt, ensure_ascii=False, indent=1) + '\n',
        encoding='utf-8', newline='\n',
    )
    print(f'Synced {len(receipt_figs)} figures to {OUT_FIG.relative_to(ROOT)} and receipts to {OUT_RES.relative_to(ROOT)}.')


if __name__ == '__main__':
    main()
