"""Hand-painted looking textures, computed on the rest-pose position of each texel."""
from lib import *
CACHE={}
def load(part):
    if part not in CACHE:
        z=np.load(ROOT+'/parts/'+part+'.npz'); d=z['d']; co=d[:,:3].astype(np.float64); c=dict(P=co,N=d[:,3:6],AO=np.clip(d[:,6],0,1),m=z['m'],res=int(z['res']),w=z['w'],ec=z['ec'])
        c['part_boot']=z['boot'] if 'boot' in z.files else np.ones(len(co)); c['n1']=fbm(co,7,3,11); c['n2']=fbm(co,30,3,21); c['n3']=fbm(co,130,2,31); c['st']=fbm(co*np.array([1,1,.22]),70,3,41); CACHE[part]=c
    return CACHE[part]
class Can:
    def __init__(s,M,base): s.M=M; s.ink=1.; s.c=np.tile(srgb(base),(len(M['P']),1))
    def fill(s,m,col,a=1.): m=(np.asarray(m,float)*a)[:,None]; s.c=s.c*(1-m)+srgb(col)*m
    def shade(s,m,k): s.c=s.c*(1+(np.asarray(m,float)*k))[:,None]
    def line(s,d,m=1.,w=.0030,dark=.55,light=.22):
        w=w*1.35; dark=dark*s.ink; light=light*s.ink
        """seam: dark core, soft falloff, lit lip on one side"""
        s.shade(m*(.75*np.exp(-(d/w)**2)+.25*np.exp(-(d/(w*3.2))**2)),-dark); s.shade(m*np.exp(-((d-w*2.1)/w)**2),light)
    def panel(s,d,col=None,m=1.,a=1.,w=.0028,dark=.5,puff=.10):
        i=ss(.0009,-.0009,d)*m
        if col: s.fill(i,col,a)
        s.shade(i*ss(0,-.016,d),puff); s.line(d,m,w,dark)
    def finish(s,dust='8f7550',dirt=.25,ao=.62,brush=1.,top=.16):
        M=s.M; z=M['P'][:,2]; s.shade(M['n1'],.40*brush); s.shade(M['n2'],.24*brush); s.shade(M['n3'],.09*brush); s.shade(M['st'],.12*brush)
        k=np.clip(.25+.6*M['n1']+.4*M['n2']+.4*ss(.45,0,z),0,1)*dirt; s.fill(k,dust); s.shade(M['N'][:,2],top); s.c*=(1-ao*(1-M['AO']))[:,None]; return np.clip(s.c,0,1)
def geom(M):
    P=M['P']; p,x,y,z,da,arm,neck=fields(P); g=dict(boot=M['part_boot'] if 'part_boot' in M else np.ones(len(P)),P=P,x=x,y=y,z=z,sx=P[:,0],da=da,arm=arm,neck=neck,N=M['N'])
    g['ta'],g['tha'],_,g['La']=limb(p,S,El,W,np.array([0,1.,0])); g['tl'],g['thl'],_,g['Ll']=limb(p,H,K,A,np.array([0,1.,0])); g['leg']=(~arm)&(z<.80+.55*np.clip(x,0,.2)); g['tor']=(~arm)&~g['leg']; g['back']=y>-.02
    g['au']=lambda c:((np.degrees(g['tha'])-c+180)%360-180)*np.pi/180*.048; g['lu']=lambda c,r=.07:((np.degrees(g['thl'])-c+180)%360-180)*np.pi/180*r; return g
GL=.500
def boots(c,g,p):
    z,P=g['z'],g['P']; b=(~g['arm'])&(z<.33); M_boot=g['boot']; m=ss(.320,.318,z)*b*M_boot; c.fill(m,p['boot']); c.line(z-.292,m,.0045,.5); c.line(z-.215+.10*g['y'],m,.0035,.35); c.shade(m*ss(.0,.14,z),.10); c.shade(m*np.exp(-((z-.105)/.030)**2),-.22)
    c.line(z-.095-.35*(g['y']-.02),m*(g['y']>-.05),.0025,.35); c.line(g['y']+.055-.4*z,m*(z<.11),.0025,.35); c.fill(b*ss(.010,.006,z),p['black']); c.line(z-.012,b*1.,.0025,.5)
def gloves(c,g,p):
    m=g['arm']*ss(GL-.002,GL+.002,g['ta']); c.fill(m,p['glove']); c.line(g['ta']-GL-.045,m,.0030,.4); c.shade(m*np.exp(-((g['ta']-GL)/.006)**2),.35)
    k=g['arm']&(g['ta']>.60); c.shade(k*np.clip(g['N'][:,1]*0+.5-g['ta']*0,0,1),-.05)
def stillsuit(c,g,p):
    c.ink=.72
    x,y,z,sx,ta,tl,La,Ll=(g[k] for k in('x','y','z','sx','ta','tl','La','Ll')); T=g['tor']*1.; B=g['tor']*g['back']*1.; Fm=g['tor']*(~g['back'])*1.; A_=g['arm']*1.; L=g['leg']*1.; au,lu=g['au'],g['lu']
    # ---- torso: vest, belt band, and one of two back rigs
    c.panel(np.maximum(np.maximum(x-(.128+.10*(z-1.2)),z-1.375),1.070-z),p['vest'],T); c.line(g['da'],(z>1.15)*(z<1.44)*1.,.0035,.4)
    if p.get('back','pack')=='pack':
        c.panel(box(sx,z,-.066,.048,1.120,1.338,.010),p['black'],B)
        for z0,z1 in ((1.250,1.304),(1.128,1.190)): c.panel(box(sx,z,-.080,.062,z0,z1,.004),p['strap'],B)
        c.panel(box(sx,z,-.030,-.004,1.098,1.225,.005),p['black'],B); c.panel(box(x,z,.085,.118,1.09,1.40,.004),p['strap'],B,.6)
    else:
        c.fill(B*ss(.150,.146,x)*(z>1.07)*(z<1.38),p['dark'],.6)
        for s_ in (1,-1): c.panel(box(sx*s_,z,.014,.082,1.235,1.362,.006),p['strap'],B); c.panel(box(sx*s_,z,.022,.074,1.244,1.353,.005),p['vest'],B)
        for z0 in (1.200,1.155,1.110): c.panel(np.maximum(abs(z-z0+.22*(x-.05))-.018,x-.100),p['strap'],B*(x>.008),.75)
        c.line(sx,B*(z>1.07)*(z<1.38),.0040,.7)
    c.panel(box(x,z,.018,.110,1.235,1.330,.010),p['strap'],Fm,.8); c.panel(box(x,z,.030,.098,1.247,1.285,.006),p['vest'],Fm)
    for z0 in (1.205,1.150,1.100): c.panel(abs(z-z0)-.016,p['strap'],Fm*(x<.118),.7)
    c.panel(abs(sx-.002)-.011,p['strap'],Fm*(z>1.07)*(z<1.38)); c.panel(abs(z-1.050)-.024,p['black'],T)
    # ---- waist and seat: angular painted panels
    wz=T*(z<1.032); c.line(z-(.985+.10*x),wz*(x<.075),.0026,.42); c.line(x-(.060+.18*(1.03-z)),wz*(z>.955),.0026,.42); c.line(z-(.945+.32*(x-.06)),wz*(x>.05),.0026,.42)
    c.panel(box(x,z,.082,.175,.955,1.005,.016),p['light'],wz,.35)
    hip=z-(.862+.36*x-.05*(~g['back'])); c.panel(abs(hip)-.010,p['dark'],(T+L)*(z>.80)*(z<1.0),.9); c.line(sx,(T+L)*(z<.86)*(z>.70),.0022,.35)
    # ---- arms: dark shoulder cap, one cuff at the elbow, one at the wrist
    c.fill(A_*ss(La*.52,La*.50,ta-.02*np.cos(g['tha'])),p['vest'],.85); c.line(ta-La*.51-.02*np.cos(g['tha']),A_,.0035,.4)
    c.fill(A_*ss(La-.040,La-.034,ta)*ss(La+.040,La+.034,ta),p['dark'],.45); c.fill(A_*ss(La+.036,La+.046,ta),p['light']); c.line(ta-La-.040-.012*np.cos(g['tha']),A_,.0035,.45); c.line(ta-La-.135,A_,.0030,.35)
    # ---- legs: dark inner panel, angular outer plates, knee band, calf patch
    iw=abs(lu(-62))-.052-.03*np.sin(tl*9); inner=ss(.0010,-.0010,iw); c.fill(L*inner*(tl<Ll-.055),p['dark'],.9); c.line(iw,L*(tl<Ll-.055)*(z<.80),.0035,.45)
    for s0,k in ((.110,.55),(.225,-.50)): c.line(tl-s0-k*lu(75),L*(abs(lu(75))<.085)*(1-inner),.0032,.40)
    c.fill(L*(1-inner)*ss(.112,.108,tl-.55*lu(75))*ss(.02,.05,tl),p['light'],.45)
    c.panel(np.maximum(Ll-.085-tl-.10*lu(180),tl-Ll+.012-.10*lu(180)),p['dark'],L,.95); c.panel(box(lu(180),tl,-.044,.044,Ll-.050,Ll+.055,.012),p['vest'],L)
    c.fill(L*ss(Ll+.010,Ll+.020,tl),p['light']); c.line(tl-Ll-.040+.10*lu(0),L,.0035,.40); c.panel(box(lu(48),tl,-.034,.034,Ll+.065,Ll+.185,.004),p['black'],L,.85)
    gloves(c,g,p); boots(c,g,p)
def tunic(c,g,p):
    """sleeveless black fighter outfit, bare arms, wrist wraps"""
    x,z,ta,tl,Ll=g['x'],g['z'],g['ta'],g['tl'],g['Ll']; A_=g['arm']*1.; T=g['tor']*1.; L=g['leg']*1.; bare=A_*ss(-.012,-.010,g['da']-.030+0*z); bare=A_*np.maximum(ss(.030,.032,g['da']),ss(.10,.104,ta))
    c.line(g['da']-.030,(z>1.15)*1.,.0040,.6); c.panel(abs(z-1.000)-.024,p['black'],T); c.line(g['sx'],T*g['back']*(z>1.03),.0026,.35); c.line(z-1.335+.15*x,T*g['back'],.0026,.35)
    for a in (.055,.100): c.line(x-a+.02*np.sin(z*20),(T+L)*(z<.97)*(z>.5),.0050,.30,.16)
    c.fill(bare,p['skin']); c.shade(bare*g['N'][:,2],.10); c.panel(np.where(g['arm'],abs(ta-.460)-.052,1),p['black']); 
    for s0 in (.430,.460,.490): c.line(ta-s0,A_,.0022,.4)
    h=A_*(ta>.515); c.fill(h,p['skin']); boots(c,g,p)
def uniform(c,g,p):
    """dark officer coat with belt, piping and cuffs"""
    x,z,ta=g['x'],g['z'],g['ta']; T=g['tor']*1.; A_=g['arm']*1.; Fm=T*(~g['back']); c.line(g['sx']-.03,Fm*(z>1.0),.0030,.5); c.line(g['sx'],T*g['back']*1.,.0026,.4); c.line(x-.085+.10*(z-1.2),T*(z>1.0),.0026,.35); c.line(g['da'],(z>1.15)*1.,.0035,.5)
    c.panel(abs(z-.985)-.022,p['black'],T); c.panel(box(g['sx'],z,-.022,.022,.965,1.005,.004),p['trim'],Fm); c.panel(np.where(g['arm'],box(g['P'][:,1],ta,-.022,.030,-.09,.030,.006),1),p['strap'])
    c.panel(np.where(g['arm'],abs(ta-.455)-.040,1),p['strap']); c.line(abs(ta-.455)-.032,A_,.0020,-.6,0)
    for z0 in (1.08,1.16,1.24,1.32): d=np.hypot(abs(g['sx']-.03)-.030,z-z0)-.0075; c.panel(d,p['trim'],Fm,1,.002)
    c.fill(A_*ss(GL-.002,GL+.002,ta),p['skin'] if p.get('barehand') else p['glove']); boots(c,g,p)
OUTFITS=dict(stillsuit=stillsuit,tunic=tunic,uniform=uniform)
PALETTES=dict(
 pousti=dict(base='655747',light='746147',vest='554a3f',strap='66594b',dark='463b31',black='2a231e',glove='3a3028',boot='66563f',dust='7d6a45'),
 pisek=dict(base='746450',light='826e4e',vest='635545',strap='72624e',dark='564939',black='3c332a',glove='524638',boot='766344',dust='87734c'),
 tmavy=dict(back='plates',base='4b4038',light='6a5540',vest='473d36',strap='5c4f3f',dark='332b26',black='241e1b',glove='352b25',boot='594838',dust='80643f'),
 arena=dict(base='211d22',black='121013',boot='1b181b',dust='4a4048',skin='cdb8aa'),
 namornik=dict(base='23262f',black='14151a',strap='30343f',trim='8b7c55',glove='17171b',boot='17171a',dust='3a3b40'))
def paint_body(outfit,pal,skin):
    M=load('body'); g=geom(M); p=dict(PALETTES[pal]); p['skin']=p.get('skin',skin) if outfit=='tunic' else skin; c=Can(M,p['base']); OUTFITS[outfit](c,g,p); return M,c.finish(p['dust'],.30 if outfit=='stillsuit' else .10,brush=1. if outfit=='stillsuit' else .7)
def paint_head(skin,hair='0f0a07',beard=None,brow=1.,collar='43372e',scalp='hair_short',lips=None,slope=.35):
    M=load('head'); P=M['P']; x,y,z=abs(P[:,0]),P[:,1],P[:,2]; sx=P[:,0]; c=Can(M,skin); n2,n3=M['n2'],M['n3']; ec=M['ec']; u=(x-abs(ec[0][0])-.0005)/.0135; w=np.clip(1-u*u,0,1); ez=z-ec[0][2]+.0004-.0018*u; zu=.0036*w**.6; zl=-.0029*w**.8; eye=(abs(u)<1)&(ez<zu)&(ez>zl)&(y<-.085); face_=(y<-.055)&~eye
    bl=lambda a,b,d,r:np.exp(-(((x-a)**2+(y-b)**2+(z-d)**2)/r**2))
    # painted light and colour zones
    c.fill(.55*bl(.048,-.12,1.540,.024)+.45*bl(0,-.165,1.545,.018)+.35*bl(.078,-.03,1.56,.03),'a8583c',.55); c.shade(bl(.040,-.13,1.556,.016)+bl(0,-.17,1.565,.012)+.6*bl(0,-.14,1.625,.030),.16)
    c.shade(bl(.030,-.135,1.583,.014),-.30); c.shade(bl(.052,-.10,1.515,.020),-.22); c.shade(bl(0,-.150,1.492,.010),-.20); c.shade(ss(1.475,1.445,z)*(y<.02),-.30); c.shade(np.exp(-((x-.0205)/.0026)**2)*np.exp(-((z-1.536)/.009)**2)*face_,-.22)
    # hard planes of light and shadow, as painted on a low-poly head
    N=M['N']; c.shade(N[:,2],.55); c.shade(abs(N[:,0])*ss(1.67,1.60,z),-.24); c.shade(N[:,0],.07); c.shade(np.exp(-((x-.0135)/.0045)**2)*ss(1.60,1.585,z)*ss(1.535,1.55,z)*(y<-.125),-.24); c.shade(np.exp(-(x/.0045)**2)*ss(1.60,1.585,z)*ss(1.54,1.55,z)*(y<-.14),.16); c.shade(bl(.030,-.13,1.587,.011),-.30)
    # brows: thick angular strokes, thin at the temple
    t=(x-.0095)/.047; mid=1.5868-.0053*slope+(.0070+.0080*slope)*np.minimum(t/.72,1)-.0030*np.clip((t-.72)/.28,0,1); half=.0050*np.interp(t,[0,.12,.6,1],[.65,1.,.72,.10])*brow; d=np.abs(z-mid)-half; c.fill(ss(.0011,-.0009,d+.0005*n3)*(t>0)*(t<1)*(y<-.085)*(~eye),hair,.90)
    # lids: heavy painted upper line, crease above, soft lower line
    near_=(abs(u)<1.15)&(y<-.085); c.fill(np.exp(-((ez-zu-.0012)/.0016)**2)*near_*np.clip(w+.25,0,1),'26160f',.72); c.shade(np.exp(-((ez-zu-.0045)/.0035)**2)*near_,-.22); c.shade(np.exp(-((ez-zl+.0012)/.0018)**2)*near_*w,-.18)
    # mouth
    lz=1.5022; lm=ss(.027,.021,x)*(y<-.06); c.fill(lm*np.exp(-((z-lz)/.0068)**2),lips or 'a0583f',.55); c.fill(lm*np.exp(-((z-lz)/.0019)**2),'3a1a14',.92); c.shade(np.exp(-(x/.017)**2)*np.exp(-((z-1.5245)/.0040)**2)*(y<-.13),-.30); c.fill(np.exp(-((x-.0078)/.0034)**2-((z-1.5268)/.0024)**2)*(y<-.13)*(N[:,2]<-.35),'2a130e',.75)
    if beard=='stubble': c.fill(ss(1.545,1.500,z)*ss(-.01,-.07,y)*ss(1.44,1.46,z)*face_*(1+.5*n3),hair,.22); c.fill(np.exp(-((z-1.522)/.007)**2)*ss(.034,.026,x)*face_,hair,.16)
    elif beard:
        # one mass: heavy moustache, corners, chin, fading back under the jaw
        q=.0014*n3+.0012*M['n2']; top=z-(1.5235-.0150*np.clip(x/.036,0,1.3)**2+.0018*np.exp(-(x/.004)**2)*-1); side=x-(.0370-.16*np.clip(1.488-z,0,.05)); mouth=1-np.hypot(x/.0215,(z-1.5020)/np.where(z>1.5020,.0080,.0085)); d=np.maximum(np.maximum(top,side),mouth*.010)+q
        c.fill(ss(.0030,-.0024,d)*(y<-.075),hair,.96)
        jw=z-(1.466-.16*np.clip(y+.115,0,.08))+q; c.fill(ss(.0050,-.0040,jw)*ss(-.045,-.095,y)*(z>1.425),hair,.62); c.fill(ss(1.535,1.500,z)*ss(-.03,-.10,y)*(z>1.44)*face_,hair,.10)
    if scalp:
        az=np.degrees(np.arctan2(x,-(y+.045))); s=z-hairline(az,scalp); c.fill(ss(-.0015,.0015,s)*(~eye),hair,.97)
    c.fill(ss(1.425,1.420,z-.42*(y+.03)),collar)
    out=c.finish(skin,0,.80,.40,.0)
    # eyes last: sclera in shadow, iris cut by the lid, pupil, one highlight
    if eye.any():
        r=np.hypot(x-abs(ec[0][0]),ez-.0006)*1000; k=lambda a,b:ss(b,a,r)[:,None]; col=np.tile(srgb('8f7c69'),(len(P),1)); col=col*(1-k(4.0,4.5))+srgb('24150d')*(.7+.8*ss(1.5,4,r))[:,None]*k(4.0,4.5); col=col*(1-k(1.6,2.0))+srgb('080504')*k(1.6,2.0)
        side=np.where(sx>0,1.,-1.); hl=np.exp(-((((sx-side*abs(ec[0][0]))+.0014)**2+(ez-.0022)**2)/.0007**2)); col=col*(1-.60*ss(.0035,0,zu-ez)-.25*ss(.6,1,abs(u)))[:,None]+hl[:,None]*.75; out[eye]=np.clip(col,0,1)[eye]
    return M,out
def paint_hair(part,hair='0f0a07'):
    M=load(part); P=M['P']; c=Can(M,hair)
    if part=='hair_braids':
        b=braid(P[:,0],P[:,1],P[:,2]); d=np.minimum(b,1-b); k=np.exp(-(d/.085)**2)*ss(.062,.035,P[:,1])*(P[:,2]>1.56); c.fill(k,'4a3a30',.70); c.fill(ss(.25,.5,d)*(P[:,1]<.05),'211812',.6); c.shade(np.sin(P[:,1]*2*np.pi/.011+d*7)*(P[:,1]<.05),.16)
    else: c.fill(np.clip(M['N'][:,2],0,1)*.5+.25*np.clip(fbm(P*np.array([1,1,.3]),60,2,3),0,1),'1d150e',.7)
    return M,c.finish(hair,0,.25,.0,.0)
def paint_cloth(part,col,dark='4a371f'):
    M=load(part); P,N=M['P'],M['N']; c=Can(M,col); f=fbm(P*np.array([1.6,1.6,.45]),34,3,5); g=fbm(P*np.array([.8,.8,1.8]),30,3,9); c.shade(ss(.1,.6,f),-.10 if part in ('scarf_cowl','scarf_wrap') else -.20); c.shade(ss(.1,.6,-f),.10); c.shade(N[:,2],.38); c.fill(ss(.0,.8,M['n1']),dark,.16)
    if 'tail' in part: c.fill(ss(P[:,2].min()+.09,P[:,2].min(),P[:,2]+.02*M['n2'])*(P[:,1]>0),dark,.40)
    c.shade(np.sin(P[:,2]*2*np.pi/.0032)*np.sin(P[:,0]*2*np.pi/.0032),.05); return M,c.finish(col,.0,1.05,.22,.12)
def paint_turban(col):
    M=load('turban'); P=M['P']-[0,-.040,1.612]; c=Can(M,col); a=np.arctan2(P[:,0],-P[:,1]); el=np.arctan2(P[:,2],np.hypot(P[:,0],P[:,1])); up=el>.80+.18*np.cos(a+.5); s=np.where(up,el-.45*np.sin(a+1),el+.26*np.sin(a+.4))*8.5; c.line((el-.80-.18*np.cos(a+.5))*.1,1.,.004,.45); c.shade(np.cos(s),.28); d=((s/(2*np.pi)+.5)%1-.5); c.line((abs(d)-.36)*.09,1.,.0028,.6); c.shade(fbm(np.stack([a*.03,s*.02,0*a],1),110,3,2),.45); return M,c.finish(col,0,.7,.7,.15)
def paint_belt(p):
    M=load('belt_pouches'); P,N=M['P'],M['N']; z=P[:,2]; c=Can(M,p['strap']); c.line(abs(z-.965-.010*np.cos(np.arctan2(P[:,0],P[:,1]+.025)))-.017,1.,.0018,.35); c.shade(np.clip(N[:,2],0,1),.35); c.line(z-.972,(np.hypot(P[:,0],P[:,1]+.02)>.150)*1.,.0025,.45); c.shade(M['st'],.4); return M,c.finish(p['dust'],.22,.6,1.)
def paint_coat(p):
    M=load('coat_skirt'); P=M['P']; c=Can(M,p['base']); a=np.arctan2(P[:,0],P[:,1]+.025); c.line(P[:,0],(P[:,1]>0)*1.,.003,.5); c.shade(np.sin(a*9),.22); c.line(P[:,2]-.525,1.,.0025,.3); return M,c.finish(p['dust'],.10,.6,.7)
def paint_sheath(p):
    M=load('sheath'); c=Can(M,p['black']); z=M['P'][:,2]; c.fill(ss(1.068,1.074,z),p['strap']); c.line(z-1.071,1.,.003,.6); c.line(z-.96,1.,.0025,.4); c.shade(np.clip(M['N'][:,1],0,1),.45); c.shade(M['st'],.4); return M,c.finish(p['dust'],.3,.5,1.)
def paint_hooks():
    M=load('hooks'); c=Can(M,'5e4a36'); c.shade(M['st'],.6); return M,c.finish('8a6a44',.2,.4,1.)
def paint_knife():
    M=load('knife'); c=Can(M,'dcc9a4'); hp=(W+(W-El)/norm(W-El)*.085)*[-1,1,1]; s=-(M['P'][:,1]-hp[1]); c.fill(ss(.052,.046,s),'4a3a2c'); c.shade(fbm(M['P'],60,3,2),.3); return M,c.finish('b09a70',.1,.3,.5,.1)
