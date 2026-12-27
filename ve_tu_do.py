"""Khung vẽ tự do: hình cơ bản, vectơ, nhãn và thư viện bộ phận (dụng cụ thí nghiệm, tế bào, địa lí).
Dùng làm kiểu "tu_do", và làm phần "them" vẽ chồng lên mọi kiểu khác."""
import math
from ve_co_ban import *
from ve_mon import KIEU,kieu
BP={}
def bo(f):BP[f.__name__]=f;return f
KINH='#5E7387';NUOC='#8CCBF2'
# Mỗi bộ phận vẽ quanh gốc (0,0) và trả về các mốc của nó. Gốc nằm ở đáy giữa nếu là vật đứng trên mặt bàn, ở tâm nếu là vật khác.
@bo
def coc(h,w=96,c=112,muc=.6,mau=NUOC,vach=False):
    a=w/2;y=-c*muc*.94
    if muc>0:h.ve(f'M{-a+2} {y} H{a-2} V-8 A7 7 0 0 1 {a-9} -1.5 H{-a+9} A7 7 0 0 1 {-a+2} -8 Z',mau,None,0,mo=.75);h.duong([(-a+2,y),(a-2,y)],'#4E9CCB',1.8)
    h.ve(f'M{-a-7} {-c-3} Q{-a} {-c-2} {-a} {-c+7} V-9 A9 9 0 0 0 {-a+9} 0 H{a-9} A9 9 0 0 0 {a} -9 V{-c}',None,KINH,2.6)
    if vach:
        for i in range(1,5):h.duong([(a-15,-c*i*.18),(a-4,-c*i*.18)],KINH,1.4)
    return dict(mieng=(0,-c),mat_nuoc=(0,y),trong=(0,y/2),day=(0,0),phai=(a,-c/2),trai=(-a,-c/2))
@bo
def ong_nghiem(h,w=28,c=130,muc=.4,mau=NUOC):
    a=w/2;y=-c*muc
    if muc>0:h.ve(f'M{-a+1.5} {min(y,-a)} H{a-1.5} V{-a} A{a-1.5} {a-1.5} 0 0 1 {-a+1.5} {-a} Z',mau,None,0,mo=.8);h.duong([(-a+1.5,min(y,-a)),(a-1.5,min(y,-a))],'#4E9CCB',1.6)
    h.ve(f'M{-a-4} {-c} H{-a} V{-a} A{a} {a} 0 0 0 {a} {-a} V{-c} H{a+4}',None,KINH,2.4);return dict(mieng=(0,-c),trong=(0,y/2),day=(0,0),phai=(a,-c/2),trai=(-a,-c/2))
@bo
def binh_tam_giac(h,w=110,c=135,muc=.4,mau=NUOC):
    a=w/2;b=w*.16;n=c*.28;q=lambda y:a-4-(a-b-4)*(y/(c-n));y=(c-n)*min(muc,.95)
    if muc>0:h.ve(f'M{-q(y)} {-y} H{q(y)} L{a-5} -4 Q{a-6} -1 {a-11} -1 H{-a+11} Q{-a+6} -1 {-a+5} -4 Z',mau,None,0,mo=.8);h.duong([(-q(y),-y),(q(y),-y)],'#4E9CCB',1.8)
    h.ve(f'M{-b-4} {-c} H{-b} V{-c+n} L{-a+1} -9 Q{-a-2} 0 {-a+9} 0 H{a-9} Q{a+2} 0 {a-1} -9 L{b} {-c+n} V{-c} H{b+4}',None,KINH,2.6);return dict(mieng=(0,-c),trong=(0,-y/2),day=(0,0),phai=(a*.7,-c*.35),trai=(-a*.7,-c*.35))
@bo
def den_con(h,lua=True):
    h.ve('M-34 -30 Q-34 -44 -12 -48 H12 Q34 -44 34 -30 L28 -4 Q27 0 22 0 H-22 Q-27 0 -28 -4 Z','#D9ECF8',KINH,2.4);h.ve('M-32 -22 L-28 -4 Q-27 -1.5 -22 -1.5 H22 Q27 -1.5 28 -4 L32 -22 Z','#B9A6E0',None,0,mo=.8)
    h.hop(-11,-58,22,11,'#8B95A1',DEN,1.6,2);h.hop(-4,-65,8,8,'#F4F1E6',DEN,1.2)
    if lua:h.ve('M0 -112 C17 -92 15 -72 0 -65 C-15 -72 -17 -92 0 -112 Z','#F2994A',None,0,tinh=False);h.ve('M0 -92 C9 -82 8 -71 0 -67 C-8 -71 -9 -82 0 -92 Z','#FFE08A',None,0,tinh=False)
    return dict(lua=(0,-112),than=(0,-26),phai=(34,-28),trai=(-34,-28))
@bo
def kieng(h,w=130,c=130):
    """kiềng ba chân có lưới"""
    a=w/2;h.duong([(-a+8,-c),(-a-4,0)],DEN,3.6);h.duong([(a-8,-c),(a+4,0)],DEN,3.6);h.hop(-a,-c-6,w,6,'#A9B4C0',DEN,1.6);return dict(mat=(0,-c-6),phai=(a,-c),trai=(-a,-c))
@bo
def gia_do(h,c=260,tay=110,cao_tay=None,lat=False):
    s=-1 if lat else 1;t=cao_tay or c-26;h.hop(-46,-12,92,12,'#6B7683',DEN,2,3);h.hop(-4,-c,8,c-12,'#A9B4C0',DEN,1.6,2);h.hop(min(0,s*tay)-0,-t-4,tay,8,'#A9B4C0',DEN,1.6,2);h.hop(-9,-t-9,18,18,'#6B7683',DEN,1.6,3);return dict(dau=(s*tay,-t),treo=(s*tay*.86,-t+4),de=(0,-6))
@bo
def nhiet_ke(h,c=170,muc=.5,mau='#D64545'):
    h.hop(-6,-c,12,c-8,'#FFFFFF',KINH,2,6);h.tron(0,-8,9,mau,KINH,2);y=16+(c-34)*muc;h.hop(-2.2,-y,4.4,y-8,mau,None,0)
    for i in range(1,9):h.duong([(-6,-16-(c-34)*i/9),(-1.5,-16-(c-34)*i/9)],KINH,1)
    return dict(bau=(0,-8),dinh=(0,-c),muc=(0,-y),phai=(6,-c*.6),trai=(-6,-c*.6))
@bo
def vat(h,w=70,c=50,nhan='',mau=None):
    h.hop(-w/2,-c,w,c,mau or '#F2C27A',DEN,2.2,3)
    if nhan:h.chu(0,-c/2,nhan)
    return dict(tam=(0,-c/2),tren=(0,-c),duoi=(0,0),phai=(w/2,-c/2),trai=(-w/2,-c/2))
@bo
def qua_cau(h,r=20,mau='#F2994A',nhan=''):
    h.tron(0,0,r,h.khoi_cau(mau),'#5B6572',1.6)
    if nhan:h.chu(0,0,nhan)
    return dict(tam=(0,0),tren=(0,-r),duoi=(0,r),phai=(r,0),trai=(-r,0))
@bo
def nghieng(h,goc=30,day=300,nhan='α'):
    """mặt phẳng nghiêng dốc lên về bên phải, gốc ở chân dốc"""
    g=math.radians(goc);c=day*math.tan(g);h.duong([(0,0),(day,0),(day,-c)],DEN,2.4,kin=True,nen=h.nhat);r=52;h.ve(f'M{r} 0 A{r} {r} 0 0 0 {r*math.cos(g)} {-r*math.sin(g)}',None,DEN,1.8)
    if nhan:h.chu((r+16)*math.cos(g/2),-(r+16)*math.sin(g/2),nhan)
    return dict(chan=(0,0),dinh=(day,-c),giua=(day/2,-c/2),goc=(day,0))
@bo
def nam_cham(h,w=130,c=36,dao=False):
    N,S=('#D64545','N'),('#3B6FC4','S');A=(S,N) if dao else (N,S)
    for i,(m,t) in enumerate(A):h.hop(-w/2+i*w/2,-c/2,w/2,c,m,DEN,2);h.chu(-w/4+i*w/2,0,f'**{t}**',mau='#FFFFFF')
    return dict(N=(w/2 if dao else -w/2,0),S=(-w/2 if dao else w/2,0),tam=(0,0))
# ---- sinh học
@bo
def mang(h,dai=420,so=None):
    """lớp kép phospholipid nằm ngang: mỗi phân tử một đầu tròn và đúng hai đuôi"""
    n=so or round(dai/20);b=dai/n
    for i in range(n):
        x=-dai/2+b*(i+.5)
        for s in(-1,1):
            for e in(-1,1):h.duong([(x+e*3,s*26),(x+e*4,s*13),(x+e*2.6,s*2.5)],'#D9A62E',2,cong=True)
            h.tron(x,s*31,min(7.6,b*.42),'#5B9BD5','#3B6FA0',1)
    return dict(tam=(0,0),tren=(0,-39),duoi=(0,39),phai=(dai/2,0),trai=(-dai/2,0))
@bo
def protein_kenh(h,w=54,mau='#6FBF9B'):
    for s in(-1,1):h.ve(f'M{s*7} -46 Q{s*w/2} -52 {s*w/2} -30 V30 Q{s*w/2} 52 {s*7} 46 Q{s*13} 0 {s*7} -46 Z',mau,'#2F6B50',2)
    return dict(tam=(0,0),tren=(0,-50),duoi=(0,50),phai=(w/2,0),trai=(-w/2,0))
@bo
def te_bao(h,w=420,c=300,loai='dong_vat'):
    if loai=='thuc_vat':h.hop(-w/2,-c/2,w,c,'#BFE3A8','#4E8A3E',3,26);h.hop(-w/2+11,-c/2+11,w-22,c-22,'#F2FAE8','#7DA66B',2.4,20)
    elif loai=='dong_vat':h.tron(0,0,w/2,'#FFF1E3','#C98B5E',3.4,ry=c/2)
    else:raise LoiVe('te_bao: "kieu" là "dong_vat" hoặc "thuc_vat"')
    return dict(tam=(0,0),mang=((w/2-(11 if loai=='thuc_vat' else 0)),0),thanh=(w/2,c*.2),te_bao_chat=(-w*.3,c*.28))
@bo
def nhan_tb(h,r=52):
    h.tron(0,0,r,'#C9B6E8','#6D4FA3',3);h.tron(0,0,r-5.5,None,'#6D4FA3',1.6,tinh=False);h.tron(r*.2,-r*.12,r*.3,'#8E6BC4',None,0)
    return dict(tam=(0,0),hach_nhan=(r*.2,-r*.12),mang_nhan=(r*math.cos(.7),-r*math.sin(.7)),phai=(r,0),trai=(-r,0),tren=(0,-r),duoi=(0,r))
@bo
def ti_the(h,w=92,c=46):
    h.tron(0,0,w/2,'#F6B79B','#B4553A',2.6,ry=c/2);a,b=w/2-7,c/2-6;n=6;d='';y=lambda x:b*math.sqrt(max(0,1-(x/a)**2))
    X=[(-a,0)]
    for i in range(n):x=-a*.78+1.56*a*i/(n-1);s=-1 if i%2 else 1;X+=[(x-3,s*y(x)*.95),(x-3,-s*y(x)*.35),(x+3,-s*y(x)*.35),(x+3,s*y(x)*.95)]
    h.duong(X+[(a,0)],'#B4553A',2,cong=True);return dict(tam=(0,0),tren=(0,-c/2),duoi=(0,c/2),phai=(w/2,0),trai=(-w/2,0))
@bo
def luc_lap(h,w=96,c=54):
    h.tron(0,0,w/2,'#A8D98A','#3E7D32',2.6,ry=c/2);h.tron(0,0,w/2-5,None,'#3E7D32',1.4,ry=c/2-5,tinh=False)
    for i,n in((-1,3),(0,4),(1,3)):
        for j in range(n):h.hop(i*w*.27-10,-n*3.6+j*7.2,20,5.6,'#5FA84A','#2F6B25',1,2.5)
    return dict(tam=(0,0),grana=(0,0),tren=(0,-c/2),duoi=(0,c/2),phai=(w/2,0),trai=(-w/2,0))
@bo
def khong_bao(h,w=170,c=110):h.ve(f'M{-w/2} 0 C{-w/2} {-c*.7} {w*.1} {-c*.55} {w*.3} {-c*.42} C{w*.6} {-c*.25} {w*.52} {c*.5} {w*.15} {c*.48} C{-w*.3} {c*.55} {-w/2} {c*.4} {-w/2} 0 Z','#BFE1F5','#4E8DB5',2.4);return dict(tam=(0,0),phai=(w*.48,0),trai=(-w/2,0),tren=(0,-c*.52),duoi=(0,c*.5))
@bo
def golgi(h,w=84):
    for i in range(4):q=w/2-i*5;y=i*11-16;h.duong([(-q,y),(-q*.5,y+7),(q*.5,y+7),(q,y)],'#D98A2B',6.5,cong=True,tinh=False)
    for x,y in((-w/2-9,6),(w/2+9,4),(w/2+4,22)):h.tron(x,y,5,'#F2B45F','#B06A17',1.4)
    h.net_.append(((-w/2,-16),(w/2,-16)));return dict(tam=(0,0),phai=(w/2,-14),trai=(-w/2,-14),duoi=(0,26),tren=(0,-14))
@bo
def nst(h,kep=True,mau='#3B6FC4',c=70,mau2=None):
    """nhiễm sắc thể: kép (hai chromatid dính ở tâm động) hoặc đơn"""
    b=c/2;m2=mau2 or mau;d=max(7,c*.15)
    if kep:
        for s,m in((-1,mau),(1,m2)):h.duong([(s*c*.24,-b),(s*c*.075,-b*.18),(s*c*.075,b*.18),(s*c*.24,b)],m,d,cong=True,tinh=False)
        h.tron(0,0,d*.62,'#F2C94C','#8A6A10',1.4)
    else:h.duong([(0,-b),(0,b)],mau,d,tinh=False);h.tron(0,0,d*.62,'#F2C94C','#8A6A10',1.4)
    h.net_.append(((0,-b),(0,b)));return dict(tam=(0,0),tam_dong=(0,0),chromatid=((c*.17 if kep else 0),-b*.62),tren=(0,-b),duoi=(0,b))
# ---- địa lí. Không có bản đồ: ranh giới, lãnh thổ phải lấy từ nguồn chính thức
@bo
def trai_dat(h,r=150,truc=False,vi_tuyen=True):
    """hình tròn đơn giản, không vẽ lục địa. Mốc vĩ tuyến: vi0, vi30B, vi30N, vi60B,..."""
    h.tron(0,0,r,'#DCEFFB','#4E8DB5',2.6);o=dict(tam=(0,0),bac=(0,-r),nam=(0,r))
    for v in(0,30,60):
        for s,t in((-1,'B'),(1,'N')):
            y=s*r*math.sin(math.radians(v));x=r*math.cos(math.radians(v));o[f'vi{v}'+(t if v else '')]=(x,y);o[f'trai{v}'+(t if v else '')]=(-x,y)
            if vi_tuyen and (v or s==1):h.duong([(-x,y),(x,y)],'#4E8DB5',2.4 if v==0 else 1.5,dut=None if v==0 else True)
    if truc:h.duong([(0,-r-24),(0,r+24)],DEN,2,dut=True)
    return o
@bo
def dam_may(h,w=120,mau='#E6EEF5'):h.ve(f'M{-w*.38} 0 A{w*.15} {w*.15} 0 0 1 {-w*.34} {-w*.27} A{w*.2} {w*.2} 0 0 1 {w*.03} {-w*.38} A{w*.17} {w*.17} 0 0 1 {w*.33} {-w*.26} A{w*.14} {w*.14} 0 0 1 {w*.36} 0 Z',mau,'#7A94AB',2.2);return dict(tam=(0,-w*.17),duoi=(0,0),phai=(w*.46,-w*.13),trai=(-w*.46,-w*.13),tren=(0,-w*.4))
@bo
def mua(h,w=90,c=70,hang=5):
    for i in range(hang):x=-w/2+w*i/(hang-1);h.duong([(x+6,0),(x-6,c)],'#3B8FC9',2.6,dut='12 9',tinh=False)
    return dict(tren=(0,0),duoi=(0,c),phai=(w/2+4,c/2),trai=(-w/2-4,c/2))
@bo
def mat_troi(h,r=30):
    for i in range(12):g=i*math.pi/6;h.duong([((r+7)*math.cos(g),(r+7)*math.sin(g)),((r+18)*math.cos(g),(r+18)*math.sin(g))],'#E8A317',3)
    h.tron(0,0,r,'#FFD54D','#E8A317',2.4);return dict(tam=(0,0),duoi=(0,r+18),phai=(r+18,0),trai=(-r-18,0))
@bo
def cay(h,c=80):h.hop(-c*.06,-c*.36,c*.12,c*.36,'#8D6239','#5C3F22',1.4);h.ve(f'M0 {-c} C{c*.34} {-c} {c*.4} {-c*.62} {c*.24} {-c*.45} C{c*.12} {-c*.26} {-c*.12} {-c*.26} {-c*.24} {-c*.45} C{-c*.4} {-c*.62} {-c*.34} {-c} 0 {-c} Z','#7CC576','#3E7D32',2);return dict(tan=(0,-c*.65),goc=(0,0),dinh=(0,-c))
def them(h,V):
    """vẽ lần lượt danh sách vật. Vật sau nằm trên vật trước, chữ luôn trên cùng"""
    if not isinstance(V,list):raise LoiVe('danh sách vật phải là [ {...}, {...} ]')
    mui=set()
    for i,o in enumerate(V,1):
        if not isinstance(o,dict) or 'loai' not in o:raise LoiVe(f'vật {i}: cần có "loai"')
        q=dict(o);t=q.pop('loai');ten=q.pop('ten',None)
        try:
            if t in BP:
                x,y=h.P(q.pop('tai',[0,0]));g=q.pop('quay',0);ti=q.pop('phong',1)
                if 'kieu' in q:q['loai']=q.pop('kieu')
                with h.dat(x,y,g,ti):
                    M=BP[t](h,**q)
                    for a,p in M.items():
                        if ten:h.moc[f'{ten}.{a}']=h.d(*p)
            elif t=='duong':
                X=[h.P(p) for p in q.pop('diem')];m=q.pop('mui',None);d=q.get('dut');q.setdefault('mau',h.nhan_manh if m else DEN);q.setdefault('day',2.6);h.duong(X,mui=m,**q)
                if m:mui.add(bool(d))
            elif t=='luc':
                p=h.P(q.pop('tai'));T=[0,0];ti=q.pop('ti_le',1);D=q.pop('ds');mau=q.pop('mau',h.nhan_manh)
                for s,g,d,*r in D:         # nhãn, hướng (độ, 0 là sang phải, 90 là lên), độ lớn
                    r=r[0] if r else {};a=math.radians(g);e=(p[0]+math.cos(a)*d*ti,p[1]-math.sin(a)*d*ti);h.duong([p,e],r.get('mau') or mau,3.4,mui='cuoi');T[0]+=d*math.cos(a);T[1]+=d*math.sin(a);z=r.get('lech') or [math.cos(a)*18+(14 if abs(math.cos(a))<.5 else 0),-math.sin(a)*14];c_='trai' if z[0]>4 else 'phai' if z[0]<-4 else 'giua';h.chu_tranh(*e,s,[(z[0],z[1],c_)]+([] if r.get('lech') else [(z[0],z[1]-14,c_),(z[0],z[1]-26,c_),(z[0],z[1]+18,c_),(-z[0],z[1],{'trai':'phai','phai':'trai'}.get(c_,c_)),(0,-24,'giua'),(0,26,'giua')]));h.moc[tron(s)]=e
                h.tron(*p,3.6,DEN,DEN,1);mui.add(False)
                if q.pop('can_bang',False) and math.hypot(*T)>.03*max(r[2] for r in D):h.loi.append(f'vật {i}: ghi cân bằng nhưng tổng các lực là {vn(math.hypot(*T),2)}, không bằng 0')
            elif t=='lo_xo':
                a,b=h.P(q.pop('tu')),h.P(q.pop('den'));n=q.pop('vong',10);r=q.pop('ban_kinh',13);L=math.dist(a,b);u=((b[0]-a[0])/L,(b[1]-a[1])/L);dau=min(12,L*.1);k=lambda s,v:(a[0]+u[0]*s-u[1]*v,a[1]+u[1]*s+u[0]*v)
                h.duong([a,k(dau,0)]+[k(dau+(L-2*dau)*(j+.5)/(2*n),r*(1 if j%2 else -1)) for j in range(2*n)]+[k(L-dau,0),b],q.pop('mau','#46515E'),q.pop('day',2.6))
            elif t=='nhan':h.chu(*h.P(q.pop('tai')),q.pop('chu'),**{**({'canh':'giua'}),**q})
            elif t=='khung':h.nhan(*h.P(q.pop('tai')),q.pop('chu'),**q)
            elif t=='chi':                 # đường chỉ từ nhãn tới đúng bộ phận
                a,b=h.P(q.pop('nhan_tai')),h.P(q.pop('toi'));s=q.pop('chu');rg=q.pop('rong',None);w,c=h.kich(s,rong=rg);ngang=abs(b[0]-a[0])>=abs(b[1]-a[1])*.6
                if ngang:sg=1 if b[0]>a[0] else -1;h.duong([(a[0]+sg*6,a[1]),b],DEN,1.7);h.chu(a[0],a[1],s,canh='phai' if sg>0 else 'trai',rong=rg)
                else:sg=1 if b[1]>a[1] else -1;h.duong([(a[0],a[1]+sg*(c/2+3)),b],DEN,1.7);h.chu(a[0],a[1],s,rong=rg)
                h.tron(*b,3.2,DEN,'#FFFFFF',1)
            elif t=='tron':h.tron(*h.P(q.pop('tai')),q.pop('r'),**q)
            elif t=='hop':x,y=h.P(q.pop('tai'));h.hop(x,y,q.pop('w'),q.pop('c'),**q)
            elif t=='cung':
                x,y=h.P(q.pop('tai'));r,a,b=q.pop('r'),-q.pop('tu'),-q.pop('den');n=max(8,int(abs(b-a)/5));s=q.pop('chu',None);q.setdefault('mau',DEN);m=q.pop('mui',None);h.duong([(x+r*math.cos(math.radians(a+(b-a)*j/n)),y+r*math.sin(math.radians(a+(b-a)*j/n))) for j in range(n+1)],cong=True,mui=m,**q)
                if s:g=math.radians((a+b)/2);h.chu(x+(r+16)*math.cos(g),y+(r+16)*math.sin(g),s)
            elif t=='path':h.ve(q.pop('d'),**q)
            elif t=='moc':h.moc[ten]=h.P(q.pop('tai'))
            else:raise LoiVe(f'không có loại "{t}". Hình cơ bản: duong, luc, lo_xo, nhan, khung, chi, tron, hop, cung, path, moc. Bộ phận: {", ".join(BP)}')
        except LoiVe as e:raise LoiVe(f'vật {i} ({t}): {e}')
        except KeyError as e:raise LoiVe(f'vật {i} ({t}): thiếu {e}')
        except TypeError as e:raise LoiVe(f'vật {i} ({t}): sai hoặc thừa trường ({str(e).split(")")[-1].strip() or e})')
    if len(mui)>1:h.nhac.append('hình có cả mũi tên nét liền và nét đứt. Nếu hai loại không mang nghĩa khác nhau thì đổi về một loại')
@kieu
def tu_do(h,k):
    if not k.get('vat'):raise LoiVe('tu_do cần "vat"')
    them(h,k['vat'])
