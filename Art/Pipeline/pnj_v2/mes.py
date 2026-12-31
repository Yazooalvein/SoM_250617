import bpy, numpy as np
o=[o for o in bpy.data.objects if o.type=='MESH'][0]; C=np.array([v.co[:] for v in o.data.vertices])
print('BOITE',np.round(C.min(0),3),np.round(C.max(0),3))
H=C[:,2].max()
for f in (0.25,0.4,0.55,0.7,0.85,0.97):
    x=C[:,0].max()*f; m=(np.abs(np.abs(C[:,0])-x)<0.012)&(C[:,2]>0.45*H)&(C[:,2]<0.85*H)
    if m.any(): p=C[m]; print('BRAS',round(float(x),3),'y',round(float((p[:,1].min()+p[:,1].max())/2),3),'z',round(float(np.median(p[:,2])),3),np.round([p[:,2].min(),p[:,2].max()],2))
for f in (0.03,0.08,0.15,0.22,0.3):
    z=H*f
    for s in (1,-1):
        m=(np.abs(C[:,2]-z)<0.012)&(C[:,0]*s>0.02)&(np.abs(C[:,0])<0.4)
        if m.any(): p=C[m]; print('JAMBE',s,round(float(z),3),'x',np.round(np.percentile(np.abs(p[:,0]),[3,50,97]),3),'y',np.round(np.percentile(p[:,1],[3,97]),3))
