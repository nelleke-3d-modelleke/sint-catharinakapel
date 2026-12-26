"""Berekent vier fotostandpunten en de maten van de kapel in een keer: laserhoogte als houvast, foto's voor de details. Uitkomst: teruggerekend.json"""
import sys,math,json,numpy as np; import os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/..'); sys.dont_write_bytecode=True
from passen import beeld
from scipy.optimize import least_squares
# onbekende maten: startwaarde, onzekerheid (laser: klein; geen idee: groot)
P=dict(UF=(23.5,.4),ZC=(15.4,.4),UP=(24.8,.6),ZPA=(5.6,1.),hw=(1.1,.4),zwa=(10.6,1),zws=(4.9,1),nh=(.55,.3),zna=(14.3,.8),zns=(11.5,.8),vz=(3.,.5),hz=(.4,.2),zza=(9.1,1),zzs=(4.7,1),vk1=(2.6,.5),vk2=(3.5,.5),hk1=(.2,.1),zka=(2.9,.6),zks=(1.2,.5),
 hn=(5.0,.12),zsa=(8.6,.6),zss=(4.7,.6),hs=(.4,.2),u1=(20.5,1),u2=(17,1),u3=(13.8,1),u4=(10.7,1),u5=(8,1),u6=(5.4,1),
 ht=(4.2,.3),VP=(9.3,.3),ZT=(14.2,.3),tm=(1.0,.3),th=(.25,.1),thm=(.28,.1),zta=(8.8,.6),ztz=(8.,.6),zts=(4.7,.6),lh=(.3,.15),zla=(12.4,.6),zls=(10.8,.6),vt=(7.2,.5),ztwa=(8.6,.6),htw=(.4,.2),
 UN=(-5.2,.4),ZN=(15.3,.4),hkoor=(3.3,.15),uhip=(-9.,1.2),zhip=(12.5,.05),uk1=(-6.6,.6),uk2=(-8.8,.8),zkw=(8.6,.8),ub=(0,.3),vb=(0,.25),zb=(20.8,1),zkr=(22,1.2),zkg=(12.5,.05),kv=(0,.15))
N=list(P); x0=np.array([P[n][0] for n in N]); sg=np.array([P[n][1] for n in N])
WH={'84':(3055,2376),'82':(3060,2417),'10':(1536,1024),'12':(1024,1536)}
def pts(p):
    g=dict(zip(N,p)); G=lambda s:eval(s,{},g); return G
W={'84':[('UF,0,ZC',1675,262),('UF,0,zna',1660,385),('UF,0,zwa',1675,783),('UF,-hw,zws+2',1565,None),('UF,hw,zws',1764,1462),('UF,-hw,(zwa+zws)/2',1565,None),
  ('UF,-vz,zza',1373,1145),('UF,-vz-hz,zzs',1353,1520),('UF,-vz+hz,zzs',1400,1520),('UF,vz,zza',2035,940),('UF,vz-hz,zzs',1995,1440),('UF,vz+hz,zzs',2080,1435),
  ('UF,vk1-hk1,zks',1970,1867),('UF,vk1+hk1,zks',2013,1867),('UF,vk2-hk1,zks',2065,1868),('UF,vk2+hk1,zks',2115,1868),('UF,vk1,zka',1992,1672),('UF,vk2,zka',2092,1674),('UF,-vk2-hk1,zks',1328,1850),('UF,-vk2+hk1,zks',1358,1850),('UF,-vk2,zka',1342,1695),
  ('UF,-nh,zns+.2',1603,None),('UF,nh,zns+.2',1712,None),('UP,0,ZPA',1577,1418),('ub,vb,zb',2422,672),('UP,0,0',None,2010)],
 '82':[('UF,0,ZC',912,470),('u1,hn,zsa',1258,915),('u1+hs*0-hs,hn,zss',1285,1320),('u2+hs,hn,zss',1468,1325),('u2-hs,hn,zss',1510,1327),('u2,hn,zsa',1489,950),('u3+hs,hn,zss',1675,1332),('u3-hs,hn,zss',1711,1334),('u3,hn,zsa',1692,985),('u4+hs,hn,zss',1855,1336),('u4-hs,hn,zss',1886,1337),('u4,hn,zsa',1868,1007),
  ('u5+hs,hn,zss',2016,1343),('u5-hs,hn,zss',2043,1343),('u5,hn,zsa',2028,1033),('u6+hs,hn,zss',2159,None),('u6-hs,hn,zss',2182,None),('u6,hn,zsa',2170,1053),('ht,vt,ztwa',2331,1045),('ht,vt-htw,zss+1',2312,None),('ht,vt+htw,zss+1',2352,None),('ht,hn,7',2239,None),
  ('0,VP,ZT',2643,653),('0,VP,zta',2639,996),('tm,VP,ztz',2598,1042),('-tm,VP,ztz',2681,1060),('thm,VP,zts',2628,1311),('-thm,VP,zts',2648,1311),('tm+th,VP,zts',2589,1309),('tm-th,VP,zts',2607,1309),('-tm+th,VP,zts',2674,1312),('-tm-th,VP,zts',2688,1312),('0,VP,zla',2635,792),('lh,VP,zls',2627,907),('-lh,VP,zls',2647,907),('-ht,VP,6',2779,None),('ub,vb,zb',2113,443),('ub,vb,zkr',2113,375),('(u2+u3)/2,hn,0',1580,1660)],
 '10':[('0,VP,ZT',330,286),('0,VP,zla',320,442),('-lh,VP,zls',322,566),('lh,VP,zls',290,582),('UN,0,ZN',1096,364),('uhip,kv,zhip',1334,488),('UN,kv,zkg',1108,566),('uk1,hkoor+kv,zkw',1076,782),('uk2,hkoor+kv,zkw',1258,726),('-ht,vt,ztwa',726,710),('ub,vb,zb',838,152),('ub,vb,zkr',834,80)],
 '12':[('0,VP,ZT',721,376),('0,VP,zta',731,700),('tm,VP,ztz',686,738),('-tm,VP,ztz',785,767),('tm+th,VP,zts',688,1013),('tm-th,VP,zts',710,1015),('thm,VP,zts',737,1020),('-thm,VP,zts',754,1020),('-tm+th,VP,zts',793,1024),('-tm-th,VP,zts',808,1026),('0,VP,zla',724,505),('lh,VP,zls',713,608),('-lh,VP,zls',744,615),('ub,vb,zb',321,183),('ub,vb,zkr',323,115)]}
C0={'84':[37,4.5,1.7,math.atan2(-14,-4),.12,0,math.log(.75),0],'82':[33,21,1.7,math.atan2(-24,-16),.1,0,math.log(.8),0],'10':[-17,17,3.5,math.atan2(14,-14),.35,0,math.log(.9),0],'12':[8,28,1.6,math.atan2(-8,-20),.25,0,math.log(1.4),0]}
K=list(WH); n=len(N)
def fout(q,los=False):
    G=pts(q[:n]); r=[(q[:n]-x0)/sg*1.5]; uit={}
    for i,k in enumerate(K):
        c=q[n+8*i:n+8*i+8]; X=np.array([[float(v) for v in G(s)] for s,_,_ in W[k]]); b,d=beeld(c,X,WH[k]); e=[]
        for (s,a,b_),(x,y),dd in zip(W[k],b,d): e+=[0 if a is None else (x-a),0 if b_ is None else (y-b_)]; 
        e=np.array(e)/max(WH[k])*1000/1.; uit[k]=e.reshape(-1,2)*max(WH[k])/1000; r+=[e/1.2,np.minimum(d-1,0)*50,[c[7]*4,c[5]*5]]
    return uit if los else np.concatenate(r)
q0=np.r_[x0]; 
for k in K: q0=np.r_[q0,C0[k]]
# eerst alleen camera's
def cams(z): return fout(np.r_[x0,z])
z=least_squares(cams,q0[n:],loss='soft_l1',f_scale=5,x_scale=np.tile([3,3,1,.1,.1,.05,.2,.1],4),max_nfev=400); print('camera',z.cost)
q=least_squares(fout,np.r_[x0,z.x],loss='soft_l1',f_scale=1.5,x_scale=np.r_[sg,np.tile([3,3,1,.1,.1,.05,.2,.1],4)],max_nfev=600); print('samen',q.cost)
print('  '.join('%s %.2f'%(a,b) for a,b in zip(N,q.x)))
U=fout(q.x,True); 
for i,k in enumerate(K):
    c=q.x[n+8*i:n+8*i+8]; e=np.hypot(*U[k].T); print(k,'camera',c[:3].round(2),'az %.1f el %.1f rol %.1f f %.2f hp %.3f'%(math.degrees(c[3]),math.degrees(c[4]),math.degrees(c[5]),math.exp(c[6]),c[7]),'rest gem %.1f px'%e.mean(),'ergst',[(W[k][j][0],e[j].round(0)) for j in np.argsort(-e)[:5]])
json.dump(dict(maten=dict(zip(N,q.x)),cam={k:q.x[n+8*i:n+8*i+8].tolist() for i,k in enumerate(K)},wh=WH),open(H+'/teruggerekend.json','w'))
