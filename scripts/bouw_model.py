"""Sint-Catharinakapel (1894-1895, C.P. van Genk; verlengd in 1933 door de gebroeders Oomen), Sint-Catharinaplein 25, Bergen op Zoom (rijksmonument 517119) - FreeCAD-model van de buitenkant.
Draaien: scripts/bouw.sh. Document in mm; hieronder maten in meters. Getekend in assen van de kapel: x = langs het schip naar de voorgevel, y = haaks daarop, z = 0 = maaiveld (NAP + 6,61 m), oorsprong = viering.
Onderaan wordt alles op zijn plek gedraaid: x = oost, y = noord. Let op: de kapel is niet georienteerd, het koor wijst naar het westzuidwesten.
[L] laserhoogte, [O] luchtfoto, [F] teruggerekend uit foto's 2001/2004 (meten/), [A] aangenomen."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NAAM='Sint_Catharinakapel'
for f_ in('gereedschap','bekleding','vrij','beelden'): exec(compile(open(ROOT+'/scripts/%s.py'%f_).read(),f_+'.py','exec'))
sys.path.insert(0,ROOT+'/scripts/lokaal'); import lok
from scipy import ndimage
G1='1 Voorgevel'; G2='2 Schip'; G3='3 Transept'; G4='4 Koor'; G5='5 Daken'; G6='6 Dakruiter'; G7='7 Aanbouwen'; G8='8 Terrein'
HOEK=25.72; VX,VY=78627.989-lok.O[0],390340.169-lok.O[1]                         # richting en plaats van de viering [L]
UF,UP,UN=23.20,24.33,-4.77; HN=5.09; HT_=4.13; VP,VM=9.17,9.75; HK=3.31; UK=-8.0  # voorgevel, portaal, eindgevel schip [F]; halve breedte schip, transept [F]; transeptgevels [F],[L]; koor [F][L]
ZN,SN=14.95,.978; ZT,ST=13.80,.971; ZK,SK=12.50,.94                               # nok en helling van schip, transept en koor [L]
ZG=9.62; ZF=9.0                                                                  # bovenkant goot, onderkant band met tandlijst [F]
RAM=[20.73,17.72,14.70,11.67,8.65,5.61]                                          # vensterassen, om de 3,03 m [F]
STEEN.update(ks=(208,208,9,9),kk=(99.5,99.5,9,9),lei=(205,205,3,9)); FASE.update(ks=0,kk=54.25); TINT['ks']=TINT['kk']=['kerk0','kerk1','kerk2']
RJ=[(-600+i*60.,-600+(i+1)*60.,('kk','ks')[i%2]) for i in range(290)]; LRIJ=[(i*115.,(i+1)*115.,'lei') for i in range(120)]
UU=shapely.union_all; tl=shapely.affinity.translate; H='hardsteen'; LICHT='zandlicht'
SOL={}                                                                          # muurlichamen: naam -> [groep, vorm, uitsparingen]
def lichaam(nm,g,s): SOL[nm]=[g,s,[]]
def spits(w,z0,z1,h,o=0.):
    """omtrek van een venster met spitsboog: halve breedte w, van z0 tot top z1, booghoogte h; o = zoveel groter (mm)"""
    w,z0,z1,h=[1000*q for q in(w,z0,z1,h)]; zs=z1-h; R=(w*w+h*h)/(2*w); c=w-R; a=math.atan2(h,-c); q=[(c+(R+o)*math.cos(t),zs+(R+o)*math.sin(t)) for t in np.linspace(0,a,14)]
    if o: t=math.acos(min(1,-c/(R+o))); q=[(c+(R+o)*math.cos(s),zs+(R+o)*math.sin(s)) for s in np.linspace(0,t,16)]
    return Polygon([(-w-o,z0),(w+o,z0)]+q+[(-x,z) for x,z in q[::-1]]).buffer(0)
def boogstenen(w,z1,h,d=212,sl=90.):
    """strekse rollaag om de spitsboog, met ruimte voor de sluitsteen; geeft (stenen, sluitsteen)"""
    w,z1,h=[1000*q for q in(w,z1,h)]; zs=z1-h; R=(w*w+h*h)/(2*w); c=w-R; a=math.atan2(h,-c); n=max(4,round(R*a/64)); q=[]; e=4.5/R
    for i in range(n):
        t0,t1=a*i/n+e,a*(i+1)/n-e; p=[(c+r*math.cos(t),zs+r*math.sin(t)) for r,t in((R+3,t0),(R+3,t1),(R+d,t1),(R+d,t0))]; q+=[Polygon(p),Polygon([(-x,z) for x,z in p])]
    s=Polygon([(-sl*.72,z1-sl*.55),(0,z1+3),(sl*.72,z1-sl*.55),(sl*1.25,z1+d+45),(0,z1+d+75),(-sl*1.25,z1+d+45)]); hal=sbox(-9e3,-9e3,9e3,9e3); q=[x.intersection(sbox(0,-9e3,9e3,9e5)) if x.centroid.x>0 else x.intersection(sbox(-9e3,-9e3,0,9e5)) for x in q]
    return [x.difference(s.buffer(6)) for x in q if x.difference(s.buffer(6)).area>1500],s.difference(spits(w/1000,0,z1/1000,h/1000,1))
def balk2(x0,z0,x1,z1,b):
    l=shapely.LineString([(x0,z0),(x1,z1)]); return l.buffer(b/2,cap_style='flat')
def venster(nm,M,g,x,w,z0,z1,h,d=0.,diep=190,staven=4,aanzet=False,dorpel=True,sol=None,lood=True,sluit=True):
    """een venster in vlak M op x (mm): opening, rollaag, sluitsteen, dorpel, glas in lood en voorzetstaven. d = ligging van het muurvlak achter M (mm). Geeft wat uit het metselwerk moet"""
    O=spits(w,z0,z1,h); D=[]
    for s in sol or(): SOL[s][2].append(_tr(pp(tl(O,x,0),d-30,d+diep+60),M))
    st,sl=boogstenen(w,z1,h); weg=[O]+[UU([q.buffer(5) for q in st]).buffer(4).buffer(-4)]
    for q in st: pass
    zet('%s - rollaag'%nm,_tr(comp([pp(tl(q,x,0),d-9,d+40) for q in st]),M),g,'kerkrol')
    if sluit: zet('%s - sluitsteen'%nm,_tr(pp(tl(sl,x,0),d-22,d+60),M),g,LICHT); weg.append(sl)
    if aanzet:
        zs=(z1-h)*1000; im=[sbox(e*(w*1000)-(0 if e>0 else 250),zs-150,e*(w*1000)+(250 if e>0 else 0),zs+60) for e in(-1,1)]; zet('%s - aanzetstenen'%nm,_tr(comp([pp(tl(q,x,0),d-16,d+60) for q in im]),M),g,LICHT); weg+=im
    if dorpel: b=w*1000+130; zet('%s - dorpel'%nm,_tr(profiel([(d-70,z0*1000-150),(d+diep,z0*1000-150),(d+diep,z0*1000+45),(d+20,z0*1000),(d-70,z0*1000-60)],x-b,x+b),M),g,H); weg.append(sbox(-b,z0*1000-150,b,z0*1000))
    zet('%s - glas'%nm,_tr(pp(tl(O.buffer(20),x,0),d+diep,d+diep+12),M),g,'glaslood')
    if lood:
        B=O.buffer(-14); r=O.difference(B); R=[r,B.buffer(-75).difference(B.buffer(-84))]; X=B.buffer(-84); p=250; W=w*1000
        for k in range(int(z0*1000//p)-3,int(z1*1000//p)+4): R+=[balk2(-W,k*p,W,k*p+2*W*.95,5),balk2(-W,k*p+2*W*.95,W,k*p,5)]
        R=[R[0],R[1],UU(R[2:]).intersection(X)]; zet('%s - lood'%nm,_tr(pp(tl(shapely.set_precision(UU(R).buffer(1.2,join_style='mitre').buffer(-.6,join_style='mitre'),.05),x,0),d+diep-7,d+diep+2),M),g,'lood')
    if staven: zt=np.linspace(z0*1000,(z1-h*.4)*1000,staven+2)[1:-1]; zet('%s - voorzetstaven'%nm,_tr(comp([pp(tl(sbox(-w*1000-5,z-13,w*1000+5,z+13).intersection(O),x,0),d+diep-55,d+diep-35) for z in zt]),M),g,'gwit')
    return tl(UU(weg),x,0)
def metsel(M,P,g,d=0.): bekleed(assen(M*schuif(0,d,0)),P.buffer(0),RJ,g)
def tanden(nm,M,g,x0,x1,z,d=60,zh=170.):
    """tandlijst: blokjes onder een uitkragende laag, tussen x0 en x1, onderkant band op z (mm)"""
    n=max(1,round((x1-x0)/168.)); p=(x1-x0)/n; return [box(x0+p*(i+.2),x0+p*(i+.8),2,d+6,z-zh,z) for i in range(n)]
def beer(nm,M,g,x,b,prof,kap=(True,)*4,sol=None):
    """steunbeer: prof = [(diepte, tot hoogte, bovenkant afzaat)], van onder naar boven; b = breedte. Metselwerk, natuurstenen afzaten in lagen"""
    p=[(0.,-.4)]; z=-.4; vl=[]; kp=[]
    for i,(d,z1,z2) in enumerate(prof):
        nd=prof[i+1][0] if i+1<len(prof) else 0.; p+=[(d,z),(d,z1)]; vl.append((d,z,z1)); kp.append((d,z1,nd,z2)); z=z2
    pt=[(-1000*d,1000*z) for d,z in p]+[(0.,1000*z)]; q=[pt[0]]
    for t in pt[1:]:
        if t!=q[-1]: q.append(t)
    x0,x1=x-b*500,x+b*500; zet('%s - lichaam'%nm,_tr(profiel(q,x0,x1),M),g,'voeg'); Pz=Polygon([(-a,c) for a,c in q]).buffer(0)
    for d,za,zb in vl: metsel(M*schuif(0,-d*1000,0),sbox(x0,za*1000,x1,zb*1000-90),g)
    U=lambda e:App.Matrix(0,-e,0,x1 if e>0 else x0, e,0,0,0, 0,0,1,0, 0,0,0,1)
    zij=UU([sbox(0,za*1000,d*1000,zb*1000-90) for d,za,zb in vl])
    for e in(1,-1):
        MM=M*U(e); metsel(MM,zij if e<0 else shapely.affinity.scale(zij,-1,1,origin=(0,0)),g)
    st=[]
    for d,z1,nd,z2 in kp:
        n=3 if z2-z1>.45 else 2; o=45.
        for i in range(n):
            a,c=d+(nd-d)*i/n,d+(nd-d)*(i+1)/n; za,zc=z1+(z2-z1)*i/n,z1+(z2-z1)*(i+1)/n; st.append(profiel([(20,za*1000-(90 if i==0 else 40)),(-a*1000-o,za*1000-(90 if i==0 else 40)),(-a*1000-o,za*1000+15),(-c*1000-(o if i<n-1 else 0),zc*1000+(0 if i<n-1 else 25)),(20,zc*1000+(0 if i<n-1 else 25))],x0-30,x1+30))
    zet('%s - afzaten'%nm,_tr(comp(st),M),g,H)
def dekplaat(nm,M,g,x0,zt,s,b,d0,d1,dik=130):
    """natuurstenen afdekking van een puntgevel: top (x0, zt), helling s, halve breedte b (m); d0..d1 = van voor naar achter (mm)"""
    q=[]
    for e in(-1,1):
        P=Polygon([(x0,zt*1000),(x0+e*b*1000,(zt-s*b)*1000),(x0+e*b*1000,(zt-s*b)*1000-dik*1.35),(x0,zt*1000-dik*1.35)]); q.append(pp(P,d0,d1))
        for k in range(1,int(b/1.15)+1): pass
    zet(nm,_tr(comp(q),M),g,H)
def schouder(M,x,e,z,d0,d1,b=420.,h=430.):
    """hoeksteen onderaan de dekplaat, met een klein zadeldakje"""
    m=(d0+d1)/2; X=lambda a:x+e*a; s=pp(Polygon([(X(-b),z-h),(X(60),z-h),(X(60),z+90),(X(-b*.35),z+230),(X(-b),z+40)]),d0,d1); k=profiel([(d0-25,z+90),(d1+25,z+90),(d1+25,z+130),(m,z+330),(d0-25,z+130)],min(X(-b*.55),X(85)),max(X(-b*.55),X(85))); c=pp(Polygon([(X(-b),z-h-70),(X(20),z-h-70),(X(60),z-h),(X(-b),z-h)]),d0+15,d1); return [s,k,c]
# ================================================================ 1. muurlichamen
puntg=lambda b,z,zt,s:[(-b*1000,-400),(b*1000,-400),(b*1000,z*1000),(b*1000,(zt-s*b)*1000),(0,zt*1000),(-b*1000,(zt-s*b)*1000)]
lichaam('Schip',G2,box(UN*1e3+400,UF*1e3-400,-HN*1e3,HN*1e3,-400,ZG*1000-60)); lichaam('Transept',G3,box(-HT_*1e3,HT_*1e3,-VM*1e3+400,VP*1e3-400,-400,ZG*1000-60))
MF=vlak((UF,-HN-.4),(UF,HN+.4))[0]; ZC,SC=15.25,.968; BF=HN+.4                                                          # voorgevel: x = y + BF [F]
MT,LT,_=vlak((HT_,VP),(-HT_,VP)); MTm=vlak((-HT_,-VM),(HT_,-VM))[0]; ZCT,SCT=14.45,1.04
ME=vlak((UN,HN),(UN,-HN))[0]; ZCE,SCE=15.45,1.03
gv=lambda b,zt,s,o=.17:Polygon([(0,-400),(2*b*1000,-400),(2*b*1000,(zt-s*b-o)*1000),(b*1000,(zt-o)*1000),(0,(zt-s*b-o)*1000)])
PF,PT,PE=gv(BF,ZC,SC),gv(HT_,ZCT,SCT),gv(HN,ZCE,SCE)
lichaam('Voorgevel',G1,_tr(pp(PF,0,420),MF)); lichaam('Transept noord',G3,_tr(pp(PT,0,420),MT)); lichaam('Transept zuid',G3,_tr(pp(PT,0,420),MTm)); lichaam('Eindgevel schip',G2,_tr(pp(PE,0,420),ME))
t8=HK*math.tan(math.pi/8); KP=[(UN+.1,HK),(UK-t8,HK),(UK-HK,t8),(UK-HK,-t8),(UK-t8,-HK),(UN+.1,-HK)]; lichaam('Koor',G4,prisma([(1000*a,1000*b) for a,b in KP],-400,ZG*1000-60))
# ================================================================ 2. schip: velden met tandlijst, steunberen en vensters
VH=8.56; VB=4.12; VW=.31; VS=.50                                                 # venster: top, dorpel, halve breedte glas, booghoogte [F]
def langsmuur(nm,M,L,velden,ramen,g,sol,zb=-.35,band=ZF,raam=(VW,VB,VH,VS),bov=ZG-.35):
    """muur met verdiepte velden (60 mm) onder een band met tandlijst; velden en ramen in m langs de muur"""
    P=sbox(0,zb*1000,L*1000,bov*1000); V_=[sbox(a*1000,zb*1000,b*1000,band*1000) for a,b in velden]; T=[]
    for i,(q,(a,b)) in enumerate(zip(V_,velden)):
        for s in sol: SOL[s][2].append(_tr(pp(q,-20,60),M))
        T+=tanden(nm,M,g,a*1000,b*1000,band*1000); weg=[]
        for j,x in enumerate(ramen):
            if a<x<b: weg.append(venster('%s - venster %d'%(nm,j+1),M,g,x*1000,*raam,d=60,sol=sol))
        metsel(M,q.difference(UU(weg)) if weg else q,g,60)
    if T: zet('%s - tandlijst'%nm,_tr(comp(T),M),g,'kerkrol')
    metsel(M,P.difference(UU(V_)) if V_ else P,g)
BE=[UF-.65]+[(a+b)/2 for a,b in zip(RAM,RAM[1:])]+[4.55]                         # assen van de steunberen
for e,nm in((1,'Schip noordzijde'),(-1,'Schip zuidzijde')):
    M,L,_=vlak((UF-.42,HN),(HT_,HN)) if e>0 else vlak((HT_,-HN),(UF-.42,-HN)); X=(lambda u:UF-.42-u) if e>0 else (lambda u:u-HT_); L/=1000
    v=[tuple(sorted((X(a-.27),X(b+.27)))) for a,b in zip([UF-.35]+BE[1:-1],BE[1:-1]+[HT_-.27])]; langsmuur(nm,M,L,v,[X(u) for u in RAM],G2,['Schip'])
    for i,u in enumerate(BE[:-1]): beer('%s - steunbeer %d'%(nm,i+1),M,G2,X(u)*1000,.50,[(.60,3.85,4.45),(.36,7.95,8.72)])
    M2,L2,_=vlak((-HT_,HN),(UN,HN)) if e>0 else vlak((UN,-HN),(-HT_,-HN)); metsel(M2,sbox(0,-350,L2,ZG*1000-350),G2)
    SOL['Schip'][2]+=[]
# plint van hardsteen
zet('Plint',comp([box(HT_*1e3+10,UF*1e3-300,s*HN*1e3-(25 if s>0 else 25),s*HN*1e3+(25 if s>0 else 25),-350,330) for s in(1,-1)]+[box(UF*1e3-300,UF*1e3+25,min(a,b),max(a,b),-350,330) for a,b in((-BF*1e3-25,-1700),(1700,BF*1e3+25))]),G2,H)
# ================================================================ 3. voorgevel (1933): drielicht met vierpas, nis met Catharina, steunberen, portaal
X=lambda v:(v+BF)*1000; weg=[]
for s,nm in((-1,'links'),(1,'rechts')):
    weg.append(venster('Voorgevel - zijvenster %s'%nm,MF,G1,X(s*3.51),.34,4.44,8.15,.50,aanzet=True,sol=['Voorgevel']))
    for j,v in enumerate((3.15,3.94)): weg.append(venster('Voorgevel - klein venster %s %d'%(nm,j+1),MF,G1,X(s*v),.19,1.25,2.70,.28,staven=2,dorpel=False,aanzet=False,sol=['Voorgevel'],sluit=False))
    b=sbox(X(s*3.545)-790,1090,X(s*3.545)+790,1250); zet('Voorgevel - dorpel kleine vensters %s'%nm,_tr(pp(b,-60,150),MF),G1,H); weg.append(b)
# groot venster [F]
W=1.08; O=spits(W,4.55,10.52,1.25); SOL['Voorgevel'][2].append(_tr(pp(tl(O,X(0),0),-30,330),MF)); st,sl=boogstenen(W,10.52,1.25,sl=130.); zs=9270.
im=[sbox(e*1080-(0 if e>0 else 330),zs-190,e*1080+(330 if e>0 else 0),zs+90) for e in(-1,1)]; weg+=[tl(q,X(0),0) for q in[O,UU([q.buffer(5) for q in st]),sl]+im]
zet('Groot venster - rollaag',_tr(comp([pp(tl(q,X(0),0),-9,40) for q in st]),MF),G1,'kerkrol'); zet('Groot venster - sluitsteen en aanzetstenen',_tr(comp([pp(tl(q,X(0),0),-22,60) for q in[sl]+im]),MF),G1,LICHT)
rond=lambda x,z,r:shapely.Point(x,z).buffer(r,32); vp4=UU([rond(430*math.cos(t),9560+430*math.sin(t),430) for t in np.arange(4)*math.pi/2]+[sbox(-300,9260,300,9860)])
lan=[UU([rond(s*530,8010,455),sbox(s*530-455,4550,s*530+455,8010)]) for s in(-1,1)]; gl=UU([vp4]+lan); rest=O.buffer(-75).difference(UU([vp4.buffer(75)]+[q.buffer(75) for q in lan])); gl=UU([gl,rest.buffer(-6)]).intersection(O.buffer(-70)); tr=O.difference(gl)
zet('Groot venster - maaswerk',_tr(pp(tl(tr,X(0),0),150,260),MF),G1,LICHT); zet('Groot venster - glas',_tr(pp(tl(O,X(0),0),205,215),MF),G1,'glaslood')
ld=[vp4.buffer(-70).difference(vp4.buffer(-80)),rond(0,9560,240).difference(rond(0,9560,230))]+[balk2(-1e3,z,1e3,z,26) for z in(5400,6250,7100,7950)]; dia=[balk2(-1100,k*260,1100,k*260+2090,5) for k in range(8,42)]+[balk2(-1100,k*260+2090,1100,k*260,5) for k in range(8,42)]
zet('Groot venster - lood',_tr(pp(tl(UU(ld[:2]+dia).intersection(gl),X(0),0),196,206),MF),G1,'lood'); zet('Groot venster - voorzetstaven',_tr(pp(tl(UU(ld[2:]).intersection(O),X(0),0),120,140),MF),G1,'gwit')
b=sbox(X(-1.2),4380,X(1.2),4560); zet('Groot venster - dorpel',_tr(profiel([(-80,4380),(210,4380),(210,4600),(-80,4490)],X(-1.2),X(1.2)),MF),G1,LICHT); weg.append(b)
# nis [F]
N_=spits(.56,11.42,13.99,.72); SOL['Voorgevel'][2].append(_tr(pp(tl(N_,X(0),0),-30,360),MF)); st,sl=boogstenen(.56,13.99,.72,sl=85.); im=[sbox(e*560-(0 if e>0 else 230),12950,e*560+(230 if e>0 else 0),13180) for e in(-1,1)]; weg+=[tl(q,X(0),0) for q in[N_,UU([q.buffer(5) for q in st]),sl]+im]
zet('Nis - rollaag',_tr(comp([pp(tl(q,X(0),0),-9,40) for q in st]),MF),G1,'kerkrol'); zet('Nis - sluitsteen en aanzetstenen',_tr(comp([pp(tl(q,X(0),0),-20,60) for q in[sl]+im]),MF),G1,LICHT)
metsel(MF,tl(N_,X(0),0),G1,360); zet('Nis - dorpel',_tr(comp([profiel([(-210,11300),(360,11300),(360,11440),(-210,11410)],X(-.78),X(.78)),profiel([(-60,11080),(100,11080),(100,11300),(-170,11300),(-120,11190)],X(-.70),X(.70))]),MF),G1,LICHT); weg.append(sbox(X(-.78),11080,X(.78),11430))
# tandstenen langs de dekplaat
zc=lambda v:(ZC-.17-SC*abs(v))*1000; ts=[]
for s in(-1,1):
    for k in range(12): a=.34+k*.42; q=Polygon([(X(s*a),zc(a+.36)-60),(X(s*(a+.36)),zc(a+.36)-60),(X(s*(a+.36)),zc(a+.36)),(X(s*a),zc(a))]); ts.append(q)
zet('Voorgevel - natuurstenen vertanding',_tr(comp([pp(q,-14,60) for q in ts]),MF),G1,LICHT); weg+=ts
weg.append(sbox(X(-1.75),-500,X(1.75),3000)); weg.append(tl(spits(1.2,2.9,3.6,1.1),X(0),0)); metsel(MF,PF.difference(UU([q.buffer(.5) for q in weg])),G1)
for s in(-1,1):                                                                  # zijkanten van de voorgevel naast het schip
    A_,B_=((UF,s*BF),(UF-.42,s*BF)) if s>0 else ((UF-.42,s*BF),(UF,s*BF)); metsel(vlak(A_,B_)[0],sbox(0,-350,420,(ZC-SC*BF-.6)*1000),G1)
dekplaat('Voorgevel - dekplaat',MF,G1,X(0),ZC,SC,BF+.18,-70,480); zet('Voorgevel - schouders',_tr(comp(schouder(MF,X(-BF-.12),-1,(ZC-SC*BF-.13)*1000,-90,470)+schouder(MF,X(BF+.12),1,(ZC-SC*BF-.13)*1000,-90,470)),MF),G1,LICHT)
for s,nm in((-1,'links'),(1,'rechts')):
    beer('Voorgevel - steunbeer %s'%nm,MF,G1,X(s*1.725),.62,[(.95,6.95,7.95),(.39,10.95,11.92)]); beer('Voorgevel - hoekbeer %s'%nm,MF,G1,X(s*5.45),.58,[(.62,3.45,4.0),(.39,7.52,8.42)])
    x=X(s*2.245); zet('Voorgevel - pijler %s'%nm,_tr(box(x-200,x+200,-560,0,-400,7480),MF),G1,'voeg'); metsel(MF*schuif(0,-560,0),sbox(x-200,-350,x+200,7480),G1)
    for e in(-1,1): MM=MF*App.Matrix(0,-e,0,x+e*200, e,0,0,0, 0,0,1,0, 0,0,0,1); metsel(MM,sbox(0,-350,560,7480) if e<0 else sbox(-560,-350,0,7480),G1)
    k=[box(x-240,x+240,-600,0,7480,7570),veelvlak([[(x-240,-600,7570),(x+240,-600,7570),(x+240,0,7570),(x-240,0,7570)][::-1],[(x-240,-600,7570),(x+240,-600,7570),(x+85,-385,7980),(x-85,-385,7980)],[(x+240,-600,7570),(x+240,0,7570),(x+85,-215,7980),(x+85,-385,7980)],[(x+240,0,7570),(x-240,0,7570),(x-85,-215,7980),(x+85,-215,7980)],[(x-240,0,7570),(x-240,-600,7570),(x-85,-385,7980),(x-85,-215,7980)],[(x-85,-385,7980),(x+85,-385,7980),(x+85,-215,7980),(x-85,-215,7980)]]),box(x-115,x+115,-415,-185,7980,8040),veelvlak([[(x-115,-415,8040),(x+115,-415,8040),(x+115,-185,8040),(x-115,-185,8040)][::-1]]+[[(x+a*115,-300+b*115,8040),(x+c*115,-300+d*115,8040),(x,-300,8330)] for a,b,c,d in((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1))])]; zet('Voorgevel - pinakel %s'%nm,_tr(comp(k),MF),G1,H)
# kruis [F]
xk=X(0); kr=UU([balk2(xk-650,16020,xk+650,16020,250),balk2(xk,15400,xk,16680,250)]+[Polygon([(xk+a*520+b*0,16020+b*520) for a,b in((1,0),(0,1),(-1,0),(0,-1))]).buffer(0).intersection(rond(xk,16020,1))]+[sbox(xk+s*650-(110 if s>0 else 40),16020-215,xk+s*650+(40 if s>0 else 110),16020+215) for s in(-1,1)]+[sbox(xk-215,16570,xk+215,16720)]+[rond(xk,16020,400)]).difference(rond(xk,16020,130))
kr=kr.union(Polygon([(xk-330,15380),(xk+330,15380),(xk+150,15640),(xk-150,15640)])); zet('Kruis op de voorgevel',_tr(pp(kr,40,300),MF),G1,H); zet('Kruis - voet',_tr(comp([box(xk-480,xk+480,-60,430,14760,15280),box(xk-380,xk+380,-20,390,15280,15400)]),MF),G1,H); zet('Kruis - trekstang',staaf((UF*1e3-200,0,16000),(UF*1e3-2350,0,ZN*1000+30),28),G1,'ijzer')
# beeld van Catharina met kroon en rad [F], houding vereenvoudigd
B_=maria_staand(1830,False); B_=np.asarray(B_); B_=B_-np.array([0,0,B_[...,2].min()]); hb=B_[...,2].max(); beeldM=MF*schuif(X(0),75,11440); zet('Beeld van Catharina - voet',_tr(box(-300,300,-190,200,0,70),beeldM),G1,'beeldwit')
mesh('Beeld van Catharina rond',zetm(B_+np.array([0,0,70]),nm4(beeldM)),G1,'beeldwit')
kroon=[Part.makeCylinder(98,55,V(0,8,hb+20)).cut(Part.makeCylinder(80,60,V(0,8,hb+18)))]+[Part.makeCone(24,3,75,V(89*math.cos(t),8+89*math.sin(t),hb+70)) for t in np.arange(8)*math.pi/4]; rad=[Part.makeTorus(210,24,V(-235,-135,300),V(.25,-1,0))]+[_tr(box(-9,9,-10,10,-205,205),App.Placement(V(-235,-135,300),App.Rotation(V(0,1,0),a)).toMatrix()) for a in range(0,180,30)]; zet('Beeld van Catharina - kroon en rad',_tr(comp(kroon+rad),beeldM),G1,'beeldwit')
# portaal [F]
BP=1.80; DP=(UP-UF); MPo=MF*schuif(X(0),-DP*1000,0); ZPA=4.85; SP=1.0; pg=Polygon([(-BP*1000,-400),(BP*1000,-400),(BP*1000,2980),(0,(ZPA-.16)*1000),(-BP*1000,2980)]); AB=spits(1.36,-.4,3.78,1.42); AO=spits(1.02,-.4,3.42,1.10)
S=pp(pg,0,DP*1000).cut(pp(AB,-50,300)).cut(pp(AO,-50,DP*1000+400)); zet('Portaal - lichaam',_tr(S,MPo),G1,'voeg'); SOL['Voorgevel'][2].append(_tr(pp(tl(AO,X(0),0),-30,150),MF)); AR=spits(1.36,-.4,3.78,1.42,190.)
metsel(MPo,pg.difference(AR.intersection(sbox(-9e3,2250,9e3,9e3))).difference(sbox(-1480,-400,1480,2300)),G1)
for e in(-1,1):
    MM=MPo*App.Matrix(0,-e,0,e*BP*1000, e,0,0,0, 0,0,1,0, 0,0,0,1); q=sbox(0,330,DP*1000,2980); metsel(MM,q if e>0 else shapely.affinity.scale(q,-1,1,origin=(0,0)),G1)
AI=spits(1.02,-1.,3.42,1.10); AH=sbox(-9e3,2400,9e3,9e3); zet('Portaal - boogprofiel',_tr(comp([pp(AI.buffer(b).difference(AI.buffer(a)).intersection(AH),y0,y1) for a,b,y0,y1 in((0,60,190,520),(60,130,150,420),(130,250,60,300),(250,300,20,280),(300,420,-15,260),(420,500,-60,250))]),MPo),G1,LICHT)
zet('Portaal - plint',_tr(comp([box(e*1840-(500 if e>0 else 0),e*1840+(0 if e>0 else 500),-45,DP*1000,-350,340) for e in(-1,1)]),MPo),G1,H)
zet('Portaal - binnenboog',_tr(pp(spits(1.02,2.25,3.42,1.10,25).difference(spits(1.0,2.25,3.40,1.08)),500,DP*1000+140),MPo),G1,LICHT)
zet('Portaal - dagkanten',_tr(comp([box(e*1020-(0 if e>0 else 330),e*1020+(330 if e>0 else 0),300,DP*1000+130,-50,2300) for e in(-1,1)]+[box(e*1360-(0 if e>0 else 180),e*1360+(180 if e>0 else 0),-35,300,-50,2300) for e in(-1,1)]),MPo),G1,LICHT)
zet('Portaal - imposten',_tr(comp([profiel([(-90,2270),(DP*1000+100,2270),(DP*1000+100,2400),(-90,2400),(-60,2330)],min(e*985,e*1590),max(e*985,e*1590)) for e in(-1,1)]),MPo),G1,LICHT)
kol=[]
for e in(-1,1): kol+=[draai([(0,420),(150,420),(150,470),(118,500),(130,540),(88,580),(82,600),(82,1980),(100,1990),(100,2015),(84,2030),(130,2180),(165,2200),(165,2275),(0,2275)])]; kol[-1].translate(V(e*1190,150,0)); kol.append(box(e*1190-180,e*1190+180,-30,330,-50,420))
zet('Portaal - zuilen rond',_tr(comp(kol),MPo),G1,H)
zet('Portaal - dekplaat',_tr(comp([pp(Polygon([(0,ZPA*1000),(e*(BP+.12)*1000,(ZPA-SP*(BP+.12))*1000),(e*(BP+.12)*1000,(ZPA-SP*(BP+.12))*1000-190),(0,ZPA*1000-190)]).intersection(sbox(-9e3,3000,9e3,9e3)),-90,330) for e in(-1,1)]+[box(e*2050-(570 if e>0 else 0),e*2050+(0 if e>0 else 570),-90,330,2900,3060) for e in(-1,1)]+[box(e*2000-(200 if e>0 else 0),e*2000+(0 if e>0 else 200),-30,300,2560,2900) for e in(-1,1)]),MPo),G1,H)
zet('Portaal - dak',_tr(pp(Polygon([(0,ZPA*1000-90),(1950,(ZPA-SP*1.95)*1000-90),(1950,(ZPA-SP*1.95)*1000-160),(0,ZPA*1000-160),(-1950,(ZPA-SP*1.95)*1000-160),(-1950,(ZPA-SP*1.95)*1000-90)]),330,DP*1000),MPo),G1,'leidonker')
zd=DP*1000+140; tim=spits(1.02,2.42,3.42,1.10); zet('Portaal - tympaan',_tr(pp(tim,zd-40,zd+20),MPo),G1,LICHT); kz=UU([balk2(-300,2830,300,2830,62),balk2(0,2530,0,3130,62)]+[sbox(-300,2755,-262,2905),sbox(262,2755,300,2905),sbox(-75,3092,75,3130),sbox(-75,2530,75,2568)]); zet('Portaal - kruis in cirkel',_tr(comp([pp(rond(0,2830,330).difference(rond(0,2830,285)),zd-75,zd-30),pp(rond(0,2830,300),zd-45,zd-30),pp(kz,zd-85,zd-40)]),MPo),G1,H)
zet('Portaal - latei',_tr(box(-1060,1060,zd-75,zd+30,2290,2430),MPo),G1,H); drs=[];pn=[]
for e in(-1,1):
    a,b=(0,1010) if e>0 else (-1010,0); drs.append(box(a+6,b-6,zd-5,zd+50,20,2290))
    for z0,z1 in((130,560),(660,1190),(1290,1690),(1790,2190)):
        for x0,x1 in((a+95,a+455),(a+545,a+905)): pn+=[box(x0,x1,zd-20,zd,z0,z1).cut(box(x0+38,x1-38,zd-30,zd-3,z0+38,z1-38))]
zet('Portaal - deuren',_tr(comp(drs),MPo),G1,'deurbruin'); zet('Portaal - deurpanelen',_tr(comp(pn),MPo),G1,'deurbruin'); zet('Portaal - deurklink',_tr(comp([box(55,75,zd-60,zd,1000,1170),box(55,175,zd-62,zd-46,1090,1108)]),MPo),G1,'brons'); zet('Portaal - vloer en trede',_tr(comp([box(-1350,1350,-60,zd+40,-250,30),box(-1500,1500,-420,-60,-250,-10)]),MPo),G1,H)
zet('Portaal - regenpijp rond',_tr(comp([buis((e*1900,250,60),(e*1900,250,2850),38) for e in(1,)]),MPo),G1,'gwit')
# ================================================================ 4. transept
def transeptgevel(nm,M,sol,s):
    c=HT_*1000; r=HT_-.62; v=Polygon([(c-r*1000,-350),(c+r*1000,-350),(c+r*1000,(ZCT-SCT*r-.72)*1000),(c,(ZCT-.72)*1000),(c-r*1000,(ZCT-SCT*r-.72)*1000)]); SOL[sol][2].append(_tr(pp(v,-20,60),M)); q=[]
    for i,(u,w,zt) in enumerate(((-1.11,.20,8.47),(0,.22,9.28),(1.11,.20,8.47))): q.append(venster('%s - drielicht %d'%(nm,i+1),M,G3,c+u*1000,w,4.56,zt,.42,d=60,dorpel=False,sol=[sol]))
    b=sbox(c-1600,4370,c+1600,4560); zet('%s - dorpel drielicht'%nm,_tr(profiel([(-30,4370),(250,4370),(250,4600),(-30,4500)],c-1600,c+1600),M),G3,H); q.append(b)
    O=spits(.30,10.65,12.34,.45); SOL[sol][2].append(_tr(pp(tl(O,c,0),30,330),M)); st,sl=boogstenen(.30,12.34,.45); q+=[tl(k,c,0) for k in(O,UU([k.buffer(5) for k in st]),sl)]; zet('%s - galmgat rollaag'%nm,_tr(comp([pp(tl(k,c,0),51,100) for k in st]),M),G3,'kerkrol'); zet('%s - galmgat sluitsteen'%nm,_tr(pp(tl(sl,c,0),38,120),M),G3,LICHT)
    zet('%s - galmgat kozijn'%nm,_tr(pp(tl(O.difference(O.buffer(-65)),c,0),150,230),M),G3,'gwit'); zet('%s - galmborden'%nm,_tr(comp([profiel([(165,z),(225,z+75),(225,z+90),(165,z+15)],c-235,c+235) for z in range(10720,11900,95)]),M),G3,'groenhout'); zet('%s - galmgat achter'%nm,_tr(pp(tl(O,c,0),240,260),M),G3,'zwart'); b=sbox(c-400,10530,c+400,10650); zet('%s - galmgat dorpel'%nm,_tr(profiel([(-20,10530),(200,10530),(200,10690),(-20,10620)],c-400,c+400),M),G3,H); q.append(b)
    metsel(M,v.difference(UU(q)),G3,60); metsel(M,PT.difference(v),G3); T=[]; n=int(r*1000//168)
    for e in(-1,1):
        for i in range(n): a=i*168+84; z=(ZCT-.72-SCT*a/1000)*1000; T.append(box(c+e*a-50,c+e*a+50,2,64,z-190,z+40))
    zet('%s - tandlijst'%nm,_tr(comp(T),M),G3,'kerkrol'); dekplaat('%s - dekplaat'%nm,M,G3,c,ZCT,SCT,HT_+.12,-60,470); zet('%s - schouders'%nm,_tr(comp(schouder(M,-70,-1,(ZCT-SCT*HT_-.1)*1000,-80,460)+schouder(M,2*c+70,1,(ZCT-SCT*HT_-.1)*1000,-80,460)),M),G3,H)
    for i,x in enumerate((.31,2*HT_-.31)): beer('%s - steunbeer %d'%(nm,i+1),M,G3,x*1000,.58,[(.60,3.75,4.3),(.38,8.12,8.80)])
transeptgevel('Transept noordgevel',MT,'Transept noord',1); transeptgevel('Transept zuidgevel',MTm,'Transept zuid',-1)
for nm,A_,B_,xv in(('Transept noord, oostzijde',(HT_,HN),(HT_,VP),0),('Transept noord, westzijde',(-HT_,VP),(-HT_,HN),1),('Transept zuid, westzijde',(-HT_,-HN),(-HT_,-VM),0),('Transept zuid, oostzijde',(HT_,-VM),(HT_,-HN),1)):
    M,L,_=vlak(A_,B_); L/=1000; hb=.72; a,b=(.0,L-hb) if not xv else (hb,L); x=1.73 if not xv else L-1.73; langsmuur(nm,M,L,[(a,b)],[x],G3,['Transept','Transept noord' if 'noord' in nm else 'Transept zuid'],raam=(.34,4.1,8.55,.52)); beer('%s - steunbeer'%nm,M,G3,((L-.33) if not xv else .33)*1000,.58,[(.60,3.75,4.3),(.38,8.12,8.80)])
# ================================================================ 5. eindgevel van het schip en koor
c=HN*1000; r=HN-.55; v=Polygon([(c-r*1000,-350),(c+r*1000,-350),(c+r*1000,(ZCE-SCE*r-.72)*1000),(c,(ZCE-.72)*1000),(c-r*1000,(ZCE-SCE*r-.72)*1000)]); SOL['Eindgevel schip'][2].append(_tr(pp(v,-20,60),ME)); metsel(ME,v,G2,60); metsel(ME,PE.difference(v),G2); T=[]
for e in(-1,1):
    for i in range(int(r*1000//168)): a=i*168+84; z=(ZCE-.72-SCE*a/1000)*1000; T.append(box(c+e*a-50,c+e*a+50,2,64,z-190,z+40))
zet('Eindgevel schip - tandlijst',_tr(comp(T),ME),G2,'kerkrol'); dekplaat('Eindgevel schip - dekplaat',ME,G2,c,ZCE,SCE,HN+.12,-60,470); zet('Eindgevel schip - schouders',_tr(comp(schouder(ME,-70,-1,(ZCE-SCE*HN-.1)*1000,-80,460)+schouder(ME,2*c+70,1,(ZCE-SCE*HN-.1)*1000,-80,460)),ME),G2,H)
for i,x in enumerate((.29,2*HN-.29)): beer('Eindgevel schip - steunbeer %d'%(i+1),ME,G2,x*1000,.54,[(.60,3.75,4.3),(.38,7.95,8.65)])
KP2=[(UN,HK)]+KP[1:5]+[(UN,-HK)]; ZKB=8.55
for i,(A_,B_) in enumerate(zip(KP2,KP2[1:])):
    M,L,_=vlak(A_,B_); L/=1000; nm='Koor - wand %d'%(i+1)
    if i in(0,4): X_=(lambda u:UN-u) if i==0 else (lambda u:u-KP2[4][0]); vl=[tuple(sorted((X_(a),X_(b)))) for a,b in((UN,-6.80),(-7.32,-9.10))]; ra=[X_(-6.05),X_(-8.32)]
    else: vl=[(.27,L-.27)]; ra=[L/2]
    langsmuur(nm,M,L,vl,ra,G4,['Koor'],band=8.95,raam=(.31,4.45,8.12,.50))
    if i in(0,4): beer('%s - steunbeer'%nm,M,G4,X_(-7.06)*1000,.50,[(.58,3.85,4.45),(.36,7.85,8.62)])
for i,(a,b) in enumerate(KP2[1:5]):                                              # hoekberen, onder 22,5 graden
    k=[(HK,UK-t8),(t8,UK-HK),(-t8,UK-HK),(-HK,UK-t8)][i]; n=[(-1,2.4142),(-2.4142,1),(-2.4142,-1),(-1,-2.4142)][i]; l=math.hypot(*n); M=plaats((n[0]/l,n[1]/l,0),a*1000-n[0]/l*60,b*1000-n[1]/l*60); beer('Koor - hoekbeer %d'%(i+1),M,G4,0,.46,[(.62,3.85,4.45),(.42,7.85,8.62)])
M=vlak(KP2[2],KP2[3])[0]; zet('Koor - verweerde gevelsteen',_tr(box(t8*1000-380,t8*1000+380,20,80,1250,1800),M),G4,'steendonker')
# ================================================================ 6. daken
def dakvlak(pl,a,b,c,g=G5):
    """leien op plan-veelhoek pl (m) met hoogte z = a*x + b*y + c"""
    n=np.array([-a,-b,1.]); n/=np.linalg.norm(n); u=np.cross([0,0,1.],n); u/=np.linalg.norm(u); w=np.cross(n,u); o=np.array([0,0,c*1000.]); f=lambda p:np.array([p[0]*1000,p[1]*1000,(a*p[0]+b*p[1]+c)*1000])-o
    for q in getattr(pl,'geoms',[pl]):
        if q.geom_type!='Polygon': continue
        P=Polygon([(f(p)@u,f(p)@w) for p in q.exterior.coords]); y0=P.bounds[1]; bekleed((V(*(o+w*y0)),V(*u),V(*w),V(*n)),tl(P,0,-y0),LRIJ,g)
K1=(ZN-ZT)/SN; K2=ST/SN; EA=5.42; ET=4.46; far=30.; dwars=UU([Polygon([(0,s*K1),(far,s*(K1+K2*far)),(-far,s*(K1+K2*far))]) for s in(-1,1)]); drk=Polygon([(.95*math.cos(t),.95*math.sin(t)) for t in np.arange(8)*math.pi/4+math.pi/8])
for s in(1,-1):
    dakvlak(sbox(UN+.42,0 if s>0 else -EA,UF-.42,EA if s>0 else 0).difference(dwars).difference(drk),0,-s*SN,ZN)
    for e in(1,-1): dakvlak(Polygon([(0,s*K1),(e*ET,s*(K1+K2*ET)),(e*ET,s*((VP if s>0 else VM)-.42)),(0,s*((VP if s>0 else VM)-.42))]).difference(drk),-e*ST,0,ZT)
nok=lambda a,b,zt,sl,br:Part.Face(Part.makePolygon([V(a,-br,zt-sl*br),V(a,br,zt-sl*br),V(a,0,zt),V(a,-br,zt-sl*br)])).extrude(V(b-a,0,0))
zet('Dak schip - onderlaag',nok(UN*1e3+400,UF*1e3-400,ZN*1000,SN,EA*1000),G5,'leidonker'); dt=nok(-VM*1e3+400,VP*1e3-400,ZT*1000,ST,ET*1000); dt.rotate(V(),V(0,0,1),90); zet('Dak transept - onderlaag',dt,G5,'leidonker')
eK=HK+.30; tk=eK*math.tan(math.pi/8); ze=ZK-SK*eK; kq=[(UN,eK),(UK-tk,eK),(UK-eK,tk),(UK-eK,-tk),(UK-tk,-eK),(UN,-eK)]; top=(UK,0); no=(UN,0); p3=lambda p,z:(p[0]*1000,p[1]*1000,z*1000); top3=p3(top,ZK); no3=p3(no,ZK)
zet('Dak koor - onderlaag',veelvlak([[p3(p,ze) for p in kq][::1],[p3(kq[0],ze),no3,top3,p3(kq[1],ze)],[p3(kq[1],ze),top3,p3(kq[2],ze)],[p3(kq[2],ze),top3,p3(kq[3],ze)],[p3(kq[3],ze),top3,p3(kq[4],ze)],[p3(kq[4],ze),top3,no3,p3(kq[5],ze)],[p3(kq[0],ze),p3(kq[5],ze),no3]]),G5,'leidonker')
for pl,a,b in(([kq[0],kq[1],top,no],0,-SK),([kq[4],kq[5],no,top],0,SK),([kq[2],kq[3],top],SK,0),([kq[1],kq[2],top],SK*.70711,-SK*.70711),([kq[3],kq[4],top],SK*.70711,SK*.70711)): dakvlak(Polygon(pl).buffer(0),a,b,ZK-a*UK if a else ZK)
# loodslabben, nokken, kilgoten
lo=[]
def slab(a,b,br,dik=16.):
    """strook lood langs een lijn, plat dakje over de nok of kil"""
    lo.append(staaf(a,b,br,dik))
def noklood(a,b,sl,br=.17):
    a,b=np.array(a,float)*1000,np.array(b,float)*1000; d=(b-a)/np.linalg.norm(b-a); q=np.cross(d,[0,0,1.]); q/=np.linalg.norm(q)
    for s in(-1,1): w=q*s*br*1000+np.array([0,0,-sl*br*1000]); n=np.cross(d,w); n*=(1 if n[2]>0 else -1)*14/np.linalg.norm(n); p=[a+n,b+n,b+w+n,a+w+n]; f=Part.Face(Part.makePolygon([V(*t) for t in p+[p[0]]])); lo.append(f.extrude(V(*(-n*.8))))
noklood((UN+.42,0,ZN+.012),(-.9,0,ZN+.012),SN); noklood((.9,0,ZN+.012),(UF-.42,0,ZN+.012),SN); noklood((0,K1,ZT+.012),(0,VP-.42,ZT+.012),ST); noklood((0,-K1,ZT+.012),(0,-VM+.42,ZT+.012),ST); noklood((UN,0,ZK+.012),(UK,0,ZK+.012),SK)
for p in kq[1:5]: noklood((UK,0,ZK+.012),(p[0],p[1],ze+.012),.42,.13)
kg=[]
for s in(1,-1):
    for e in(1,-1):
        a=np.array([0,s*K1,ZT]); b=np.array([e*ET,s*(K1+K2*ET),ZT-ST*ET]); d=(b-a); h=np.cross(d/np.linalg.norm(d),[0,0,1.]); h/=np.linalg.norm(h); o=np.array([0,0,.035]); w=.16; up=np.array([0,0,w*.69]); p=[a+o,b+o,b+o+h*w+up,a+o+h*w+up]; r_=[a+o,b+o,b+o-h*w+up,a+o-h*w+up]
        for t in(p,r_): f=Part.Face(Part.makePolygon([V(*(1000*k)) for k in t+[t[0]]])); kg.append(f.extrude(V(0,0,14)))
zet('Lood op nokken en hoekkepers',comp(lo),G5,'loodwit'); zet('Kilgoten',comp(kg),G5,'loodwit')
for (x,y),e in(((HN,0),0),):
    pass
zet('Lood tegen de eindgevel',comp([staaf((UN*1e3-12,s*60,ZK*1000+40),(UN*1e3-12,s*(eK)*1000,ze*1000+40),40,150) for s in(1,-1)]),G5,'loodwit')
haak=[App.Placement(V(x*1000,s*y*1000,(ZN-SN*y)*1000+25),App.Rotation(V(1,0,0),-s*math.degrees(math.atan(SN)))).toMatrix() for s in(1,-1) for x in np.arange(3.8,22.6,3.03) for y in(1.6,3.9) if y>1 and not dwars.contains(shapely.Point(x,s*y))]; reeks('Ladderhaken',comp([box(-14,14,-90,20,-6,0),box(-14,14,14,26,-6,85)]),haak,G5,'loodwit')
# goten [F]: witte houten bakgoot met zinken bekleding
gp=[(0,ZG*1000-390),(-60,ZG*1000-390),(-75,ZG*1000-330),(-190,ZG*1000-250),(-215,ZG*1000-120),(-300,ZG*1000-70),(-300,ZG*1000),(-270,ZG*1000),(-255,ZG*1000-55),(0,ZG*1000-55)]
def goot(A_,B_,x0=0.,x1=0.): M,L,_=vlak(A_,B_); return _tr(profiel(gp,-x0*1000,L+x1*1000),M)
gt=[goot((UF-.42,HN),(HT_,HN),0,-.0),goot((HT_,HN),(HT_,VP-.42),0),goot((-HT_,VP-.42),(-HT_,HN),0),goot((-HT_,HN),(UN+.42,HN)),goot((HT_,-HN),(UF-.42,-HN)),goot((HT_,-VM+.42),(HT_,-HN)),goot((-HT_,-HN),(-HT_,-VM+.42)),goot((UN+.42,-HN),(-HT_,-HN))]
for i,(A_,B_) in enumerate(zip(KP2,KP2[1:])): o=.3*math.tan(math.pi/8); gt.append(goot(A_,B_,0 if i==0 else o,0 if i==4 else o))
zet('Goten',comp(gt),G5,'mwit'); pij=[];bak_=[];bgl=[]
def pijp(x,y,nx,ny,z0=.05):
    """regenpijp met vergaarbak; (nx,ny) wijst van de muur af"""
    q=lambda d,z:(x*1000+nx*d,y*1000+ny*d,z*1000); pij.extend([buis(q(230,8.98),q(75,8.72),42),buis(q(75,8.73),q(75,z0),42)]); s=Part.makeCone(70,165,170,V(*q(230,8.95))); k=box(-185,185,-150,150,0,150); k=_tr(k,App.Placement(V(*q(230,9.12)),App.Rotation(V(0,0,1),math.degrees(math.atan2(ny,nx))+90)).toMatrix()); bak_.extend([s,k])
    for z in np.arange(1.2,8.5,1.8):
        if z>z0: bgl.append(box(*sorted((x*1000-55,x*1000+55)),*sorted((y*1000-55+ny*50,y*1000+55+ny*50)),z*1000,z*1000+35) if ny else box(*sorted((x*1000-55+nx*50,x*1000+55+nx*50)),y*1000-55,y*1000+55,z*1000,z*1000+35))
for s in(1,-1): [pijp(u,s*HN,0,s,z) for u,z in((22.30,.05),(16.62,.05),(7.45,3.5 if s>0 else .05))]; pijp(HT_-.0+.22,s*(HN+.0),0,s,3.5 if s>0 else .05); pijp(-HT_-.25,s*HN,0,s,3.8); pijp(UN-.25,s*HK,0,s,3.8)
zet('Regenpijpen rond',comp(pij),G5,'gwit'); zet('Vergaarbakken',comp(bak_),G5,'zink'); zet('Pijpbeugels',comp(bgl),G5,'zink')
zet('Dakopbouw zuidzijde',comp([box(17500,19000,-6150,-4100,9000,11800),box(17440,19060,-6210,-4040,11800,11880)]),G5,'zink')
# ================================================================ 7. dakruiter [F]
T8=math.tan(math.pi/8); oc=lambda h,z0,z1,h2=None:octp(h,h*T8,z0,z1,h2,None if h2 is None else h2*T8); ZP=15.32
zet('Dakruiter - voet onderlaag',oc(1090,12900,ZP*1000,880),G6,'leidonker')
def achtkant_lei(h0,z0,h1,z1,g,rij=LRIJ):
    for k in range(8):
        t=k*math.pi/4; n=np.array([math.cos(t),math.sin(t)]); u=np.array([-n[1],n[0],0]); a=np.array([*(n*h0),z0]); b=np.array([*(n*h1),z1]); w=(b-a)/np.linalg.norm(b-a); L=np.linalg.norm(b-a); nn=np.cross(u,w); bekleed((V(*a),V(*u),V(*w),V(*nn)),Polygon([(-h0*T8,0),(h0*T8,0),(h1*T8,L),(-h1*T8,L)]),rij,g)
achtkant_lei(1092,12900,882,ZP*1000,G6); zet('Dakruiter - lekdorpel',comp([oc(960,ZP*1000-40,ZP*1000+60),oc(905,ZP*1000+60,ZP*1000+150)]),G6,'mwit')
z0=ZP*1000+150; hz=860.; b=hz*T8; zt=16850.; pn_=[];gv_=[]; ptn=Polygon([(-b,z0),(b,z0),(b,zt+80),(0,zt+640),(-b,zt+80)]); op_=spits((b-95)/1000,z0/1000+.0,zt/1000+.10,.42); bov=Polygon([(-b-25,zt+80),(0,zt+680),(b+25,zt+80),(b+25,zt+170),(0,zt+770),(-b-25,zt+170)])
RT=[plaats((math.cos(t),math.sin(t),0),hz*math.cos(t),hz*math.sin(t)) for t in np.arange(8)*math.pi/4]; reeks('Dakruiter - arcade',pp(ptn.difference(op_),0,95),RT,G6,'mwit'); reeks('Dakruiter - puntgeveltjes',pp(bov,-60,120),RT,G6,'mwit'); reeks('Dakruiter - kapiteel',comp([box(-b-20,-b+110,-22,60,16350,16420),box(b-110,b+20,-22,60,16350,16420)]),RT,G6,'mwit')
zet('Dakruiter - vloer',oc(840,z0-20,z0+10),G6,'lood'); zet('Dakruiter - plafond',oc(800,zt+60,zt+90),G6,'mwit'); ZS=21.25
zet('Dakruiter - spits onderlaag',oc(815,zt+80,ZS*1000-420,70),G6,'leidonker'); achtkant_lei(818,zt+80,73,ZS*1000-420,G6,[(i*100.,(i+1)*100.,'lei') for i in range(60)]); zet('Dakruiter - loden top',comp([oc(105,ZS*1000-700,ZS*1000,34)]),G6,'loodwit')
kl_=[(0,1000),(40,1000),(60,960),(120,930),(165,860),(185,700),(215,520),(270,400),(330,330),(345,290),(325,290),(0,560)]; klok=draai([(r_,15560+z*.72) for r_,z in kl_]); zet('Dakruiter - klok rond',klok,G6,'brons'); zet('Dakruiter - klokkenstoel',comp([staaf((-700,0,16330),(700,0,16330),110),staaf((0,-700,16420),(0,700,16420),90),buis((0,0,15600),(0,0,15850),16),Part.makeSphere(48,V(0,0,15610))]),G6,'hout'); lu=Part.makeTorus(430,16,V(0,330,16330),V(0,1,0)); zet('Dakruiter - luidwiel',comp([lu]+[_tr(box(-9,9,322,338,-430,430),App.Placement(V(0,0,16330),App.Rotation(V(0,1,0),a)).toMatrix()) for a in(0,45,90,135)]),G6,'ijzer')
bol=Part.makeSphere(140,V(0,0,21590)); zet('Dakruiter - bol rond',comp([bol,Part.makeCylinder(42,240,V(0,0,21240))]),G6,'goud')
M_=App.Placement(V(0,0,0),App.Rotation(V(0,0,1),0)).toMatrix(); zk=22340.; T=[veeg(vlk([(0,21700),(0,23020)]),ROND(17),vn=(0,1,0)),veeg(vlk([(-330,zk),(330,zk)]),ROND(15),vn=(0,1,0)),veeg(vlk(boogl(0,zk,165,165,0,360,40)[:-1]),PLAT(20,14),vn=(0,1,0),dicht=True)]
for k in range(4):
    a=k*math.pi/2; c_,s_=math.cos(a),math.sin(a); f=lambda p:[(x*c_-z*s_,zk+x*s_+z*c_) for x,z in p]
    for e in(-1,1): T.append(veeg(vlk(f([(290+55*math.cos(t)-55+40*(t/4.6),e*(12+55*math.sin(t)*(1-t/9))) for t in np.linspace(0,4.6,16)])),PLAT(16,9),vn=(0,1,0)))
    T.append(veeg(vlk(f([(115*math.cos(q),115*math.sin(q)) for q in np.linspace(math.pi/4,math.pi/4+.01,2)]+[(235,235)])),ROND(8,6),vn=(0,1,0)))
mesh('Dakruiter - kruis rond',np.concatenate(T),G6,'ijzer',[App.Placement(V(),App.Rotation(V(0,0,1),90)).toMatrix()]); sh=[]
for k in(0,4,6):
    t=k*math.pi/4+math.pi/8
    for z in np.arange(17.4,20.8,.55): r_=(818-(z*1000-zt-80)/(ZS*1000-420-zt-80)*745)/math.cos(math.pi/8); sh.append(App.Placement(V(r_*math.cos(t),r_*math.sin(t),z*1000),App.Rotation(V(0,0,1),math.degrees(t)+90)).toMatrix())
reeks('Dakruiter - klimhaken',comp([box(-10,10,-95,15,-8,2),box(-10,10,-103,-92,-8,60)]),sh,G6,'ijzer')
# ================================================================ 8. aanbouwen [F][O]
UA,VA=15.75,9.0; ZA=3.22; lichaam('Lage aanbouw',G7,box(HT_*1e3-50,UA*1e3,HN*1e3-50,VA*1e3,-400,ZA*1000)); MK=vlak((UA,HN),(UA,VA))[0]; MZ=vlak((UA,VA),(HT_,VA))[0]
D_=UU([rond(1750,1750,900),sbox(850,0,2650,1750)]); D2=UU([rond(1750,1750,800),sbox(950,0,2550,1750)]); SOL['Lage aanbouw'][2].append(_tr(pp(D_,-30,250),MK)); zet('Aanbouw - deurkozijn',_tr(pp(D_.difference(D2),60,190),MK),G7,'gwit'); zet('Aanbouw - deur',_tr(comp([pp(D2,130,180)]+[pp(sbox(x-7,20,x+7,2500).intersection(D2),118,132) for x in range(1050,2550,130)]),MK),G7,'deurbruin'); metsel(MK,sbox(0,-350,(VA-HN)*1000,ZA*1000).difference(D_),G7); weg=[]
def recht(nm,M,g,x,b,z0,z1,sol,kleur='gwit',spijl=0,tr=()):
    O=sbox(x-b/2,z0,x+b/2,z1); SOL[sol][2].append(_tr(pp(O,-30,230),M)); K_=O.difference(O.buffer(-55,join_style='mitre')); K_=UU([K_]+[sbox(x-b/2,z-22,x+b/2,z+22) for z in tr]); zet('%s - kozijn'%nm,_tr(pp(K_,80,150),M),g,kleur); zet('%s - glas'%nm,_tr(pp(O,120,128),M),g,'glas'); zet('%s - dorpel'%nm,_tr(profiel([(-50,z0-110),(120,z0-110),(120,z0+30),(-50,z0-30)],x-b/2-60,x+b/2+60),M),g,H)
    if spijl: zet('%s - roeden'%nm,_tr(pp(UU([sbox(x-b/2+b*i/spijl-6,z0,x-b/2+b*i/spijl+6,z1) for i in range(1,spijl)]+[sbox(x-b/2,z,x+b/2,z+12) for z in np.arange(z0+200,z1,200)]),110,122),M),g,'lood')
    return UU([O,sbox(x-b/2-60,z0-110,x+b/2+60,z0)])
for i,(a,b) in enumerate(((14.97,14.45),(13.84,13.33),(12.48,11.95),(11.31,10.81))): weg.append(recht('Aanbouw - venster %d'%(i+1),MZ,G7,(UA-(a+b)/2)*1000,(a-b)*1000,1700,3090,'Lage aanbouw','groenhout',3))
for i,(a,b) in enumerate(((9.26,8.52),(8.30,7.56))): weg.append(recht('Aanbouw - schuifvenster %d'%(i+1),MZ,G7,(UA-(a+b)/2)*1000,(a-b)*1000,1000,2900,'Lage aanbouw','gwit',0,(2320,)))
weg.append(recht('Aanbouw - klein venster',MZ,G7,(UA-6.05)*1000,480,1650,2220,'Lage aanbouw','gwit')); metsel(MZ,sbox(0,-350,(UA-HT_)*1000,ZA*1000).difference(UU(weg)),G7)
zet('Aanbouw - dakrand',box(HT_*1e3+50,UA*1e3+230,HN*1e3+70,VA*1e3+230,ZA*1000,ZA*1000+190).cut(box(HT_*1e3-50,UA*1e3+190,HN*1e3+20,VA*1e3+190,ZA*1000+110,ZA*1000+300)),G7,'gwit'); zet('Aanbouw - dakbedekking',box(HT_*1e3+50,UA*1e3+190,HN*1e3+70,VA*1e3+190,ZA*1000+100,ZA*1000+125),G7,'dakleer')
zet('Aanbouw - regenpijp',buis((4500,9060,1250),(4500,9060,3220),40),G7,'gwit'); zet('Aanbouw - standpijp',buis((4500,9060,-50),(4500,9060,1250),52),G7,'ijzer'); zet('Aanbouw - lamp boven de deur',_tr(comp([box(1050,2450,-150,-40,2960,3040),box(1700,1800,-60,0,2970,3030)]),MK),G7,'gwit')
US=-9.2; ZQ=3.62; lichaam('Sacristie',G7,box(US*1e3,-HT_*1e3+50,HK*1e3-50,VA*1e3,-400,ZQ*1000)); MS=vlak((-HT_,VA),(US,VA))[0]; weg=[venster('Sacristie - venster %d'%(i+1),MS,G7,(-HT_-u)*1000,.27,1.25,3.02,.34,staven=0,sol=['Sacristie']) for i,u in enumerate((-6.45,-7.65))]; metsel(MS,sbox(0,-350,(-HT_-US)*1000,ZQ*1000).difference(UU(weg)),G7); metsel(vlak((US,VA),(US,HK))[0],sbox(0,-350,(VA-HK)*1000,ZQ*1000),G7)
zet('Sacristie - dakrand',box(US*1e3-120,-HT_*1e3-20,HK*1e3+60,VA*1e3+120,ZQ*1000,ZQ*1000+200).cut(box(US*1e3-80,-HT_*1e3+30,HK*1e3,VA*1e3+80,ZQ*1000+120,ZQ*1000+300)).cut(prisma([(1000*a,1000*b) for a,b in KP],3000,5000)),G7,'gwit'); zet('Sacristie - dakbedekking',box(US*1e3-80,-HT_*1e3-20,HK*1e3+20,VA*1e3+80,ZQ*1000+110,ZQ*1000+135),G7,'dakleer')
# ================================================================ 9. terrein: maaiveld uit de laserhoogte, paden en hagen naar de foto's van 2001
def erf(r,st=1.):
    g=ndimage.gaussian_filter(lok.vol(lok.T)-lok.N,4.); xs=np.arange(-r,r+.01,st); X_,Y_=np.meshgrid(xs,xs); Z_=ndimage.map_coordinates(g,[(lok.h-lok.O[1]-Y_)*2-.5,(X_+lok.O[0]-lok.a)*2-.5],order=1,mode='nearest'); w=np.clip((r-np.maximum(abs(X_),abs(Y_)))/6,0,1); Z_=Z_*w-.65*(1-w); q=np.stack([X_,Y_,Z_],-1)*1000; a,b,c,d=q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]; return np.concatenate([np.stack([a,b,c],2).reshape(-1,3,3),np.stack([a,c,d],2).reshape(-1,3,3)])
pad_=lambda l,b:shapely.LineString([(1000*x,1000*y) for x,y in l]).buffer(b*500,join_style='mitre',cap_style='flat'); PA=UU([pad_([(24.4,0),(33,0),(33,15),(16,10.6),(4,10.6)],2.4),pad_([(16.8,5.2),(16.8,11)],1.9)])
zet('Paden van klinkers',comp([prisma(list(g.exterior.coords)[:-1],-120,75) for g in getattr(PA,'geoms',[PA])]),G8,'klinker')
def haag(nm,x0,y0,x1,y1,b,h,dicht=1500):
    L=math.hypot(x1-x0,y1-y0); n=int(L*dicht); t=rng.random(n); k=rng.integers(0,4,n); u=np.where(k==0,b/2,np.where(k==1,-b/2,rng.uniform(-b/2,b/2,n))); z=np.where(k>1,h,rng.uniform(.02,h,n)); d=np.array([(x1-x0)/L,(y1-y0)/L]); p=np.c_[x0+d[0]*L*t-d[1]*u,y0+d[1]*L*t+d[0]*u,z]+rng.normal(0,.022,(n,3)); a=rng.normal(size=(n,3)); a/=np.linalg.norm(a,axis=1)[:,None]; c=np.cross(a,rng.normal(size=(n,3))); c/=np.linalg.norm(c,axis=1)[:,None]; s=(.045*rng.uniform(.6,1.3,n))[:,None]; q=np.stack([p-a*s,p-c*s*.5,p+a*s,p+c*s*.5],1)*1000; mesh('Haag %s - blad'%nm,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]),G8,'haagblad')
    M=App.Placement(V(x0*1000,y0*1000,0),App.Rotation(V(0,0,1),math.degrees(math.atan2(d[1],d[0])))).toMatrix(); zet('Haag %s - kern'%nm,_tr(box(20,L*1000-20,-b*500+45,b*500-45,-100,h*1000-45),M),G8,'haagdonker')
mst=Part.makeCone(52,30,6700,V(24350,12500,-50)); zet('Vlaggenmast rond',comp([mst,Part.makeSphere(55,V(24350,12500,6690))]),G8,'gwit')
zet('Betonnen hok',comp([box(20900,24450,6900,9400,-300,2380).cut(box(21050,24300,7050,9250,2250,2600))]+[box(20850,24500,y-40,y+40,2380,2440) for y in(6890,9410)]+[box(x-40,x+40,6850,9450,2380,2440) for x in(20890,24460)]),G8,'beton')
for i,h_ in enumerate(((25.6,1.9,30.8,1.9),(30.8,1.9,30.8,6.6),(25.6,6.6,30.8,6.6),(25.6,-1.9,30.8,-1.9),(30.8,-1.9,30.8,-5.6),(4.6,12.6,15.0,12.6))): haag(str(i+1),*h_,.55,.78)
# ================================================================ uitwerken
for nm,(g,s,w) in SOL.items(): zet(nm+' - muurwerk',s.cut(w) if w else s,g,'voeg')
for (g,k),l in BUF.items(): mesh('%s - %s'%(g[2:],k),np.concatenate(l),g,k)
M0=App.Placement(V(VX*1000,VY*1000,0),App.Rotation(V(0,0,1),HOEK)).toMatrix(); m4=nm4(M0)      # van kapelassen naar oost/noord
for k,(s,g,kl) in list(OB.items()):
    if k in IN: IN[k]=([M0*m for m in IN[k][0]],IN[k][1])
    elif s is None: MES[k]=zetm(MES[k],m4).astype(np.float32)
    else: OB[k]=(_tr(s,M0),g,kl)
mesh('Erf',erf(46),G8,'gras')
opslaan()
