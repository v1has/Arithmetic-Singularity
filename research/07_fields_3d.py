from fast import *; import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, itertools
b=96; 
def vol(d):
    G,nx,dep,rec,lab,per,sz=solve(d,b); V=np.zeros((b,)*3)
    for p in itertools.permutations(range(3)): V[tuple(G[:,p].T)]=dep
    return V,G,dep,rec
fig,ax=plt.subplots(2,6,figsize=(30,10))
for r,d in enumerate((7,6)):
    V,G,dep,rec=vol(d); print(d,"max",dep.max(),"rec",(G[rec]/b).round(2)[:25].tolist())
    for a,s in zip(ax[r],(.1,.25,.33,.4,.5)): a.imshow(V[int(s*b)].T,origin='lower',cmap='inferno'); a.set_title(f"d={d} slice {s}"); a.axis('off')
    ax[r,5].imshow(np.where(V>0,V,9e9).min(0),origin='lower',cmap='inferno'); ax[r,5].set_title('min proj')
plt.tight_layout(); plt.savefig(sys.argv[1]+'/fields_3d_slices.png',dpi=60)
