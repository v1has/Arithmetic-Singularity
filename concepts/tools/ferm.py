import sys,time,itertools,io,contextlib,signal
sys.path.insert(0,'/home/user/trishullab/fermat'); sys.dont_write_bytecode=True
from frame.knowledge_base import initial_concepts as I
from frame.productions.concepts import *
import logging; logging.disable(50)
R=[ExistsRule(),ForallRule(),NegateRule(),SpecializeRule(),MatchRule(),ComposeRule(),SizeRule()]
base=[I.create_divides_concept(),I.create_one_concept(),I.create_equality_concept(),I.create_leq_than_concept()]
pool=list(base); t0=time.time(); made=fail=0; errs={}
class TO(Exception): pass
def h(*a): raise TO()
signal.signal(signal.SIGALRM,h)
def grow(src,limit):
    global made,fail; new=[]
    for r in R:
        n=len(r.get_input_types()) if hasattr(r,'get_input_types') else 1
        for k in (1,2):
            for c in itertools.product(src,repeat=k):
                if time.time()-t0>limit: return new
                try:
                    with contextlib.redirect_stdout(io.StringIO()): ps=r.get_valid_parameterizations(*c)
                except Exception as e: errs[repr(e)[:60]]=errs.get(repr(e)[:60],0)+1; continue
                for p in ps:
                    try:
                        signal.alarm(3)
                        with contextlib.redirect_stdout(io.StringIO()): e=r.apply(*c,**p)
                        signal.alarm(0); made+=1; new.append(e)
                    except BaseException as e: signal.alarm(0); fail+=1; errs[repr(e)[:60]]=errs.get(repr(e)[:60],0)+1
    return new
l1=grow(pool,20); print('level 1',len(l1),'made',made,'failed',fail,round(time.time()-t0,1),'s'); print([c.name for c in l1][:40])
l2=grow(pool+l1,40); print('level 2 (time cap)',len(l2),'failed',fail,round(time.time()-t0,1),'s'); print([c.name for c in l2][:12]); print(sorted(errs.items(),key=lambda x:-x[1])[:5])
