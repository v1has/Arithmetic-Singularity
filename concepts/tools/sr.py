import sys,math,numpy as np,time
from pysr import PySRRegressor
w=sys.argv[1]=='with'; X=[];y=[]
for m in range(2,25):
    for a in range(1,m): X.append((a,m)); y.append(len({a*x%m for x in range(m)}))
X=np.array(X,float); y=np.array(y,float)
ops=["+","-","*","/","mod"]+(["gcd2(x::T,y::T) where {T} = (isfinite(x)&&isfinite(y)&&abs(x)<1000&&abs(y)<1000) ? T(gcd(round(Int,x),round(Int,y))) : T(NaN)"] if w else [])
import sympy
t=time.time(); r=PySRRegressor(binary_operators=ops,extra_sympy_mappings={"gcd2":sympy.Function("gcd2")} if w else None,niterations=1000,timeout_in_seconds=30,maxsize=16,progress=False,verbosity=0,parallelism='serial',deterministic=True,random_state=0,temp_equation_file=True)
r.fit(X,y,variable_names=["a","m"]); b=r.get_best(); e=r.equations_; j=e.loss.idxmin(); print(sys.argv[1],'best loss',float(e.loss[j]),e.equation[j],round(time.time()-t),'s')
