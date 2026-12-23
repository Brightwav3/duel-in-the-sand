"""Original costumes for the duel. Registered on top of the kit, the kit itself is not changed."""
from lib import *
import paint
from paint import Can,load,geom,box
def zig(u,n): return np.abs(((u*n)%1)-.5)*2
def wrapcoat(c,g,p):
    """crossed wrap jacket, patterned hem, one sleeve, bandaged forearms and shins"""
    x,z,ta,tl,Ll,sx,La=(g[k] for k in('x','z','ta','tl','Ll','sx','La')); A_=g['arm']*1.; T=g['tor']*1.; L=g['leg']*1.; Fm=T*(~g['back']); au,lu=g['au'],g['lu']; right=(sx<0)*1.
    # trousers
    leg=L*1.; c.fill(leg,p['cloth']); c.line(lu(90),leg,.003,.35); [c.line(tl-s-.05*np.sin(g['thl']+s*30),leg*(tl<Ll),.004,.28) for s in (.14,.22,.31)]
    sh=L*ss(Ll+.03,Ll+.036,tl); c.fill(sh,p['band']); q=(tl-Ll)*22+g['thl']/(2*np.pi); c.line((abs((q%1)-.5)-.44)*.05,sh,.0022,.5); c.shade(sh*np.sin(q*2*np.pi),.10)
    # jacket: diagonal overlap with a trimmed edge
    dg=sx*1.05-(z-1.215)*.62; c.fill(Fm*ss(-.001,.001,dg)*(z>1.03),p['base2']); c.line(dg,Fm*(z>1.03),.0035,.6); e=abs(dg-.017)-.011; c.panel(e,p['trim'],Fm*(z>1.03),1,.0022); c.fill(Fm*(z>1.03)*ss(.001,-.001,e+.004)*(zig(z,34)>.52),p['base'])
    c.line(sx,T*g['back']*(z>1.04),.003,.4); yo=z-1.345+.25*x; c.panel(abs(yo)-.012,p['trim'],T*g['back'],1,.0022); c.fill(T*g['back']*ss(.001,-.001,abs(yo)-.007)*(zig(sx,30)>.5),p['base'])
    # sash
    s=abs(z-1.035)-.050; c.panel(s,p['sash'],T,1,.003); [c.line(z-1.035-k-.012*np.sin(sx*22+k*60),T*(s<0),.0026,.45) for k in (-.028,-.006,.018)]
    # arms
    c.line(g['da']-.012,(z>1.15)*1.,.004,.5); sl=A_*np.where(sx<0,1.,ss(.19,.186,ta)) if p.get('onesleeve') else A_; bare=A_*(1-sl); c.fill(bare,p['skin']); c.line(ta-.188,A_*(sx>0)*(1 if p.get('onesleeve') else 0),.004,.5)
    if p.get('barearms'): bare=A_*ss(.045,.049,ta); c.fill(bare,p['skin']); c.line(ta-.047,A_,.004,.5); [c.panel(abs(ta-k-.012*np.cos(g['tha']*3))-.007,p['mark'],A_,.9,.0015,.15) for k in (.10,.125,.15)]
    fb=A_*ss(La+.045,La+.049,ta)*ss(.515,.511,ta); c.fill(fb,p['band']); q=(ta-La)*26+g['tha']/(2*np.pi); c.line((abs((q%1)-.5)-.44)*.045,fb,.002,.5); c.shade(fb*np.sin(q*2*np.pi),.10)
    h=A_*(ta>.511); c.fill(h,p['skin']); c.fill(h*ss(.60,.597,ta),p['band'],.9)
    # soft shoes
    b=(~g['arm'])&(z<.33); m=ss(.135,.132,z+.10*g['y'])*b*g['boot']; bt=b*g['boot']*(1-ss(.135,.132,z+.10*g['y'])); c.fill(bt,p['band']); c.shade(bt*np.sin(z*260+g['y']*30),.16); c.fill(m,p['shoe']); c.line(z+.10*g['y']-.134,b*g['boot'],.003,.5); c.fill(b*ss(.010,.006,z),p['black'])
def blacksuit(c,g,p):
    x,z,ta,tl,Ll,sx,La=(g[k] for k in('x','z','ta','tl','Ll','sx','La')); A_=g['arm']*1.; T=g['tor']*1.; L=g['leg']*1.; Fm=T*(~g['back']); au,lu=g['au'],g['lu']
    c.fill(L,p['cloth']); c.line(lu(90),L,.003,.35); [c.line(tl-s-.05*np.sin(g['thl']+s*30),L*(tl<Ll),.004,.30) for s in (.14,.22,.31)]
    dg=sx*1.05-(z-1.215)*.62; c.fill(Fm*ss(-.001,.001,dg)*(z>1.03),p['base2']); c.line(dg,Fm*(z>1.03),.0035,.55); c.line(sx,T*g['back']*(z>1.04),.003,.4)
    s=abs(z-1.035)-.026; c.panel(s,p['sash'],T,1,.003); c.line(z-1.035-.004*np.sin(sx*22),T*(s<0),.002,.35)
    c.fill(A_*ss(.047,.050,ta),p['skin']); c.line(ta-.048,A_,.004,.55); c.fill(A_*(ta>.511),p['skin']); w=abs(ta-.468)-.030; c.panel(w,p['band'],A_,1,.003,.2); [c.line(ta-k,A_,.002,.35) for k in (.455,.480)]
    b=(~g['arm'])&(z<.40); m=b*ss(.352,.348,z); c.fill(m,p['shoe']); c.line(z-.350,b*1.,.004,.55); c.line(z-.325,b*1.,.002,.3); c.line(z+.10*g['y']-.134,b*g['boot'],.003,.35); c.fill(b*ss(.010,.006,z),p['black'])
def coat(p,old=paint.paint_coat):
    if 'trim' not in p or 'base2' not in p: return old(p)
    M=load('coat_skirt'); P=M['P']; z=P[:,2]; c=Can(M,p['base']); a=np.arctan2(P[:,0],P[:,1]+.025); c.shade(np.sin(a*9),.20); c.line(P[:,0],(P[:,1]>0)*1.,.003,.5)
    hz=z-z.min(); u=a/(2*np.pi); c.fill(ss(.150,.148,hz)*ss(.018,.020,hz),p['trim']); c.fill(ss(.142,.140,hz)*ss(.026,.028,hz)*(zig(u,26)>(hz-.026)/.115),p['base2']); c.line(hz-.149,1.,.0025,.5); c.line(hz-.019,1.,.0025,.5); c.line(hz-.185,1.,.0025,-.8,0); return M,c.finish(p['dust'],.12,.6,.6)
paint.paint_coat=coat; paint.OUTFITS['wrapcoat']=wrapcoat; paint.OUTFITS['blacksuit']=blacksuit
paint.PALETTES.update(
 yska=dict(base='1f3f4c',base2='2c5866',trim='d8c39a',cloth='8d7c60',band='c4b08a',sash='b8632a',shoe='5b3a28',black='1d1a18',dust='9a7a52',strap='6b4a30',vest='6b4a30',onesleeve=1),
 dromar=dict(base='1f1c1e',base2='262225',trim='262225',cloth='1d1b1c',band='171516',sash='141213',shoe='1a1718',black='0e0d0d',dust='4a3a30',strap='1a1718',vest='1a1718'),
 lidA=dict(base='5a4b3a',base2='665542',trim='4a3f34',cloth='54483a',band='6b5d48',sash='3c3028',shoe='40332a',black='1d1a18',dust='7a624a',strap='4a3c30',vest='4a3c30'),
 lidB=dict(base='4b3c32',base2='57463a',trim='6e5c46',cloth='463b33',band='62543f',sash='33302e',shoe='362a22',black='1d1a18',dust='745a46',strap='4a3c30',vest='4a3c30'),
 lidC=dict(base='45423a',base2='504c42',trim='6a5a44',cloth='4e4539',band='665842',sash='43302a',shoe='362a22',black='1d1a18',dust='745e48',strap='4a3c30',vest='4a3c30'))
def head(skin,old=paint.paint_head,**k):
    """pale and hairless: cold grey skin, sunken eyes"""
    M,o=old(skin,**k)
    if skin!='cdc6bd': return M,o
    P=M['P']; x,y,z=abs(P[:,0]),P[:,1],P[:,2]; ex,ez=abs(M['ec'][0][0]),M['ec'][0][2]; sk=(z>1.43)[:,None]; g=o.mean(1,keepdims=True)*np.array([.99,1.0,1.03]); o=np.where(sk,o*.28+g*.72,o)
    e=np.exp(-(((x-ex)/.021)**2+((z-ez)/.013)**2))*(y<-.07); eye=np.hypot((x-ex)/.0135,(z-ez)/.0036)<1; o=o*(1-.62*e*(~eye))[:,None]
    k_=ss(1.446,1.442,z-.42*(y+.03))[:,None]; o=o*(1-k_)+srgb('1f1c1e')*k_; return M,o
paint.paint_head=head
CAST=dict(
 yska=dict(outfit='stillsuit',palette='pousti',skin='9a6544',hair='hair_braids',scarf=dict(color='86745a',parts=['scarf_cowl','scarf_tail_long']),gear=['sheath'],pose='stoj',scale=.97,slim=.94,face=dict(jaw=-.5,long=.1,nose=.0,cheek=.5,brow=-.2,chin=.1),brow=.9,slope=.45),
 dromar=dict(outfit='blacksuit',palette='dromar',skin='cdc6bd',gear=[],pose='stoj',scale=1.08,slim=1.08,face=dict(jaw=.9,long=.5,nose=.2,nosew=.5,cheek=.6,brow=.9,chin=.6),brow=-1.,slope=1.),
 lidA=dict(outfit='wrapcoat',palette='lidA',skin='8a5a3e',turban='75654c',scarf=dict(color='6e5e44',parts=['scarf_cowl']),gear=['coat_skirt'],pose='stoj',beard='stubble'),
 lidB=dict(outfit='wrapcoat',palette='lidB',skin='a06a4a',hair='hair_curly',scarf=dict(color='5c4636',parts=['scarf_cowl']),gear=['coat_skirt'],pose='stoj',scale=.96),
 lidC=dict(outfit='wrapcoat',palette='lidC',skin='7a4e36',hair='hair_braids',scarf=dict(color='6a5b45',parts=['scarf_cowl']),gear=['coat_skirt'],pose='stoj',scale=.92,slim=.92,face=dict(jaw=-.8)))
