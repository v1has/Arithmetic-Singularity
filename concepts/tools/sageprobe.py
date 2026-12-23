try:
    from passagemath_combinat import *
except Exception: pass
import importlib
for m in ['sage.all__sagemath_combinat','sage.dynamics.finite_dynamical_system','sage.dynamics.finite_dynamical_system_catalog','sage.combinat.partition','sage.databases.findstat','sage.databases.oeis']:
    try: importlib.import_module(m); print('ok',m)
    except Exception as e: print('--',m,repr(e)[:120])
try:
    import sage.dynamics.finite_dynamical_system_catalog as c
    D=c.bulgarian_solitaire(8); print(type(D).__name__, [len(x) for x in D.cycles()], [m for m in dir(D) if not m.startswith('_')][:30])
except Exception as e: print(repr(e)[:200])
