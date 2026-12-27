"""Công thức viết giữa hai dấu $ trong chữ của bài: phân số, căn, vectơ, mũ, chỉ số.
Storyline không có công thức nhiều tầng trong hộp chữ, nên mỗi công thức được ghép từ hộp chữ nhỏ và nét kẻ, rồi gộp chung một nhóm với khung của nó.
Ký pháp (giống bo_sua): {tử|mẫu}  √{...}  √[3]{...}  x^{2}  v_{0}  vec{F}  bar{v}  hat{ABC}  "m/s" là chữ đứng. Muốn viết dấu $ thường thì gõ \\$."""
import os,re,sys,html
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'bo_sua','scripts'))
import lib
from lib import *
import bo_cuc
from bo_cuc import BoDan,Nut,phan_tich,LoiKyPhap
MAU_CT=re.compile(r'(?<!\\)\$([^$]*)(?<!\\)\$')
def co(p):
    """đoạn (chuỗi, ('*',chuỗi) hoặc danh sách) có công thức không"""
    if isinstance(p,list):return any(co(x) for x in p)
    p=p[1] if isinstance(p,tuple) else p
    return isinstance(p,str) and bool(MAU_CT.search(p))
def phang(p):
    """đoạn chữ thay công thức bằng chữ thường, để ước độ dài và để đọc: {a|b} thành a/b"""
    if isinstance(p,list):return [phang(x) for x in p]
    if isinstance(p,tuple):return (p[0],phang(p[1]))
    if not isinstance(p,str):return p
    def f(m):
        def day(D):return ''.join(x[1] if x[0] in('chu','dung') else day(x[1])+'/'+day(x[2]) if x[0]=='ps' else '√'+day(x[2]) if x[0]=='can' else day(x[1]) for x in D)
        try:return re.sub(r'([_^~*])',r'\\\1',day(phan_tich(m[1])))
        except (LoiKyPhap,ValueError):return m[1]
    return MAU_CT.sub(f,p).replace('\\$','$')
def loi(x):
    """câu báo lỗi nếu công thức viết sai, không thì None"""
    if isinstance(x,(list,tuple)):return next((k for y in x for k in[loi(y)] if k),None)
    if not isinstance(x,str):return None
    if len(re.findall(r'(?<!\\)\$',x))%2:return f'dấu $ bị lẻ trong "{x[:60]}". Công thức nằm giữa hai dấu $; muốn hiện dấu $ thì viết \\$ (trong JSON là hai dấu gạch chéo)'
    for m in MAU_CT.finditer(x):
        if not m[1].strip():return f'công thức trống trong "{x[:60]}"'
        if 'cung{' in m[1]:return f'công thức "{m[1]}": chưa vẽ được dấu cung, dùng ảnh'
        try:phan_tich(m[1])
        except (LoiKyPhap,ValueError,IndexError) as e:return f'công thức "{m[1]}": {e}'
    return None
HEP='\u200a';CHI_SO_DUOI='₀₁₂₃₄₅₆₇₈₉'
class Chu:
    """số đo của một font. Cambria Math đo bằng CongThuc (Caladea đã nới cho đúng bề rộng Cambria Math, xem font/tao_cong_thuc.py), chữ Hi Lạp và chữ có dấu không có thì đo bằng Liberation Serif."""
    def __init__(f,ten,dam):
        f.ten,f.dam=ten,dam;d='Bold' if dam else 'Regular'
        f.tep=[FD+f'CongThuc-{d}.ttf',FD+f'LiberationSerif-{d}.ttf'] if ten=='Cambria Math' else [FILES.get((ten,1 if dam else 0)) or FILES[ten,1]]
        f.pil_=[ImageFont.truetype(p,1000) for p in f.tep];f.co_=[set(bo_cuc.TTFont(p).getBestCmap()) for p in f.tep];f.cmap=set().union(*f.co_)
        h=bo_cuc.TTFont(f.tep[0])['hhea'];u=bo_cuc.TTFont(f.tep[0])['head'].unitsPerEm;f.cao=1.17 if ten=='Cambria Math' else natural(ten);f.tam=(h.ascent+h.descent)/u/2
    def _f(f,c):return next((p for p,m in zip(f.pil_,f.co_) if ord(c) in m),f.pil_[0])
    def rong(f,s,pt):
        w=0
        for m in re.finditer(r'.',s or '',re.S):w+=max(f._f(m[0]).getlength(m[0]),390 if f.ten=='Cambria Math' and m[0] in CHI_SO_DUOI else 0)
        return w/1000*pt*PX
    def muc_in(f,s,pt):
        B=[f._f(c).getbbox(c,anchor='ls') for c in s if not c.isspace()] or [(0,0,0,0)];return min(b[1] for b in B)/1000*pt*PX,max(b[3] for b in B)/1000*pt*PX
    def cao_dong(f,pt):return f.cao*pt*PX
    def thieu(f,s):return [c for c in s if not c.isspace() and ord(c) not in f.cmap]
_f={}
def chu(ten,dam):
    if (ten,dam) not in _f:_f[ten,dam]=Chu(ten,dam)
    return _f[ten,dam]
def rong_dong(b):
    """bề rộng một đoạn khi nằm trên một dòng; None nếu có font không đo được"""
    w=0
    for q in b.iter('Span'):
        y=q.find('Style');t=(q.get('Text') or '').strip('\r\n')
        if y is None or not t:continue
        f=y.get('FontFamily') or 'Arial';pt=float(y.get('FontSize') or 12)/K*(SUB if y.get('Elevation') not in(None,'Normal') else 1);dam=y.get('FontIsBold')=='True'
        if f=='Cambria Math':w+=chu(f,dam).rong(t,pt)
        elif (f,0) in FILES or (f,1) in FILES:w+=width(t,f,dam,y.get('FontIsItalic')=='True',pt*PX)
        else:return None
        w+=len(t)*float(y.get('Spacing') or 0)/K*PX
    return w
class Dan(BoDan):
    """như BoDan nhưng dấu căn, mũi tên vectơ và dấu góc vẽ bằng nét kẻ, để không phụ thuộc font trên máy mở bài"""
    def net(s,x1,y1,x2,y2,day,mui=False):return dict(the='net',l=x1,t=y1,r=x2,b=y2,day=day,mui=mui,nen=s.mau)
    def can(s,bac,trong,pt,sau):
        px=pt*PX;a=s.hang(trong,pt,sau);day=max(1.5,.05*px);tr=a.mu+.2*px;du=a.md+.06*px;w1=.52*px;ps=.55*pt;w0=max(0.,s.f.rong(bac,ps)-.2*px) if bac else 0.
        def ve(x,cy,ra):
            x1=x+w0;dinh=cy-tr;day_=cy+du
            if bac:h=s.f.cao_dong(ps);ra.append(dict(the='textBox',l=x-2,r=x+s.f.rong(bac,ps)+2,t=cy-.02*px-h,b=cy-.02*px,khoi=[[s.doan(bac,ps,False)]]))
            g=day_-min(.42*px,(du+tr)*.42)
            ra+=[s.net(x1+.02*px,g+.07*px,x1+.13*px,g,day),s.net(x1+.13*px,g,x1+.27*px,day_,day*1.5),s.net(x1+.27*px,day_,x1+w1-.06*px,dinh,day),s.thanh(x1+w1-.06*px-day/2,dinh-day/2,x1+w1+a.w+.08*px,dinh+day/2)];a.ve(x1+w1+.02*px,cy,ra)
        return Nut(w0+w1+a.w+.14*px,max(a.u,tr+day),max(a.d,du),tr+day,du,ve)
    def gon(s,tren,duoi):
        """mũ viết bằng kí tự ² sát chữ nghiêng thì đè lên nhau, chêm một khoảng hẹp"""
        q=super().gon(tren,duoi);return HEP+q if q and tren and ord(HEP) in s.f.cmap else q
    def tren_dau(s,loai,trong,pt,sau):
        if loai=='bar':return super().tren_dau(loai,trong,pt,sau)
        px=pt*PX;a=s.hang(trong,pt,sau);day=max(1.3,.045*px);w=max(a.w,.62*px);h=.2*px if loai=='vec' else .22*px
        def ve(x,cy,ra):
            y=cy-a.mu-.08*px;a.ve(x+(w-a.w)/2,cy,ra)
            if loai=='vec':ra.append(s.net(x+.04*px,y-h/2,x+w-.02*px,y-h/2,day,True))
            else:m=x+w/2;v=min(w/2,.9*px);ra+=[s.net(m-v,y,m,y-h,day),s.net(m,y-h,m+v,y,day)]
        mu=a.mu+.08*px+h;return Nut(w,max(a.u,mu),a.d,mu,a.md,ve)
def _hop(s,l,t,r,b,spans,mau,align='Center'):
    """hộp chữ một dòng. spans: [(chữ, font, cỡ pt, đậm, nghiêng, mức, màu nhấn)]"""
    e=reid(copy.deepcopy(s.KH['textBox']));d=etree.fromstring(doc(['x'],fam=spans[0][1],pt=spans[0][2],color=mau,align=align,ls=20));B=next(d.iter('Block'));g=next(d.iter('Span'));B.remove(g)
    for t_,f,pt,dam,ng,el,nh in spans:
        q=copy.deepcopy(g);q.set('Text',t_);z=q.find('Style')
        for k,v in dict(FontFamily=f,FontSize=f'{pt*K:.6f}',FontIsBold=str(bool(dam)),FontIsItalic=str(bool(ng)),Elevation=el,ForegroundColor=NHAN if nh else mau,LinkColor=NHAN if nh else mau).items():
            if k in z.attrib:z.set(k,v)
        B.append(q)
    if align=='Center':du=max(4,.05*(r-l));l-=du;r+=du          # chừa thêm hai bên: Storyline đo rộng hơn chút là tự ngắt dòng. Hộp trong suốt, chữ canh giữa nên không xê dịch
    setloc(e,l,t,r,b);settext(e,etree.tostring(d,encoding='unicode'));e.set('vertAlign','m');q=e.find('bounds');q.set('r',fmt(r-l));q.set('b',fmt(b-t));e.set('name','Text');return e
def ve_manh(s,M,mau):
    """mảnh công thức thành vật của slide"""
    o=[]
    for m in M:
        l,t,r,b=(m[k] for k in 'ltrb')
        if m['the']=='textBox':o.append(_hop(s,l,t,r,b,[(x['chu'],x['font'],x['pt'],x['dam'],x['nghieng'],'Normal',False) for x in m['khoi'][0]],mau))
        elif m['the']=='rect':o.append(s.net_ke(l,t,r,b,mau))
        else:o.append(s.net_cheo(l,t,r,b,m['day'],mau,m['mui']))
    return o
class Dong:pass
def dan(s,P,w,fam,pt,mau='dk1,00',b=False,i=False,align='Left',ls=20,cho=(),gian=0):
    """dàn các đoạn P trong bề rộng w. Trả về (chiều cao, hàm vẽ(l,t) trả danh sách vật, [câu báo]).
    cho: [(rộng, cao)] của các ô trống, chỗ đặt ô thứ k là kí tự U+E200+k trong chữ; sau khi vẽ, ve.vi_tri[k] là khung của ô. gian: hở giữa các đoạn."""
    ct=s.M.get('cong_thuc') or fam;nen=chu(fam,False);bao=[];H=0;VIEC=[];px=pt*PX
    for p in P:
        gach=isinstance(p,tuple) and p[0]=='*';p=p[1] if isinstance(p,tuple) else p;th=36. if gach else 0.
        if VIEC:H+=gian
        if not MAU_CT.search(p) and not re.search('[\ue200-\ue2ff]',p):                                  # đoạn chỉ có chữ thì để Storyline tự xuống dòng
            d=doc([('*',p) if gach else p],fam=fam,pt=pt,color=mau,b=b,i=i,align=align,ls=ls);h,L=layout(d,w)
            VIEC.append((H,h,('chu',d)));H+=h;continue
        C=[];q=MAU_CT.sub(lambda m:C.append(m[1]) or chr(0xE100+len(C)-1),p).replace('\\$','$');U=[[]];SP=[]
        for t,bb,ii,el,nh in runs(q,b,i):                          # tách thành cụm không ngắt được, ngăn nhau bởi dấu cách
            for x in re.findall(r'[\ue100-\ue2ff]| +|[^ \ue100-\ue2ff]+',t):
                if x[0]==' ':U.append([]);SP.append(width(' ',fam,bb,ii,px));continue
                if '\ue100'<=x[0]<='\ue1ff':
                    n=Dan(chu(ct,bool(bb)),mau).hang(phan_tich(C[ord(x[0])-0xE100]),pt);U[-1].append(('ct',n,n.w+4))
                elif '\ue200'<=x[0]<='\ue2ff':k_=ord(x[0])-0xE200;U[-1].append(('cho',k_,cho[k_][0]+8))
                else:U[-1].append(('chu',(x,fam,pt,bb,ii,el,nh),width(x,fam,bb,ii,px*(SUB if el!='Normal' else 1))))
        D=[[]];x=0;W=w-th
        for k,u in enumerate(U):
            wu=sum(z[2] for z in u);cach=SP[k-1] if k else 0
            if not u:continue
            if wu>W+.5:bao.append((f'CÔNG THỨC DÀI HƠN KHUNG {wu:.0f} > {W:.0f}',p[:60]))
            if D[-1] and x+cach+wu>W:D.append([]);x=0
            if D[-1]:D[-1].append(('cach',cach,cach));x+=cach
            D[-1]+=u;x+=wu
        tam_ct=chu(ct,False).tam;lech=(tam_ct-nen.tam)*px;cd=nen.cao_dong(pt)          # hai font khác nhau vẫn cùng đường gốc
        for n,dg in enumerate(D):
            u=max([cd/2-lech]+[z[1].u+1 for z in dg if z[0]=='ct']+[cho[z[1]][1]/2+2 for z in dg if z[0]=='cho']);dd=max([cd/2+lech]+[z[1].d+1 for z in dg if z[0]=='ct']+[cho[z[1]][1]/2+2 for z in dg if z[0]=='cho'])
            VIEC.append((H,u+dd,('dong',dg,u,th,gach and n==0,lech,cd)));H+=u+dd
    def ve(l,t):
        o=[]
        for y,h,v in VIEC:
            if v[0]=='chu':e=reid(copy.deepcopy(s.KH['textBox']));setloc(e,l,t+y,l+w,t+y+h+1);settext(e,v[1]);z=e.find('bounds');z.set('r',fmt(w));z.set('b',fmt(h+1));e.set('name','Text');o.append(e);continue
            _,dg,u,th,gach,lech,cd=v;tw=sum(z[2] for z in dg);x=l+th+{'Center':(w-th-tw)/2,'Right':w-th-tw}.get(align,0);cy=t+y+u;yc=cy+lech
            if gach:o.append(_hop(s,l+12,yc-cd/2,l+30,yc+cd/2,[('•','Arial',pt,False,False,'Normal',False)],mau))
            cum=[];x0=x
            def xa(x1):
                if cum and any(c[0].strip() for c in cum):
                    tr=cum[0][0][:len(cum[0][0])-len(cum[0][0].lstrip())];lt=width(tr,fam,b,i,px);cum[0]=(cum[0][0].lstrip(),*cum[0][1:]);ho=max(3,.012*(x1-x0))
                    o.append(_hop(s,x0+lt-ho,yc-cd/2,x1+ho,yc+cd/2,[c for c in cum if c[0]],mau))
                cum.clear()
            for z in dg:
                if z[0]=='cho':xa(x);ve.vi_tri[z[1]]=(x+4,yc-cho[z[1]][1]/2,x+4+cho[z[1]][0],yc+cho[z[1]][1]/2);x+=z[2];x0=x
                elif z[0]=='ct':
                    if cum and not cum[-1][0].strip():x1=x-(width(cum.pop()[0],fam,b,i,px));xa(x1)
                    else:xa(x)
                    M=[];z[1].ve(x+2,cy,M);o+=ve_manh(s,M,mau);x+=z[2];x0=x
                elif z[0]=='cach':
                    cum.append((' ',fam,pt,b,i,'Normal',False));x+=z[2]
                else:
                    if cum and cum[-1][1:]==z[1][1:]:cum[-1]=(cum[-1][0]+z[1][0],*cum[-1][1:])
                    else:cum.append(z[1])
                    x+=z[2]
            xa(x)
        return o
    ve.vi_tri={};return H,ve,bao
