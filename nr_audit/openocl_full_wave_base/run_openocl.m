function run_openocl(rootlib,resume)
% 由粗至细求解四个自由控制问题。仅写本目录内的 results。
if nargin < 1 || isempty(rootlib)
    rootlib = 'E:/work/optimal-threshold-control/optimal/OpenOCL-master 0104';
end
if nargin < 2, resume = false; end
out = fullfile(fileparts(mfilename('fullpath')), 'results');
raw = fullfile(out, 'mesh');
if ~isfolder(raw), mkdir(raw); end
addpath(rootlib);
ocl.utils.startup(fullfile(out,'openocl_work'));
setenv('OCL_CASADI_SETUP','true');
env = struct('MATLAB',version,'OpenOCL_root',rootlib,'CasADi',casadi.CasadiMeta.version(), ...
    'solver','IPOPT','linear_solver','mumps','radau_nodes',3,'controls_regularization',false);
fid = fopen(fullfile(out,'solver_environment.json'),'w','n','UTF-8');
assert(fid>=0,'无法写入求解环境');
fprintf(fid,'%s\n',jsonencode(env,'PrettyPrint',true));
fclose(fid);
params = jsondecode(fileread(fullfile(out,'parameters.json')));
% 前两层仅改变窗口，后续在相同窗口内加密。
windows = [60 90 90 90 90 90 90];
steps = [.4 .4 .2 .1 .05 .025 .0125];
for model = ["main","return14"]
    reference = readmatrix(fullfile(out,model+"_reference.csv"));
    [~,ind] = unique(reference(:,1),'last');
    reference = reference(ind,:);
    for objective = ["quadratic","linear"]
        warm = [];
        for level = 1:numel(steps)
            T = windows(level);
            h = steps(level);
            fineEnd = 16 + 16*(model == "return14");
            mesh = [0:h:fineEnd, (fineEnd+1):T];
            p = params;
            p.omega = double(model == "return14")/14;
            p.quadratic = objective == "quadratic";
            % 分段常值控制的区间内部也可能出现峰值；留随 h^2 消失的余量。
            p.margin = 0.015*h*h + 1e-7;
            opt = ocl.casadi.CasadiOptions();
            opt.ipopt.tol = 2e-10;
            opt.ipopt.constr_viol_tol = 1e-10;
            opt.ipopt.bound_relax_factor = 0;
            opt.ipopt.mu_strategy = 'adaptive';
            opt.ipopt.max_iter = 900;
            ocp = ocl.Problem(T,@variables,@dynamics,@cost,'N',diff(mesh)/T,'d',3, ...
                'userdata',p,'controls_regularization',false,'casadi_options',opt,'verbose',false);
            ocp.setInitialBounds('s',p.S0/p.N);
            ocp.setInitialBounds('li',log(p.I0/p.eta));
            if p.omega>0, ocp.setInitialBounds('sq',p.Sq0/p.N); end
            seeds = ["threshold","early","isolation"];
            if level > 1, seeds = "warm"; end
            best = inf;
            next = [];
            for seed = seeds
                stem = sprintf('%s_%s_L%d_%s',model,objective,level,seed);
                filename = fullfile(raw,[stem '.mat']);
                if resume && isfile(filename)
                    cached = load(filename,'run');
                    r = cached.run;
                else
                    g = ocp.getInitialGuess();
                    initialize(g,reference,warm,mesh,p,seed);
                    [sol,~,info] = ocp.solve(g);
                    r = struct('t',mesh,'s',row(sol.states.s.value),'li',row(sol.states.li.value), ...
                        'uc',row(sol.controls.uc.value),'uq',row(sol.controls.uq.value), ...
                        'sq',zeros(size(mesh)),'level',level,'T',T,'h',h,'margin',p.margin, ...
                        'success',logical(info.success),'status',info.ipopt_stats.return_status, ...
                        'iter',info.ipopt_stats.iter_count,'seed',char(seed),'model',char(model),'objective',char(objective));
                    if p.omega>0, r.sq = row(sol.states.sq.value); end
                    r.J1 = sum(diff(mesh).*(r.uc+r.uq));
                    r.J2 = sum(diff(mesh).*(r.uc.^2+2*r.uq.^2));
                    run = r; %#ok<NASGU>
                    save(filename,'run','-v7');
                end
                value = r.J1;
                if p.quadratic, value = r.J2; end
                fprintf('%s  %s  objective %.10f\n',stem,r.status,value);
                if r.success && value < best
                    best = value;
                    next = r;
                end
            end
            assert(~isempty(next),'No successful candidate for %s %s level %d',model,objective,level);
            warm = next;
        end
    end
end
end

function v = row(v)
v = reshape(v,1,[]);
end

function variables(v)
p = v.userdata;
v.addState('s','lb',0,'ub',1);
v.addState('li','ub',log1p(-p.margin));
if p.omega>0, v.addState('sq','lb',0,'ub',1); end
v.addControl('uc','lb',0,'ub',1);
v.addControl('uq','lb',0,'ub',1);
end

function dynamics(d,x,~,u,~)
p = d.userdata;
c = p.c0*(1-u.uc);
q = p.q0+(1-p.q0)*u.uq;
exposure = c*x.s*(p.eta/p.N)*exp(x.li);
release = 0;
if p.omega>0
    release = p.omega*x.sq;
    d.setODE('sq',(1-p.beta)*q*exposure-release);
end
d.setODE('s',-(p.beta+(1-p.beta)*q)*exposure+release);
d.setODE('li',p.beta*c*(1-q)*x.s-p.gamma);
end

function cost(ch,~,~,u,~)
if ch.userdata.quadratic
    ch.add(u.uc^2+2*u.uq^2);
else
    ch.add(u.uc+u.uq);
end
end

function initialize(g,ref,warm,mesh,p,seed)
mid = mesh(1:end-1)+diff(mesh)/2;
tau = ocl.collocation.collocationPoints(3)';
nodes = reshape(mesh(1:end-1)+tau.*diff(mesh),1,[]);
if seed == "warm"
    times = warm.t;
    vals = [warm.s; warm.li; warm.sq]';
    % 延长窗口时用上一条末端的常规衰减率外推 log(I/eta)。
    state = @(t) interp1(times,vals,min(t,times(end)),'linear') + ...
        max(t(:)-times(end),0)*[0,min(0,p.beta*p.c0*(1-p.q0)*warm.s(end)-p.gamma),0];
    ctrls = interp1(times,[warm.uc,0;warm.uq,0]',min(mid,times(end)),'previous');
else
    state = @(t) interp1(ref(:,1),[ref(:,2)/p.N,log(ref(:,3)/p.eta),ref(:,4)/p.N],t,'linear');
    ahead = double(seed == "early")*1.2;
    ctrls = interp1(ref(:,1),ref(:,9:10),mid+ahead,'linear');
    if seed == "early"
        ctrls(:,1) = min(1,ctrls(:,1)+.16*exp(-((mid'-2)/2).^2));
    elseif seed == "isolation"
        ctrls(:,2) = 1-(1-ctrls(:,1)).*(1-ctrls(:,2));
        ctrls(:,1) = 0;
    end
end
X = state(mesh);
V = state(nodes);
names = {'s','li','sq'};
for j=1:(2+double(p.omega>0))
    g.states.get(names{j}).set(X(:,j)');
    g.integrator.states.get(names{j}).set(V(:,j)');
end
g.controls.uc.set(ctrls(:,1)');
g.controls.uq.set(ctrls(:,2)');
end
