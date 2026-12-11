"""把两种求解器给出的平台控制转为开环时间函数，从完整初值独立积分。"""
import csv
import json

import numpy as np
from threshold import AUDIT, OUT, controls, integrate, parameters, rhs, start


def replay(label,answer,p):
    pre=start(p)
    t1=pre.t[-1]
    y=pre.y[:,-1]
    duration=answer['duration']
    t2=t1+duration
    lam=answer['lam'] if 'lam' in answer else answer['lambda_values']
    grid=t1+np.array(answer.get('grid',np.linspace(0,duration,len(lam)+1)))
    reduced=y[[0,2]].copy()
    path=[]
    plateau_dev=0.
    max_slope=-np.inf
    mass_error=0.
    def record(sol,control):
        nonlocal mass_error
        count=min(1201,max(3,int(np.ceil((sol.t[-1]-sol.t[0])/.2))+1))
        for t in np.linspace(sol.t[0],sol.t[-1],count):
            z=sol.sol(t)
            c,q=control(t)
            pop=np.r_[z[0],np.exp(z[1]),z[2:5]]*p['N']
            mass_error=max(mass_error,abs(pop.sum()-p['N']))
            path.append([t,*pop,c,q,z[5],z[6]])
    routine=lambda t:(p['c0'],p['q0'])
    record(pre,routine)
    for a,b,allocation in zip(grid[:-1],grid[1:],lam):
        def reduced_rhs(t,state):
            s,sq=state
            c,q=controls(p,s,allocation)
            flow=c*s*p['theta']
            isolated=(1-p['beta'])*q*flow
            return [-p['beta']*flow-isolated+p['omega']*sq,isolated-p['omega']*sq]
        # 在每段先产生时间控制，完整五仓室方程随后只能读取这对时间函数。
        red=integrate(reduced_rhs,[a,b],reduced)
        ctrl=lambda t: controls(p,red.sol(t)[0],allocation)
        sol=integrate(lambda t,y: rhs(p,y,*ctrl(t)),[a,b],y)
        tt=np.linspace(a,b,11)
        plateau_dev=max(plateau_dev,np.max(abs(np.exp(sol.sol(tt)[1])*p['N']-p['eta'])))
        max_slope=max(max_slope,reduced_rhs(a,reduced)[0],reduced_rhs(b,red.y[:,-1])[0])
        record(sol,ctrl)
        y=sol.y[:,-1]
        reduced=red.y[:,-1]
    exit_err=(y[0]-p['sc'])*p['N']
    J1,J2=y[5:7]
    def cleared(t,y):
        return y[1]+np.log(p['N'])
    cleared.direction=-1
    def crest(t,y):
        return y[0]-p['sc']
    crest.direction=-1
    def safe(t,y):
        return y[0]+(y[2] if p['omega'] else 0.)-p['sc']
    safe.direction=-1
    end=t2+max(120.,.8*duration)
    sol=integrate(lambda t,y:rhs(p,y,*routine(t)),[t2,end],y,
                  events=(cleared,crest,safe),max_step=.5)
    after=sol.y[:,-1]
    assert safe(end,after)<0 and len(sol.t_events[0])==1
    peaks=np.r_[y[1],after[1],sol.y_events[1][:,1] if len(sol.y_events[1]) else []]
    post_excess=max(0.,np.exp(peaks.max())*p['N']-p['eta'])
    record(sol,routine)
    clear_y=sol.y_events[0][0]
    out=dict(method=label,segments=len(lam),duration=duration,t1=t1,t2=t2,
             J1=J1,J2=J2,Icum_cut=p['S0']+p['Sq0']-(clear_y[0]+clear_y[2])*p['N'],
             cutoff=sol.t_events[0][0],exit_S_residual_people=exit_err,
             max_platform_abs_error_people=plateau_dev,post_excess_people=post_excess,
             max_piece_endpoint_slope=max_slope,mass_error_people=mass_error,
             tail_U=after[[0,2]].sum()*p['N'],tail_time=end)
    # 当前两组候选在平台上单调下降。每个常分配段的 (s,sq) 是二维仿射系统，
    # 两个非对角元非负，特征值为实数，s' 在段内至多一次变号。
    assert max_slope<0 and abs(exit_err)/p['N']<2e-8 and plateau_dev/p['eta']<1e-9 and post_excess/p['eta']<1e-9, out
    opt_value=duration if answer.get('objective')=='time' else J2
    assert abs(opt_value-answer['J'])<2e-8*max(1,opt_value) and mass_error/p['N']<1e-10, out
    np.savetxt(OUT/f'{label}_trajectory.csv',np.array(path),delimiter=',',comments='',
               header='t,S,I,Sq,Iq,R,c,q,J1,J2',fmt='%.15g')
    return out


def main():
    p=parameters('base','return14')
    prefix='base_return14'
    shooting=json.loads((OUT/f'{prefix}_shoot_best.json').read_text())
    ocl=json.loads((OUT/f'{prefix}_quadratic_n320_seed1.json').read_text())
    same_mesh=json.loads((OUT/f'{prefix}_quadratic_n80_seed1.json').read_text())
    assert shooting['solver_success'] and ocl['success'] and same_mesh['success']
    rows=[replay('OpenOCL',ocl,p),replay('OpenOCL80',same_mesh,p),replay('shooting',shooting,p)]
    prior=json.loads((AUDIT/'results/new4w/return14_summary.json').read_text(encoding='utf-8'))
    manuscript=prior['cases']['base']['optimization']['cost']['final_replay']
    for r in rows:
        r['J2_minus_paper']=r['J2']-manuscript['J']
    with (OUT/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(rows,indent=2))


if __name__=='__main__':
    main()
