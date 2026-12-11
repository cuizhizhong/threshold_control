function solve_threshold(caseid,model,objective,weight,lib)
% 自由平台时长、固定退出状态的 OpenOCL 阈值控制问题。
if nargin<1, caseid='base'; end
if nargin<2, model='return14'; end
if nargin<3, objective='quadratic'; end
if nargin<4, weight=2; end
if nargin<5, lib='E:/work/optimal-threshold-control/optimal/OpenOCL-master 0104'; end
out=fullfile(fileparts(mfilename('fullpath')),'results');
stem=string(caseid)+"_"+model;
input=jsondecode(fileread(fullfile(out,stem+"_input.json")));
p=input.p;
p.objective=char(objective);
p.wq=weight;
tag=string(objective);
if strcmp(objective,'quadratic') && weight~=2, tag=tag+"_r"+strrep(num2str(weight),'.','p'); end
addpath(lib);
ocl.utils.startup(fullfile(out,'openocl_work'));
setenv('OCL_CASADI_SETUP','true');
previous=[];
levels=[20 40 80 160 320];
if strcmp(model,'main') && weight==2, levels=[levels 640 1280]; end
for n=levels
    options=ocl.casadi.CasadiOptions();
    options.ipopt.tol=3e-11;
    options.ipopt.constr_viol_tol=1e-11;
    options.ipopt.bound_relax_factor=0;
    options.ipopt.mu_strategy='adaptive';
    ocp=ocl.Problem([],@vars,@dynamics,@cost,'N',n,'d',3,'userdata',p,...
        'controls_regularization',false,'casadi_options',options,'verbose',false);
    ocp.setInitialBounds('s',input.y1(1));
    ocp.setInitialBounds('sq',input.y1(3));
    ocp.setEndBounds('s',p.sc);
    if p.omega>0
        % 在 s=sc 处向下退出的必要条件。
        upper=p.c0*(p.beta+(1-p.beta)*p.q0)*p.sc*p.theta/p.omega;
        ocp.setEndBounds('sq',0,min(1,upper));
    end
    mesh=linspace(0,1,n+1);
    nodes=reshape(mesh(1:end-1)+ocl.collocation.collocationPoints(3)'/n,1,[]);
    if isempty(previous), seeds=input.seeds; else, seeds=previous; end
    best=inf;
    for k=1:numel(seeds)
        prior=seeds(k);
        grid=linspace(0,1,numel(prior.s));
        g=ocp.getInitialGuess();
        for j=["s","sq"]
            name=char(j);
            g.states.get(name).set(interp1(grid,prior.(name),mesh,'linear'));
            g.integrator.states.get(name).set(interp1(grid,prior.(name),nodes,'linear'));
        end
        u=reshape(prior.lam,1,[]);
        g.controls.lam.set(repelem(u,n/numel(u)));
        g.h.set(prior.duration);
        [sol,times,info]=ocp.solve(g);
        state_times=times.states.value;
        r=struct('n',n,'seed',k,'duration',double(state_times(end)), ...
            'lam',reshape(sol.controls.lam.value,1,[]),'s',reshape(sol.states.s.value,1,[]), ...
            'sq',reshape(sol.states.sq.value,1,[]),'status',info.ipopt_stats.return_status, ...
            'success',logical(info.success),'objective',char(objective));
        % 用配点值的 Radau 权重计算原目标。
        sn=reshape(sol.integrator.states.s.value,3,n);
        a=p.sc./sn;
        x=a+(1-a).*r.lam;
        uc=1-x; uq=1-a./x;
        if strcmp(objective,'quadratic')
            density=uc.^2+p.wq*uq.^2;
        elseif strcmp(objective,'time')
            density=ones(size(uc));
        else
            error('未知优化目标');
        end
        w=[(16-sqrt(6))/36,(16+sqrt(6))/36,1/9];
        r.J=(r.duration/n)*sum(w*density);
        r.wq=weight;
        fid=fopen(fullfile(out,stem+"_"+tag+"_n"+n+"_seed"+k+".json"),'w');
        assert(fid>=0); fprintf(fid,'%s\n',jsonencode(r)); fclose(fid);
        fprintf('%s %s n=%d seed=%d %s J=%.10f T=%.8f\n',stem,objective,n,k,r.status,r.J,r.duration);
        if r.success && r.J<best
            best=r.J;
            previous=r;
        end
    end
    assert(isfinite(best),'本层没有成功收敛的初猜');
end
if strcmp(model,'main') && weight>2
    moving_knot(previous,input,p,out,stem+"_"+tag,options);
end
end

function moving_knot(prev,input,p,out,stem,opt)
% 等距网格可能把跳点锁在错误的节点。按数值控制最大的内部下降设置初猜，
% 两侧阶段时长都重新优化。连接处只要求状态连续，控制没有预设等式。
u=reshape(prev.lam,1,[]);
[~,cut]=min(diff(u(1:round(.85*numel(u)))));
previous_grid=linspace(0,prev.duration,numel(u)+1);
cut_time=previous_grid(cut+1);
opt.ipopt.tol=1e-12;
opt.ipopt.mu_min=1e-14;
for n=[70 140 280 560]
    b=linspace(0,1,n+1);
    grids={1-(1-b).^1.7,b.^1.7};
    stages=cell(1,2);
    for j=1:2
        stages{j}=ocl.Stage([],@vars,@dynamics,@cost,'N',diff(grids{j}),'d',3,'userdata',p);
    end
    stages{1}.setInitialStateBounds('s',input.y1(1));
    stages{1}.setInitialStateBounds('sq',input.y1(3));
    stages{2}.setEndStateBounds('s',p.sc);
    ocp=ocl.MultiStageProblem('stages',stages,'transitions',{@join},...
        'controls_regularization',false,'casadi_options',opt,'verbose',false);
    g=ocp.getInitialGuess();
    breaks=[0 cut_time prev.duration];
    for j=1:2
        m=breaks(j)+grids{j}*diff(breaks(j:j+1));
        nodes=reshape(m(1:end-1)+ocl.collocation.collocationPoints(3)' .*diff(m),1,[]);
        for id=["s","sq"]
            name=char(id);
            g{j}.states.get(name).set(interp1(previous_grid,prev.(name),m,'linear','extrap'));
            g{j}.integrator.states.get(name).set(interp1(previous_grid,prev.(name),nodes,'linear','extrap'));
        end
        g{j}.controls.lam.set(interp1(previous_grid,[prev.lam,prev.lam(end)],m(1:end-1)+diff(m)/2,'previous'));
        g{j}.h.set(diff(breaks(j:j+1)));
    end
    [sol,times,info]=ocp.solve(g);
    assert(info.success,'自由内部节点求解失败');
    r=struct('s',[],'sq',[],'lam',[],'grid',0,'J',0,'n',2*n,'wq',p.wq,...
        'success',true,'status',info.ipopt_stats.return_status,'objective','quadratic');
    for j=1:2
        time=reshape(times{j}.states.value,1,[]);
        sn=reshape(sol{j}.integrator.states.s.value,3,n);
        allocation=reshape(sol{j}.controls.lam.value,1,[]);
        a=p.sc./sn;
        x=a+(1-a).*allocation;
        loss=(1-x).^2+p.wq*(1-a./x).^2;
        w=[(16-sqrt(6))/36,(16+sqrt(6))/36,1/9];
        r.J=r.J+sum(diff(time).*(w*loss));
        for id=["s","sq"]
            v=reshape(sol{j}.states.get(char(id)).value,1,[]);
            if j==2, v=v(2:end); end
            r.(char(id))=[r.(char(id)),v];
        end
        r.grid=[r.grid,r.grid(end)+time(2:end)-time(1)];
        r.lam=[r.lam,allocation];
    end
    r.duration=r.grid(end);
    r.knot_time=r.grid(n+1);
    r.knot_z=r.s(n+1)/p.sc;
    fprintf('%s movable n=%d J=%.11f T=%.9f knot=%.8f\n',stem,2*n,r.J,r.duration,r.knot_z);
    fid=fopen(fullfile(out,stem+"_movable"+(2*n)+".json"),'w');
    assert(fid>=0); fprintf(fid,'%s\n',jsonencode(r)); fclose(fid);
    prev=r;
    previous_grid=r.grid;
    cut_time=r.knot_time;
end
end

function join(ch,x0,xF)
ch.add(x0.s,'==',xF.s);
ch.add(x0.sq,'==',xF.sq);
end

function vars(v)
p=v.userdata;
v.addState('s','lb',p.sc,'ub',1);
v.addState('sq','lb',0,'ub',1);
v.addControl('lam','lb',0,'ub',1);
end

function dynamics(d,x,~,u,~)
p=d.userdata;
% cs=c*S/N。平衡条件给出 c*(1-q)*S/N=gamma/beta。
cs=p.c0*(p.sc+u.lam*(x.s-p.sc));
infected=p.beta*cs*p.theta;
isolated=(1-p.beta)*(cs-p.gamma/p.beta)*p.theta;
d.setODE('s',-infected-isolated+p.omega*x.sq);
d.setODE('sq',isolated-p.omega*x.sq);
end

function cost(ch,x,~,u,~)
p=ch.userdata;
a=p.sc/x.s;
ratio=a+(1-a)*u.lam;
uc=1-ratio;
uq=1-a/ratio;
if strcmp(p.objective,'quadratic')
    ch.add(uc^2+p.wq*uq^2);
elseif strcmp(p.objective,'time')
    ch.add(1);
else
    error('未知优化目标');
end
end
