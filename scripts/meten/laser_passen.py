"""Past nok, dakhelling, richting en ligging van de kapel op de laserhoogte. Draaien vanuit de hoofdmap."""
import sys,numpy as np; sys.path.insert(0,'scripts/lokaal'); import lok
from scipy.optimize import least_squares
D=lok.D-lok.N; n=D.shape[0]; X,Y=np.meshgrid(lok.a+.25+.5*np.arange(n)-lok.O[0],lok.h-.25-.5*np.arange(n)-lok.O[1])
m=np.isfinite(D)&(D>8.6)&(np.hypot(X-6,Y-13)<27); X,Y,Z=X[m],Y[m],D[m]
nm='hoek cx cy zn sn hn uf zt st ht vp vm zk sk hk ue'.split()
def uv(p): c,s=np.cos(p[0]),np.sin(p[0]); dx,dy=X-p[1],Y-p[2]; return dx*c+dy*s,-dx*s+dy*c
def model(p):
    """oorsprong = viering: nok schip v=0, nok transept u=0"""
    _,_,_,zn,sn,hn,uf,zt,st,ht,vp,vm,zk,sk,hk,ue=p; u,v=uv(p); S=lambda q:1/(1+np.exp(-np.clip(q/.12,-50,50)))
    a=(zn-sn*abs(v))*S(hn-abs(v))*S(uf-u)*S(u+ht); b=(zt-st*abs(u))*S(ht-abs(u))*S(vp-v)*S(v+vm)
    # koor met driezijdige sluiting: afstand tot de wanden
    d=np.maximum(np.maximum(abs(v),(-u-ue)+hk),(abs(v)*.7071+(-u-ue+hk)*.7071)); c=(zk-sk*d)*S(hk-d)*S(-u); c=np.where(-u-ue+hk>0,c,(zk-sk*abs(v))*S(hk-abs(v))*S(-u)); return np.maximum(np.maximum(a,b),c)
p0=np.array([np.radians(25.),2.4*.906-9.5*.4226,2.4*.4226+9.5*.906,14.85,1.,5.3,23.4,13.4,1.,4.4,9.2,9.9,12.3,.95,3.3,11.])
u,v=uv(p0); k=(v<8.0)|(abs(u)<5); k&=(v>-5.2)|(abs(u)<4.2); k&=(u<24)&(u>-11.4)&(np.hypot(u-.3,v)>1.4); X,Y,Z=X[k],Y[k],Z[k]
q=least_squares(lambda p:model(p)-Z,p0,loss='soft_l1',f_scale=.08,x_scale=[.01,.3,.3,.1,.05,.2,.2,.1,.05,.2,.2,.2,.1,.05,.2,.2],diff_step=1e-4)
r=model(q.x)-Z
for a,b in zip(nm,q.x): print(a,round(np.degrees(b) if a=='hoek' else b,3),end='  ')
print('\nmediaan fout',np.median(abs(r)).round(3),'binnen 10cm',(abs(r)<.1).mean().round(2),len(r))
c,s=np.cos(q.x[0]),np.sin(q.x[0]); ox,oy=q.x[1:3]; print('viering RD',lok.O[0]+ox,lok.O[1]+oy)
from scipy import ndimage
def F(u,v,A=lok.D): x,y=ox+u*c-v*s,oy+u*s+v*c; return ndimage.map_coordinates(np.nan_to_num(A-lok.N),[(lok.h-lok.O[1]-y)*2-.5,(x+lok.O[0]-lok.a)*2-.5],order=0)
np.set_printoptions(linewidth=260,precision=1,suppress=True)
uu,vv=np.meshgrid(np.arange(-.9,1.5,.3),np.arange(-1.2,1.3,.3)); print('dakruiter');print(F(uu,vv))
print('randen v+ (transept)',F(np.zeros(9)+1,np.arange(8,10.6,.3))); print('v-',F(np.zeros(9)+1,-np.arange(8.4,11,.3))); print('schip rand',F(np.zeros(9)+13,np.arange(4.4,6.9,.3)),F(np.zeros(9)+13,-np.arange(4.4,6.9,.3)))
print('voor',F(np.arange(21.8,25,.3),np.zeros(11)+1.5)); print('voorportaal',F(np.arange(21.8,27,.4),np.zeros(13)))
print('aanbouw v=7',F(np.arange(3,20,.8),np.zeros(22)+6.6)); print('aanbouw rand',F(np.zeros(12)+11,np.arange(5,9,.35)))
print('maaiveld (dtm)',[F(np.array([u_]),np.array([v_]),lok.T)[0].round(2) for u_,v_ in((27,0),(27,8),(12,11),(0,13),(-14,0),(-10,8))])
