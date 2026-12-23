from fast import *; import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def img(d,b,slice3=None):
    G,nx,dep,rec,lab,per,sz=solve(d,b)
    M=np.zeros((b,b)); L=np.zeros((b,b))
    M[G[:,0],G[:,1]]=dep; M[G[:,1],G[:,0]]=dep
    return M
fig,ax=plt.subplots(3,4,figsize=(24,18))
for a,(d,b) in zip(ax.flat,[(4,320),(4,640),(4,512),(4,384),(4,448),(4,300),(4,341),(4,1000),(5,320),(5,512),(5,333),(5,640)]):
    M=img(d,b); a.imshow(M.T,origin='lower',cmap='inferno',interpolation='nearest'); a.set_title(f"d={d} b={b} max={M.max():.0f}"); a.axis('off')
plt.tight_layout(); plt.savefig(sys.argv[1]+'/fields_2d_infall_time.png',dpi=60)
