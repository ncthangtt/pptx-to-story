"""Nét, hình, chữ dùng chung cho phần vẽ hình bằng code. Toạ độ tính bằng px của slide, trục y hướng xuống.
Mọi nét và mọi chữ đều được ghi lại vị trí, nên máy kiểm được chữ đè chữ và nét cắt qua chữ."""
import os,re,math,html,pathlib,unicodedata
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
from PIL import ImageFont
from lib import FILES,PX
from cong_thuc import FD
from cong_thuc import MAU_CT
class LoiVe(Exception):pass
DEN='#1F2933';MUC='#000000'   # nét, chữ
_f={};_m={}
def _font(p):
    if p not in _f:_f[p]=ImageFont.truetype(p,1000);_m[p]=set(TTFont(p).getBestCmap())
    return _f[p]
def so(x):return f'{x:.2f}'.rstrip('0').rstrip('.')
def vn(x,le=None):
    """số viết kiểu Việt Nam: 1 234,5"""
    s=f'{x:.{le}f}' if le is not None else f'{x:.6g}'
    if 'e' in s:s=f'{x:f}'.rstrip('0').rstrip('.')
    n,_,l=s.partition('.');am=n.startswith('-');n=n.lstrip('-');n=re.sub(r'(?<=\d)(?=(\d{3})+$)','\u00a0',n) if len(n)>4 else n
    return ('−' if am and float(s) else '')+n+(','+l if l else '')
def sang(m):
    r,g,b=(int(m.lstrip('#')[k:k+2],16)/255 for k in(0,2,4));f=lambda c:c/12.92 if c<=.03928 else((c+.055)/1.055)**2.4
    return .2126*f(r)+.7152*f(g)+.0722*f(b)
def tuong_phan(a,b):x,y=sorted((sang(a),sang(b)));return (y+.05)/(x+.05)
def tach(s):
    """chữ có định dạng -> [(chữ, đậm, nghiêng, mức, vectơ)]. Cùng cách gõ với ke_hoach.json: **đậm**, H_2_O, 10^3^; thêm *nghiêng* và vec{F}"""
    if MAU_CT.search(s):raise LoiVe(f'"{s[:50]}": trong hình không dùng $...$. Viết H_2_O, 10^3^, *v*, vec{{F}}')
    o=[];dam=ng=False;muc=0;i=0;b='';s=unicodedata.normalize('NFC',s)
    def dua():
        nonlocal b
        if b:o.append((b,dam,ng,muc,False));b=''
    while i<len(s):
        c=s[i]
        if c=='\\' and i+1<len(s) and s[i+1] in '*_^\\':b+=s[i+1];i+=2;continue
        if s.startswith('vec{',i):
            j=s.find('}',i)
            if j<0:raise LoiVe(f'"{s}": vec{{ chưa đóng')
            dua();w=s[i+4:j];m=re.match(r'([^_]+)(?:_([^_]+)_?)?$',w)
            if not m:raise LoiVe(f'"{s}": vec{{...}} chỉ nhận một chữ và một chỉ số dưới')
            o.append((m[1],dam,ng,0,True));o+=[(m[2],dam,ng,-1,False)] if m[2] else [];i=j+1;continue
        if s.startswith('**',i):dua();dam=not dam;i+=2;continue
        if c=='*':dua();ng=not ng;i+=1;continue
        if c in '_^':
            dua();x=-1 if c=='_' else 1
            if muc not in(0,x):raise LoiVe(f'"{s}": dấu _ và ^ lồng nhau')
            muc=0 if muc==x else x;i+=1;continue
        b+=c;i+=1
    dua()
    if dam or ng or muc:raise LoiVe(f'"{s}": dấu *, _ hoặc ^ mở mà chưa đóng. Muốn hiện chính dấu đó thì gõ thêm \\ phía trước')
    return o
_DV=r'\b(?:sin|cos|tan|cot|log|ln|max|min|km|cm|mm|nm|dm|kg|mg|mA|mV|kV|kW|kPa|Pa|Hz|kHz|MHz|rad|mol|ml|kJ|eV|Wb|lx|dp)\b'
def ki_hieu(s):
    """chuỗi chỉ gồm kí hiệu đại lượng, số, đơn vị: v, t_A_, Δv, v (m/s), a = 2. Môn có font công thức thì in bằng font đó"""
    s=re.sub(r'vec\{([^}_^]*)[^}]*\}',r' \1 ',s);s=re.sub(_DV,'',re.sub(r'[_^]([^_^]*)[_^]',r' ',s.replace('*','').replace('vec{',' ').replace('}',' ')));return bool(s.strip()) and not re.search(r'[^\W\d_]{2,}',re.sub('Δ',' ',s))
def tron(s):return ''.join(x[0] for x in tach(s))
class Hinh:
    def __init__(h,M):
        h.M=M;h.font,h.pt=M['chu'];h.co=h.pt*PX;h.vat=[];h.chu_=[];h.nhan_=[];h.net_=[];h.T=(1,0,0,1,0,0);h.B=[1e9,1e9,-1e9,-1e9];h.moc={};h.loi=[];h.nhac=[];h.ff={};h.grad={};h.ct=M.get('cong_thuc')=='Cambria Math';h.kh=False
        g=lambda k,d:'#'+M[k].lstrip('#') if re.fullmatch(r'#?[0-9A-Fa-f]{6}',M.get(k) or '') else d
        h.dam=g('nhan','#2468C8');h.vien=g('vien','#A9C9F2');h.nhat=g('nhat','#DCEBFF');h.nhan_manh=g('nhan_manh','#C62828')
    # ---- vị trí
    def d(h,x,y):a,b,c,d,e,f=h.T;return a*x+c*y+e,b*x+d*y+f
    def dat(h,x=0,y=0,quay=0,ti=1,lat=False):
        """hệ toạ độ con: gốc tại (x,y), quay theo chiều kim đồng hồ, phóng ti lần. Dùng: with h.dat(...)"""
        class D:
            def __enter__(q):
                q.cu=h.T;a,b,c,d,e,f=h.T;X,Y=h.d(x,y);g=math.radians(quay);p,s,r,t=ti*math.cos(g)*(-1 if lat else 1),ti*math.sin(g)*(-1 if lat else 1),-ti*math.sin(g),ti*math.cos(g);h.T=(a*p+c*s,b*p+d*s,a*r+c*t,b*r+d*t,X,Y)
            def __exit__(q,*_):h.T=q.cu
        return D()
    def P(h,p):
        """điểm: [x, y], "tên mốc", hoặc ["tên mốc", dx, dy]"""
        if isinstance(p,str):p=[p,0,0]
        if isinstance(p,(list,tuple)) and p and isinstance(p[0],str):
            if p[0] not in h.moc:raise LoiVe(f'không có mốc "{p[0]}". Các mốc: {", ".join(sorted(h.moc)) or "chưa có"}')
            return h.moc[p[0]][0]+(p[1] if len(p)>1 else 0),h.moc[p[0]][1]+(p[2] if len(p)>2 else 0)
        try:x,y=p;return float(x),float(y)
        except Exception:raise LoiVe(f'điểm {p} phải là [x, y], "tên mốc" hoặc ["tên mốc", dx, dy]')
    def _no(h,X,le=0):
        for x,y in X:h.B=[min(h.B[0],x-le),min(h.B[1],y-le),max(h.B[2],x+le),max(h.B[3],y+le)]
    # ---- nét và mảng
    def ve(h,d,nen=None,vien=DEN,day=2,dut=None,tinh=True,mo=None):
        """d: chuỗi path của SVG. tinh=False: nét trang trí, không tính là cắt chữ"""
        q=RecordingPen()
        try:parse_path(d,q)
        except Exception as e:raise LoiVe(f'path "{d[:40]}" sai: {e}')
        o=[];D=[];cu=(0,0);dau=(0,0)
        for op,a in q.value:
            a=[h.d(*p) for p in a if p]
            if op=='moveTo':D.append([a[0]]);cu=dau=a[0];o.append('M'+' '.join(so(v) for v in a[0]))
            elif op=='lineTo':D[-1].append(a[0]);cu=a[0];o.append('L'+' '.join(so(v) for v in a[0]))
            elif op in('curveTo','qCurveTo'):
                if op=='qCurveTo':
                    if len(a)!=2:raise LoiVe('path có đường cong bậc hai nhiều đoạn, chưa đọc được')
                    a=[tuple(cu[k]+2/3*(a[0][k]-cu[k]) for k in(0,1)),tuple(a[1][k]+2/3*(a[0][k]-a[1][k]) for k in(0,1)),a[1]]
                for t in(k/14 for k in range(1,15)):D[-1].append(tuple((1-t)**3*cu[k]+3*t*(1-t)**2*a[0][k]+3*t*t*(1-t)*a[1][k]+t**3*a[2][k] for k in(0,1)))
                o.append('C'+' '.join(so(v) for p in a for v in p));cu=a[2]
            elif op=='closePath':D[-1].append(dau);o.append('Z')
        for X in D:
            h._no(X,day/2 if vien else 0)
            if vien and tinh:h.net_+=list(zip(X,X[1:]))
        h.vat.append(f'<path d="{"".join(o)}" fill="{nen or "none"}" stroke="{vien or "none"}" stroke-width="{so(day)}" stroke-linejoin="round" stroke-linecap="{"butt" if dut else "round"}"'+(f' stroke-dasharray="{dut if isinstance(dut,str) else f"{so(day*3.2)} {so(day*2.6)}"}"' if dut else '')+(f' opacity="{mo}"' if mo else '')+'/>')
        return D
    def duong(h,X,mau=DEN,day=2,dut=None,kin=False,nen=None,cong=False,mui=None,tinh=True):
        """đường qua các điểm X. mui: 'cuoi', 'dau', 'hai'"""
        X=[tuple(p) for p in X]
        if len(X)<2:raise LoiVe('đường cần ít nhất hai điểm')
        dai=max(9,day*4.6);Y=X[:]
        if mui in('cuoi','hai'):Y[-1]=_lui(X[-1],X[-2],dai*.8)
        if mui in('dau','hai'):Y[0]=_lui(X[0],X[1],dai*.8)
        d='M'+' '.join(map(repr,Y[0]))
        if cong and len(Y)>2:
            Z=[Y[-1]]+Y+[Y[0]] if kin else [Y[0]]+Y+[Y[-1]]
            if kin:Z.append(Y[1]);Y=Y+[Y[0]]
            for k in range(1,len(Y)):
                a,b,c,e=Z[k-1],Z[k],Z[k+1],Z[k+2];d+=' C'+' '.join(repr(v) for v in(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(e[0]-b[0])/6,c[1]-(e[1]-b[1])/6,c[0],c[1]))
        else:d+=''.join(' L'+' '.join(map(repr,p)) for p in Y[1:])
        h.ve(d+(' Z' if kin else ''),nen,mau,day,dut,tinh)
        for co_,a,b in((mui in('cuoi','hai'),X[-1],X[-2]),(mui in('dau','hai'),X[0],X[1])):
            if co_:h.mui(a,b,dai,mau)
    def mui(h,a,b,dai,mau):
        """đầu mũi tên: đỉnh tại a, đuôi hướng về b"""
        L=math.hypot(a[0]-b[0],a[1]-b[1]) or 1;u,v=(a[0]-b[0])/L,(a[1]-b[1])/L;r=dai*.42
        h.ve('M{} {} L{} {} L{} {} Z'.format(a[0],a[1],a[0]-u*dai-v*r,a[1]-v*dai+u*r,a[0]-u*dai+v*r,a[1]-v*dai-u*r),mau,mau,.6)
    def tron(h,x,y,r,nen=None,vien=DEN,day=2,dut=None,ry=None,tinh=True):
        ry=ry or r;h.ve(f'M{x-r} {y} A{r} {ry} 0 1 1 {x+r} {y} A{r} {ry} 0 1 1 {x-r} {y} Z',nen,vien,day,dut,tinh)
    def hop(h,x,y,w,c,nen=None,vien=DEN,day=2,bo=0,dut=None):
        bo=min(bo,w/2,c/2)
        h.ve(f'M{x+bo} {y} H{x+w-bo} A{bo} {bo} 0 0 1 {x+w} {y+bo} V{y+c-bo} A{bo} {bo} 0 0 1 {x+w-bo} {y+c} H{x+bo} A{bo} {bo} 0 0 1 {x} {y+c-bo} V{y+bo} A{bo} {bo} 0 0 1 {x+bo} {y} Z' if bo else f'M{x} {y} H{x+w} V{y+c} H{x} Z',nen,vien,day,dut)
    def khoi_cau(h,mau):
        """màu chuyển cho quả cầu"""
        k='g'+mau.lstrip('#')
        c=[int(mau.lstrip('#')[i:i+2],16) for i in(0,2,4)];s='#%02X%02X%02X'%tuple(round(v+(255-v)*.62) for v in c);h.grad[k]=f'<radialGradient id="{k}" cx=".36" cy=".32" r=".75"><stop offset="0" stop-color="{s}"/><stop offset=".62" stop-color="{mau}"/><stop offset="1" stop-color="{mau}"/></radialGradient>';return f'url(#{k})'
    # ---- chữ
    def _tep(h,dam,ng):
        if h.kh:return FD+f'CongThuc-{"Bold" if dam else "Regular"}.ttf'
        for k in((1 if dam else 0)+(2 if ng else 0),1 if dam else 0,1):
            if (h.font,k) in FILES:return FILES[h.font,k]
    def _manh(h,s,dam,ng,co):
        """[(chữ, file font, rộng)]: kí tự font môn không có thì mượn Liberation Sans"""
        o=[];chinh=h._tep(dam,ng);_font(chinh);phu=FILES['Arial',(1 if dam else 0)+(2 if ng else 0)] if ('Arial',(1 if dam else 0)+(2 if ng else 0)) in FILES else FILES['Arial',0]
        if h.kh:phu=FD+f'LiberationSerif-{"Bold" if dam else "Regular"}.ttf'
        _font(phu)
        for c in s:
            p=chinh if ord(c) in _m[chinh] or c in ' \u00a0' else phu
            if p==phu and ord(c) not in _m[phu] and c not in ' \u00a0':raise LoiVe(f'không font nào có kí tự "{c}" (U+{ord(c):04X})')
            if o and o[-1][1]==p:o[-1][0]+=c
            else:o.append([c,p])
        return [(t,p,_font(p).getlength(t)*co/1000) for t,p in o]
    def do(h,s,co=None,dam=False,rong=None):
        """xếp dòng: [(rộng dòng, [(x, chữ, font, rộng, cỡ, mức, vectơ)])]"""
        co=co or h.co;D=[];h.kh=h.ct and ki_hieu(str(s))
        for dong in str(s).split('\n'):
            tu=[[]]
            for t,d_,ng,m,v in tach(dong):
                for k,x in enumerate(re.split(' ',t)):
                    if k:tu.append([])
                    if x:tu[-1].append((x,d_ or dam,ng,m,v))
            cach=h._manh(' ',dam,False,co)[0][2];x=0;dg=[]
            for w in tu:
                M=[(t,p,r,c,m,v) for x_,d_,ng,m,v in w for c in[co*(.68 if m else 1)] for t,p,r in h._manh(x_,d_,ng,c)];r=sum(q[2] for q in M)
                if dg and rong and x+cach+r>rong:D.append((x,dg));x=0;dg=[]
                if rong and r>rong+1:raise LoiVe(f'từ "{"".join(q[0] for q in M)}" dài hơn ô {rong:.0f}px')
                if dg:x+=cach
                for q in M:dg.append((x,*q));x+=q[2]
            D.append((x,dg))
        h.kh=False;return D
    def kich(h,s,co=None,dam=False,rong=None):
        co=co or h.co;D=h.do(s,co,dam,rong);return max(w for w,_ in D),len(D)*co*1.28
    def chu(h,x,y,s,co=None,mau=MUC,canh='giua',dam=False,rong=None,doc='giua',vat_nen=None):
        """chữ quanh điểm (x,y). canh: trai, giua, phai; doc: tren (y là mép trên), giua, duoi. Chữ luôn nằm ngang và nằm trên mọi nét"""
        co=co or h.co
        if co<h.co-.01:h.loi.append(f'chữ "{tron(str(s))[:30]}" cỡ {co/PX:.0f}pt, nhỏ hơn cỡ chú thích {h.pt}pt của môn')
        D=h.do(s,co,dam,rong);cao=co*1.28;x,y=h.d(x,y);t=y-{'giua':.5,'tren':0,'duoi':1}[doc]*cao*len(D)
        yb=t+cao*len(D)/2
        for k,(w,dg) in enumerate(D):
            l=x-{'trai':0,'giua':.5,'phai':1}[canh]*w;g=t+k*cao+co*.98
            if dg:h.nhan_.append(dict(l=l,w=w,y=g,yb=yb,co=co,canh=canh,mau=mau,vec=any(q[6] for q in dg),chu=_doan(dg)))
            for dx,c,p,r,cc,m,v in dg:
                f=h.ff.setdefault(p,f'f{len(h.ff)}');yy=g+(.2*co if m<0 else -.36*co if m>0 else 0)
                h.chu_.append(('t',f'<text x="{so(l+dx)}" y="{so(yy)}" font-family="{f}" font-size="{so(cc)}" fill="{mau}" xml:space="preserve">{html.escape(c)}</text>'))
                if v:
                    hoa=any(z.isupper() or z in 'bdfhklt' for z in c);yv=yy-cc*(.86 if hoa else .66);a,b=l+dx+cc*.05,l+dx+max(r,cc*.62)+cc*.06
                    h.chu_.append(('t',f'<path d="M{so(a)} {so(yv)}H{so(b)}M{so(b-cc*.17)} {so(yv-cc*.1)}L{so(b)} {so(yv)}L{so(b-cc*.17)} {so(yv+cc*.1)}" fill="none" stroke="{mau}" stroke-width="{so(cc*.06)}" stroke-linecap="round" stroke-linejoin="round"/>'))
            if dg:
                b=(l,g-.76*co,l+w,g+(.36 if any(q[5]<0 for q in dg) else .24)*co);h.chu_.append(('b',b,''.join(q[1] for q in dg),mau));h._no([b[:2],b[2:]],2)
        return x,y
    def chu_tranh(h,x,y,s,cho,**k):
        """thử lần lượt các độ lệch [(dx, dy, canh)], lấy chỗ đầu tiên không bị nét cắt và không đè chữ khác"""
        for dx,dy,canh in cho:
            n=len(h.chu_);n_=len(h.nhan_);B=h.B[:];h.chu(x+dx,y+dy,s,canh=canh,**k);M=[c for c in h.chu_[n:] if c[0]=='b'];C=[c[1] for c in h.chu_[:n] if c[0]=='b']
            if not any(any(_cat((b[0]-2,b[1]-1,b[2]+2,b[3]+1),p,q) for p,q in h.net_) or any(min(b[2],c[2])>max(b[0],c[0]) and min(b[3],c[3])>max(b[1],c[1]) for c in C) for _,b,_,_ in M):return
            del h.chu_[n:],h.nhan_[n_:];h.B=B
        h.chu(x+cho[0][0],y+cho[0][1],s,canh=cho[0][2],**k)
    def nhan(h,x,y,s,**k):
        """chữ có khung nền"""
        w,c=h.kich(s,k.get('co'),k.get('dam',False),k.get('rong'));h.hop(x-w/2-10,y-c/2-5,w+20,c+10,k.pop('nen',h.nhat),k.pop('vien',h.vien),1.5,8);h.chu(x,y,s,**k);return w+20,c+10
    # ---- kiểm và xuất
    def hop_chu(h):return [x[1:] for x in h.chu_ if x[0]=='b']
    def soat(h):
        C=h.hop_chu();L=list(h.loi)
        for i,(a,s,_) in enumerate(C):
            for b,t,_ in C[i+1:]:
                if min(a[2],b[2])-max(a[0],b[0])>1.5 and min(a[3],b[3])-max(a[1],b[1])>2:L.append(f'chữ "{s[:30]}" đè lên chữ "{t[:30]}"')
        for a,s,_ in C:
            q=(a[0]+1,a[1]+.1*(a[3]-a[1]),a[2]-1,a[3]-(.02 if a[3]-a[1]>1.06*h.co else .18)*(a[3]-a[1]))
            if any(_cat(q,p,r) for p,r in h.net_):L.append(f'có nét vẽ cắt qua chữ "{s[:40]}"')
        return list(dict.fromkeys(L))
    def svg(h,le=3,co_chu=True):
        """co_chu=False: chỉ nét, còn chữ lấy ở nhan() để đặt thành chữ thật trên slide"""
        l,t,r,b=h.B
        if r<l:raise LoiVe('hình trống')
        l-=le;t-=le;w,c=r+le-l,b+le-t;h.goc=(l,t);h.rong,h.cao=math.ceil(w),math.ceil(c)
        F=''.join(f'@font-face{{font-family:{n};src:url("{pathlib.Path(p).resolve().as_uri()}")}}' for p,n in h.ff.items())
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{h.rong}" height="{h.cao}" viewBox="{so(l)} {so(t)} {h.rong} {h.cao}"><style>{F}</style><defs>{"".join(h.grad.values())}</defs>'+'\n'.join(h.vat+[x[1] for x in h.chu_ if x[0]=='t' and (co_chu or not x[1].startswith('<text'))])+'</svg>'
    def chu_that(h):
        """từng dòng chữ trong hình, toạ độ tính từ góc trên trái của ảnh. Gọi sau svg()"""
        return [dict(q,l=round(q['l']-h.goc[0],2),w=round(q['w'],2),y=round(q['y']-h.goc[1],2),yb=round(q['yb']-h.goc[1],2)) for q in h.nhan_]
_TEN={os.path.basename(p):k for k,p in FILES.items()}
def _doan(dg):
    """một dòng đã xếp -> [[chữ, font, đậm, nghiêng, mức]], ghép lại dấu cách giữa các từ"""
    o=[];x=None
    for dx,c,p,r,cc,m,v in dg:
        b=os.path.basename(p);f,k=_TEN.get(b,('Cambria Math',1 if 'Bold' in b else 0));q=[f,bool(k&1),bool(k&2),m]
        if x is not None and dx-x>.5:
            if o[-1][4]==0:o[-1][0]+=' '
            else:o.append([' ',f,bool(k&1),bool(k&2),0])
        if o and o[-1][1:]==q:o[-1][0]+=c
        else:o.append([c,*q])
        x=dx+r
    return o
def _lui(a,b,d):
    L=math.hypot(a[0]-b[0],a[1]-b[1]) or 1;d=min(d,L*.9);return a[0]+(b[0]-a[0])*d/L,a[1]+(b[1]-a[1])*d/L
def _cat(q,a,b):
    """đoạn thẳng a-b có đi qua chữ nhật q không"""
    t0,t1=0,1
    for k,lo,hi in((0,q[0],q[2]),(1,q[1],q[3])):
        d=b[k]-a[k]
        if abs(d)<1e-9:
            if not lo<a[k]<hi:return False
            continue
        u,v=sorted(((lo-a[k])/d,(hi-a[k])/d));t0,t1=max(t0,u),min(t1,v)
        if t0>=t1:return False
    return True
