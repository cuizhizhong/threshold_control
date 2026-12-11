"""以常隔离或均匀分配为初猜，重新求解补充模型的二次成本打靶问题。"""
import argparse
import json
import sys

import numpy as np
from threshold import AUDIT, OUT, prepare

sys.path.insert(0,str(AUDIT/'new4w_return14'))
from shooting import solve


def run(case):
    inp = prepare(case,'return14')
    name = f'{case}_return14_shoot'
    best = None
    for n in [20,40,80]:
        if best is None:
            seeds = [(seed['duration'],np.repeat(seed['lam'],n)) for seed in inp['seeds'][:2]]
        else:
            seeds = [(best['duration'],np.repeat(best['lambda_values'],2))]
        candidates=[]
        for index,(dt,u) in enumerate(seeds):
            answer=solve(case,'cost',dt,u,n_segments=n,ftol=2e-13,maxiter=600,seed_label=f'n{n}_{index}')
            (OUT/f'{name}_{n}_{index}.json').write_text(json.dumps(answer,indent=2),encoding='utf-8')
            print(name,n,index,answer['solver_success'],answer['J'],answer['duration'],flush=True)
            if answer['solver_success'] and abs(answer['terminal_residual_N'])<2e-9 and answer['min_inequality']>=-2e-9:
                candidates.append(answer)
        if not candidates:
            raise ArithmeticError(f'打靶在 {n} 段无可行候选')
        best=min(candidates,key=lambda r:r['J'])
    (OUT/f'{name}_best.json').write_text(json.dumps(best,indent=2),encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('case',choices=['base','xian'],default='base',nargs='?')
    run(parser.parse_args().case)
