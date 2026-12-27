"""Các kiểu hình có quy tắc khoa học: máy tự tính vị trí, số electron, đường đi tia sáng, toạ độ đồ thị, và báo lỗi khi dữ liệu sai."""
import math,re,ast
from ve_co_ban import *
KIEU={}
def kieu(f):KIEU[f.__name__]=f;return f
def _l(h,x):h.loi.append(x)
# ---------------- HOÁ
KH=dict(zip('H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr'.split(),range(1,37)));KH['I']=53
MAU_NT=dict(H='#E3E8EE',C='#5B6572',N='#5B8DEF',O='#EF6A5B',F='#7CC576',Cl='#4DB06A',Br='#B5533C',I='#8E5BB5',S='#F2C94C',P='#F2994A',Na='#A78BDA',K='#9B7BD1',Mg='#6FBF9B',Ca='#5FB49C',Si='#C9A36B',B='#E8A9A0')
HT=dict(H=1,Li=1,Na=1,K=1,Be=2,Mg=2,Ca=2,B=3,Al=3,C=4,Si=4,N=5,P=5,O=6,S=6,Se=6,F=7,Cl=7,Br=7,I=7,He=2,Ne=8,Ar=8,Kr=8)
CAO=dict(P=(3,5),S=(2,4,6),Cl=(1,3,5,7),Br=(1,3,5,7),I=(1,3,5,7),Se=(2,4,6))      # được vượt octet
# góc tính từ hướng sang phải, chiều kim đồng hồ. Hình vẽ trên mặt phẳng, NH3 và CH4 vẽ dạng nhìn nghiêng
MAU_PT=dict(H2O=[('O',0,0),('H',127.75,1),('H',52.25,1)],NH3=[('N',0,0),('H',160,1),('H',100,1.05),('H',35,1)],CH4=[('C',0,0),('H',-90,1),('H',160,1),('H',35,1),('H',95,1)],CO2=[('C',0,0),('O',180,1,2),('O',0,1,2)],HCl=[('Cl',0,0),('H',180,1)],HF=[('F',0,0),('H',180,1)],H2S=[('S',0,0),('H',133.9,1),('H',46.1,1)],N2=[('N',0,0),('N',0,1,3)],O2=[('O',0,0),('O',0,1,2)],H2=[('H',0,0),('H',0,1)],Cl2=[('Cl',0,0),('Cl',0,1)])
def _dt(s):
    """điện tích '2+', '-', '+' -> số"""
    s=str(s or '').replace('−','-').strip();m=re.fullmatch(r'(\d*)([+-])',s)
    if s and not m:raise LoiVe(f'điện tích "{s}" phải viết kiểu +, -, 2+, 3-')
    return (int(m[1] or 1)*(1 if m[2]=='+' else -1)) if s else 0
def _ctpt(ds):
    c={}
    for t in ds:c[t]=c.get(t,0)+1
    return c
def _doc_ct(s):
    c={}
    for t,n in re.findall(r'([A-Z][a-z]?)(\d*)',re.sub(r'[_\s]','',s)):c[t]=c.get(t,0)+int(n or 1)
    return c
@kieu
def phan_tu(h,k):
    """mô hình hoặc công thức cấu tạo phân tử. Kiểm hoá trị, số cặp electron riêng, công thức phân tử, liên kết hydrogen"""
    dv=k.get('don_vi',95);dang=k.get('dang','cau');mau={**MAU_NT,**(k.get('mau') or {})}
    if dang not in('cau','chu'):raise LoiVe('"dang" của phan_tu: "cau" (quả cầu) hoặc "chu" (công thức cấu tạo)')
    A={};L=[]
    for q in k.get('phan_tu') or []:
        ten,loai,x,y,*r=q;quay=r[0] if r else 0
        if loai not in MAU_PT:raise LoiVe(f'chưa có mẫu phân tử {loai}. Có: {", ".join(MAU_PT)}. Phân tử khác thì khai "nguyen_tu" và "lien_ket"')
        dem={};goc_=None
        for t,g,d,*b in MAU_PT[loai]:
            dem[t]=dem.get(t,0)+1;n=f'{ten}.{t}{dem[t] if sum(z[0]==t for z in MAU_PT[loai])>1 else ""}';g=math.radians(g+quay);A[n]=(t,x+d*math.cos(g),y+d*math.sin(g))
            if goc_ is None:goc_=n
            else:L.append((goc_,n,b[0] if b else 1))
    for n,t,x,y in k.get('nguyen_tu') or []:A[n]=(t,float(x),float(y))
    L+=[(q[0],q[1],q[2] if len(q)>2 else 1) for q in k.get('lien_ket') or []];Y=[tuple(q) for q in k.get('hydro') or []]
    if not A:raise LoiVe('phan_tu cần "phan_tu" hoặc "nguyen_tu"')
    for q in L+Y:
        for n in q[:2]:
            if n not in A:raise LoiVe(f'liên kết tới "{n}" nhưng không có nguyên tử này. Có: {", ".join(A)}')
    for n,(t,_,_) in A.items():
        if t not in KH:raise LoiVe(f'không có nguyên tố "{t}"')
    P={n:(x*dv,y*dv) for n,(t,x,y) in A.items()};R=lambda n:dv*((.21 if A[n][0]=='H' else .29) if dang=='cau' else .2);Q={n:_dt(v) for n,v in (k.get('dien_tich') or {}).items()};E=k.get('cap_e') or {}
    bac={n:sum(b for a,c,b in L if n in(a,c)) for n in A}
    if k.get('kiem_hoa_tri',True):
        for n,(t,_,_) in A.items():
            q=Q.get(n,0);e=HT.get(t)
            if e is None:continue
            if t=='H':dung=(1-abs(q),)
            else:chinh=8-e if e>=4 else e;dung=(chinh+q if e>=5 else chinh-abs(q),)+(CAO.get(t,()) if not q else ())
            if bac[n] not in dung and (bac[n] or L):_l(h,f'{n}: {t} đang có {bac[n]} liên kết, đúng ra là {" hoặc ".join(map(str,dict.fromkeys(dung)))}. Kiểm lại "lien_ket" hoặc "dien_tich"')
    for n,v in E.items():
        if n not in A:raise LoiVe(f'"cap_e" ghi cho "{n}" nhưng không có nguyên tử này')
        so_=len(v) if isinstance(v,list) else v;d=(HT.get(A[n][0],0)-Q.get(n,0)-bac[n])/2
        if so_!=d:_l(h,f'{n}: vẽ {so_} cặp electron riêng, đúng ra là {d:g}')
    for a,b in Y:
        x,y=(a,b) if A[a][0]=='H' else (b,a)
        if A[x][0]!='H' or A[y][0] not in('N','O','F'):_l(h,f'liên kết hydrogen {a}···{b} phải nối H với N, O hoặc F');continue
        me=[c if a_==x else a_ for a_,c,_ in L if x in(a_,c)]
        if not me or A[me[0]][0] not in('N','O','F'):_l(h,f'liên kết hydrogen {a}···{b}: nguyên tử {x} phải gắn với N, O hoặc F')
        elif me:
            u=(P[x][0]-P[me[0]][0],P[x][1]-P[me[0]][1]);v=(P[y][0]-P[x][0],P[y][1]-P[x][1]);g=math.degrees(math.acos(max(-1,min(1,(u[0]*v[0]+u[1]*v[1])/(math.hypot(*u)*math.hypot(*v))))))
            if g>35:h.nhac.append(f'liên kết hydrogen {a}···{b} lệch {g:.0f}° so với liên kết {me[0]}-{x}, nên đặt gần thẳng hàng')
        for n in A:
            if n not in(a,b):
                p,q,c=P[a],P[b],P[n];t=max(0,min(1,((c[0]-p[0])*(q[0]-p[0])+(c[1]-p[1])*(q[1]-p[1]))/(math.dist(p,q)**2 or 1)))
                if math.dist(c,(p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))<R(n)+4:_l(h,f'liên kết hydrogen {a}···{b} đi xuyên qua {n}. Xoay hoặc dời phân tử')
    # nhóm phân tử, so công thức
    nh={n:n for n in A};tim=lambda n:n if nh[n]==n else tim(nh[n])
    for a,b,_ in L:nh[tim(a)]=tim(b)
    if k.get('cong_thuc'):
        co_=[_ctpt(A[n][0] for n in A if tim(n)==g) for g in {tim(n) for n in A}];can=[_doc_ct(x) for x in(k['cong_thuc'] if isinstance(k['cong_thuc'],list) else [k['cong_thuc']])]
        for c in co_:
            if c not in can:_l(h,f'có phân tử gồm {c}, không khớp "cong_thuc"')
        for c,x in zip(can,k['cong_thuc'] if isinstance(k['cong_thuc'],list) else [k['cong_thuc']]):
            if c not in co_:_l(h,f'không có phân tử nào là {x}')
    N=list(A)
    for i,a in enumerate(N):
        for b in N[i+1:]:
            if math.dist(P[a],P[b])<R(a)+R(b)+2:_l(h,f'{a} và {b} nằm đè lên nhau')
    for a,b,n in L:
        u=((P[b][0]-P[a][0]),(P[b][1]-P[a][1]));d=math.hypot(*u);u=(u[0]/d,u[1]/d);s=dv*.1;lui=(0,0) if dang=='cau' else (R(a),R(b))
        for j in range(n):
            o=(j-(n-1)/2)*s;h.duong([(P[a][0]+u[0]*lui[0]-u[1]*o,P[a][1]+u[1]*lui[0]+u[0]*o),(P[b][0]-u[0]*lui[1]-u[1]*o,P[b][1]-u[1]*lui[1]+u[0]*o)],'#46515E',max(2.6,dv*(.05 if dang=='cau' else .03)),tinh=dang!='cau')
    for a,b in Y:
        u=((P[b][0]-P[a][0]),(P[b][1]-P[a][1]));d=math.hypot(*u);u=(u[0]/d,u[1]/d);p,q=R(a)+dv*.1,d-R(b)-dv*.1;m=max(3,round((q-p)/(dv*.13)))
        for j in range(m):t=p+(q-p)*j/(m-1);h.tron(P[a][0]+u[0]*t,P[a][1]+u[1]*t,dv*.032,h.nhan_manh,None,0)
    for n,(t,_,_) in A.items():
        x,y=P[n]
        if dang=='cau':h.tron(x,y,R(n),h.khoi_cau(mau.get(t,'#B8C0CA')),'#6B7683',1.2)
        if k.get('hien_chu',True):h.chu(x,y,('**%s**' if dang=='cau' else '%s')%t,co=max(h.co,dv*(.24 if dang=='cau' else .27)),mau=MUC if dang=='chu' or tuong_phan(mau.get(t,'#B8C0CA'),MUC)>4.5 else '#FFFFFF')
        if n in Q and Q[n]:h.chu(x+R(n)*.8,y-R(n)*1.05,(str(abs(Q[n])) if abs(Q[n])>1 else '')+('+' if Q[n]>0 else '−'),canh='trai',dam=True)
        h.moc[n]=(x,y)
        if n in E:
            v=E[n];D=[math.atan2(P[c][1]-y,P[c][0]-x) for a,b,_ in L if n in(a,b) for c in[b if a==n else a]]+[math.atan2(P[c][1]-y,P[c][0]-x) for q in Y if n in q for c in[q[1] if q[0]==n else q[0]]]
            if not isinstance(v,list):
                v=[]
                for _ in range(E[n]):
                    w=max((math.radians(g) for g in range(0,360,5)),key=lambda g:min([abs(math.remainder(g-d,2*math.pi)) for d in D] or [9]));D.append(w);v.append(math.degrees(w))
            for g in v:
                g=math.radians(g);r=R(n)+dv*.085;s=dv*.055
                for e in(-1,1):h.tron(x+r*math.cos(g)-e*s*math.sin(g),y+r*math.sin(g)+e*s*math.cos(g),dv*.034,MUC,None,0)
    for n,s in (k.get('nhan') or {}).items():
        if n not in A:raise LoiVe(f'"nhan" ghi cho "{n}" nhưng không có nguyên tử này')
        x,y=P[n];h.chu(x,y-R(n)-h.co*.75,s)
    cg=[]
    if Y and k.get('chu_giai',True):cg.append(('hydro','Liên kết hydrogen'))
    if E and k.get('chu_giai',True):cg.append(('cap','Cặp electron chưa liên kết'))
    if not k.get('hien_chu',True):cg+=[(t,t) for t in dict.fromkeys(a[0] for a in A.values())]
    if cg:
        l,_,r,b=h.B;W=[h.kich(s)[0]+58 for _,s in cg];x=(l+r-sum(W))/2;y=b+h.co*1.3
        for (t,s),w in zip(cg,W):
            if t=='hydro':
                for j in range(3):h.tron(x+6+j*11,y,3.2,h.nhan_manh,None,0)
            elif t=='cap':
                for j in(0,1):h.tron(x+12+j*10,y,3.2,MUC,None,0)
            else:h.tron(x+18,y,11,h.khoi_cau(mau.get(t,'#B8C0CA')),'#6B7683',1)
            h.chu(x+38,y,s,canh='trai');x+=w
@kieu
def lewis(h,k):
    """dãy công thức electron: nguyên tử, ion, dấu cộng, mũi tên phản ứng. Số chấm tự tính từ nhóm của nguyên tố"""
    x=0;c=max(h.co*1.35,k.get('co',0));cu={};D=k.get('day') or []
    if not D:raise LoiVe('lewis cần "day", ví dụ [["Na1","Na"],"+",["Cl1","Cl"],"->",["Na2","Na","+"],["Cl2","Cl","-"]]')
    r=lambda t:h.kich(t,c,True)[0]/2+c*.3
    for q in D:
        if isinstance(q,str):
            if q=='->':h.duong([(x+14,0),(x+74,0)],MUC,2.4,mui='cuoi');x+=88
            else:w=h.kich(q,c)[0];h.chu(x+10+w/2,0,q,co=c);x+=w+20
            continue
        ten,t,*q2=q;q_=_dt(q2[0]) if q2 else 0;don=q2[1] if len(q2)>1 else None
        if t not in HT:raise LoiVe(f'lewis: chưa khai số electron hoá trị của {t}')
        e=HT[t]-q_
        if q_ and e not in(0,8) and t not in('H','Li','Be'):_l(h,f'ion {t}{q2[0]}: lớp ngoài có {e} electron, không phải khí hiếm. Kiểm lại điện tích')
        if e<0 or e>8:raise LoiVe(f'{t} với điện tích {q2[0]}: số electron {e} không hợp lí')
        ngoac=q_<0;W=r(t);x+=W+(14 if ngoac else 4);cx=x
        h.chu(cx,0,t,co=c,dam=True);o=[(1,0),(0,-1),(-1,0),(0,1)];TEN='phai tren trai duoi'.split();don=don if don is not None else ['phai'] if q is D[0] else ['trai']
        if set(don)-set(TEN):raise LoiVe(f'{t}: phía của electron đơn chỉ nhận phai, tren, trai, duoi')
        o.sort(key=lambda v:(TEN[[(1,0),(0,-1),(-1,0),(0,1)].index(v)] not in don) if e<=4 else (TEN[[(1,0),(0,-1),(-1,0),(0,1)].index(v)] in don));S=[1 if i<min(e,4) else 0 for i in range(4)]
        if t=='He':S=[2,0,0,0]
        else:
            for i in range(max(0,e-4)):S[i]+=1
        for (dx,dy),n in zip(o,S):
            for j in range(n):
                s=(j-(n-1)/2)*c*.3;px,py=cx+dx*W-dy*s,dy*c*.78+dx*s;h.tron(px,py,c*.075,h.dam if q_ else MUC,None,0);h.moc[f'{ten}.{TEN[[(1,0),(0,-1),(-1,0),(0,1)].index((dx,dy))]}{j+1 if n>1 else ""}']=(px,py)
        h.moc[ten]=(cx,0);x+=W
        if ngoac:
            for s in(-1,1):a=cx+s*(W+10);b=c*1.08;h.duong([(a-s*6,-b),(a,-b),(a,b),(a-s*6,b)],MUC,2)
            x+=10
        if q_:s=(str(abs(q_)) if abs(q_)>1 else '')+('+' if q_>0 else '−');w=h.kich(s,None)[0];x=x if e else cx+h.kich(t,c,True)[0]/2;h.chu(x+3,-c*.85,s,canh='trai',dam=True);x+=w+6
        x+=12
    for a,b in k.get('chuyen_e') or []:
        p,q=h.P(a),h.P(b);d=math.dist(p,q);H_=min(p[1],q[1])-max(c*1.1,d*.35);n=14;P0,P1,P2=p,((p[0]+q[0])/2,H_-c*.4),q
        X=[((1-t)**2*P0[0]+2*t*(1-t)*P1[0]+t*t*P2[0],(1-t)**2*P0[1]+2*t*(1-t)*P1[1]+t*t*P2[1]) for t in(i/n for i in range(1,n))];h.duong(X,h.nhan_manh,2.4,mui='cuoi',cong=True)
    td=lambda V:sum(HT[q[1]]-(_dt(q[2]) if len(q)>2 else 0) for q in V if not isinstance(q,str))
    if '->' in D:
        i=D.index('->');a,b=D[:i],D[i+1:]
        if td(a)!=td(b) or _ctpt(q[1] for q in a if not isinstance(q,str))!=_ctpt(q[1] for q in b if not isinstance(q,str)):_l(h,'hai vế không bằng nhau về số nguyên tử hoặc số electron')
@kieu
def nguyen_tu(h,k):
    """mô hình các lớp electron. Số electron mỗi lớp tính từ Z"""
    t=k.get('nguyen_to');q=_dt(k.get('dien_tich'));Z=KH.get(t)
    if not Z or Z>36:raise LoiVe('nguyen_tu: "nguyen_to" là kí hiệu từ H đến Kr')
    n=Z-q;lop=[0]*4
    for l,s in((0,2),(1,2),(1,6),(2,2),(2,6),(3,2),(2,10),(3,6)):
        v=min(s,n);lop[l]+=v;n-=v
    if n>0:raise LoiVe('quá 36 electron')
    e=Z-q
    if e in(24,29) and not q:lop[2]+=1;lop[3]-=1
    if 21<=Z<=30 and q>0:           # kim loại chuyển tiếp nhường electron 4s trước
        a=[0]*4;m=Z
        for l,s in((0,2),(1,2),(1,6),(2,2),(2,6),(3,2),(2,10)):
            v=min(s,m);a[l]+=v;m-=v
        if Z in(24,29):a[2]+=1;a[3]-=1
        b=q
        for l in(3,2):v=min(a[l],b);a[l]-=v;b-=v
        lop=a
    lop=[v for v in lop if v];r0=k.get('hat_nhan',30);b=k.get('khoang',34);mau=MAU_NT.get(t,h.dam)
    for i,v in enumerate(lop,1):
        r=r0+b*i;h.tron(0,0,r,None,h.vien if tuong_phan(h.vien,'#FFFFFF')>1.8 else h.dam,2)
        for j in range(v):g=2*math.pi*j/v-math.pi/2;h.tron(r*math.cos(g),r*math.sin(g),6.5,h.dam,'#FFFFFF',1)
        h.moc[f'lop{i}']=(r*math.cos(math.radians(40)),-r*math.sin(math.radians(40)))
    h.tron(0,0,r0,h.khoi_cau('#F2A65A'),'#8A5A22',1.5);h.chu(0,0,f'**+{Z}**');h.moc['tam']=(0,0)
    if k.get('cau_hinh',True):h.chu(0,r0+b*len(lop)+h.co*1.3,f'{t}'+(f'^{abs(q) if abs(q)>1 else ""}{"+" if q>0 else "−"}^' if q else '')+f' (Z = {Z}): '+'/'.join(map(str,lop)))
# ---------------- LÍ
def _bieu_thuc(s):
    """hàm một biến x (hoặc t), chỉ cho phép phép tính và vài hàm toán"""
    C=dict(sin=math.sin,cos=math.cos,tan=math.tan,sqrt=math.sqrt,exp=math.exp,ln=math.log,log=math.log10,abs=abs);H=dict(pi=math.pi,e=math.e)
    try:T=ast.parse(str(s).replace('^','**').replace('π','pi'),mode='eval')
    except SyntaxError:raise LoiVe(f'hàm "{s}" viết sai')
    O={ast.Add:lambda a,b:a+b,ast.Sub:lambda a,b:a-b,ast.Mult:lambda a,b:a*b,ast.Div:lambda a,b:a/b,ast.Pow:lambda a,b:a**b}
    def g(n,x):
        if isinstance(n,ast.Expression):return g(n.body,x)
        if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)):return n.value
        if isinstance(n,ast.Name):
            if n.id in('x','t'):return x
            if n.id in H:return H[n.id]
        if isinstance(n,ast.BinOp) and type(n.op) in O:return O[type(n.op)](g(n.left,x),g(n.right,x))
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd)):return -g(n.operand,x) if isinstance(n.op,ast.USub) else g(n.operand,x)
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in C and len(n.args)==1:return C[n.func.id](g(n.args[0],x))
        raise LoiVe(f'hàm "{s}": chỉ dùng x hoặc t, số, + - * / ^, sin cos tan sqrt exp ln log abs')
    g(T,1.0) if not re.search(r'/',str(s)) else None
    def f(x):
        try:
            v=g(T,x);return v if isinstance(v,(int,float)) and math.isfinite(v) else None
        except (ZeroDivisionError,ValueError,OverflowError):return None
    return f
def _buoc(d):
    e=10**math.floor(math.log10(d/5));return next(m*e for m in(1,2,2.5,5,10) if d/(m*e)<=7)
def _le(b):
    """số chữ số thập phân cần để viết đúng bước chia"""
    return next(n for n in range(8) if abs(round(b,n)-b)<abs(b)*1e-6)
@kieu
def do_thi(h,k):
    """đồ thị: đường tính từ hàm số hoặc từ điểm đo. Điểm đánh dấu phải nằm đúng trên đường"""
    W,H=k.get('rong',460),k.get('cao',300);T=[]
    for n in('truc_x','truc_y'):
        t=k.get(n)
        if not isinstance(t,dict) or not {'ten','tu','den'}<=set(t):raise LoiVe(f'do_thi cần "{n}": {{"ten": "t (s)", "tu": 0, "den": 10, "buoc": 2}}')
        a,b=float(t['tu']),float(t['den'])
        if a>=b:raise LoiVe(f'{n}: "tu" phải nhỏ hơn "den"')
        T.append((a,b,float(t.get('buoc') or _buoc(b-a)),t))
    (x0,x1,bx,tx),(y0,y1,by,ty)=T;X=lambda v:(v-x0)/(x1-x0)*W;Y=lambda v:H-(v-y0)/(y1-y0)*H;ox,oy=X(min(max(0,x0),x1)),Y(min(max(0,y0),y1))
    vach=lambda a,b,s:[i*s for i in range(math.ceil(a/s-1e-9),math.floor(b/s+1e-9)+1)]
    if k.get('luoi',not (k.get('an_so') or k.get('vach_x') or k.get('vach_y'))):
        for v in vach(x0,x1,bx):h.duong([(X(v),0),(X(v),H)],'#DDE3EA',1,tinh=False)
        for v in vach(y0,y1,by):h.duong([(0,Y(v)),(W,Y(v))],'#DDE3EA',1,tinh=False)
    F=[]
    for q in k.get('duong') or []:
        if q.get('ham'):F.append(_bieu_thuc(q['ham']))
        else:C=q.get('diem') or [];F.append(lambda x,C=C:next((a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a,b in zip(C,C[1:]) if a[0]<=x<=b[0]),None))
    def cao(q,x):
        v=F[q.get('duong',1)-1](x)
        if v is None:raise LoiVe(f'x = {vn(x)} nằm ngoài đường {q.get("duong",1)}')
        return v
    def vung(q,a,b,m,vien=None):           # phần nằm giữa đường và trục hoành, từ a đến b
        Z=[(X(a+(b-a)*j/60),Y(cao(q,a+(b-a)*j/60))) for j in range(61)];h.duong([(X(a),oy)]+Z+[(X(b),oy)],vien or m,1.4 if vien else .01,kin=True,nen=m,tinh=False)
    for q in k.get('to') or []:vung(q,float(q['tu']),float(q['den']),q.get('mau') or h.nhat)
    for q in k.get('dai') or []:           # chia thành các dải đứng bằng nhau, tô nổi dải thứ "noi"
        a,b,n=float(q['tu']),float(q['den']),int(q['so']);s_=(b-a)/n
        for i in range(n):vung(q,a+i*s_,a+(i+1)*s_,(q.get('mau_noi') or '#FFD98A') if i+1==q.get('noi') else q.get('mau') or h.nhat,'#7A8794')
        if q.get('noi') and q.get('hcn'):
            u,v=a+(q['noi']-1)*s_,a+q['noi']*s_;c=cao(q,(u+v)/2);h.duong([(X(u),oy),(X(u),Y(c)),(X(v),Y(c)),(X(v),oy)],h.nhan_manh,2.2,tinh=False)
    for q in k.get('tam_giac') or []:      # tam giác nét đứt chỉ độ biến thiên
        a,b=float(q['tu']),float(q['den']);u,v=cao(q,a),cao(q,b);h.duong([(X(a),Y(u)),(X(b),Y(u)),(X(b),Y(v))],DEN,1.8,dut=True)
        if q.get('nhan_x'):h.chu((X(a)+X(b))/2,Y(u)+(1 if v>=u else -1)*h.co*.8,q['nhan_x'])
        if q.get('nhan_y'):h.chu(X(b)+9,(Y(u)+Y(v))/2,q['nhan_y'],canh='trai')
        h.moc.setdefault('goc_vuong',(X(b),Y(u)))
    h.duong([(min(0,ox),oy),(W+34,oy)],DEN,2.2,mui='cuoi');h.duong([(ox,H),(ox,-30)],DEN,2.2,mui='cuoi')
    D=[]
    for i,q in enumerate(k.get('duong') or [],1):
        mau=q.get('mau') or [h.dam,h.nhan_manh,'#2E8B57','#8E5BB5'][(i-1)%4]
        if q.get('ham'):
            f=_bieu_thuc(q['ham']);a,b=float(q.get('tu',x0)),float(q.get('den',x1));Z=[(a+(b-a)*j/400) for j in range(401)];P=[(x,f(x)) for x in Z]
        elif q.get('diem'):
            C=[tuple(map(float,p)) for p in q['diem']]
            if any(a[0]>=b[0] for a,b in zip(C,C[1:])):raise LoiVe('"diem" phải xếp theo x tăng dần')
            f=lambda x,C=C:next((a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a,b in zip(C,C[1:]) if a[0]<=x<=b[0]),None);P=C
        else:raise LoiVe('mỗi mục trong "duong" cần "ham" hoặc "diem"')
        D.append(f);doan=[];ngoai=False;e=(y1-y0)*1e-6
        for p in P+[(0,None)]:
            if p[1] is not None and y0-e<=p[1]<=y1+e and x0-1e-9<=p[0]<=x1+1e-9:doan.append((X(p[0]),Y(p[1])))
            else:
                ngoai=ngoai or p[1] is not None
                if len(doan)>1:h.duong(doan,mau,3,dut=q.get('dut'),cong=bool(q.get('cong')) and 'diem' in q)
                doan=[]
        if ngoai:h.nhac.append(f'đường {i} có phần nằm ngoài khung trục, đã cắt bỏ')
        if q.get('diem') and q.get('hien_diem',True):
            for x,y in C:
                if y0<=y<=y1 and x0<=x<=x1:h.tron(X(x),Y(y),4.5,mau,'#FFFFFF',1)
        if q.get('nhan'):
            v=q.get('nhan_tai',x1);u=f(float(v))
            if u is None:raise LoiVe(f'"nhan_tai" {v} nằm ngoài đường {i}')
            d=q.get('lech',[8,-14]);h.chu(X(v)+d[0],Y(u)+d[1],q['nhan'],canh='trai' if d[0]>=0 else 'phai')
    for m in k.get('moc') or []:
        x=float(m['x']);i=m.get('duong',1);f=D[i-1] if 0<i<=len(D) else None;y=m.get('y');u=f(x) if f else None
        if y is None:
            if u is None:raise LoiVe(f'mốc x = {x}: không tính được y')
            y=u
        elif u is not None and abs(u-y)>.006*(y1-y0):_l(h,f'mốc ({vn(x)}; {vn(y)}) không nằm trên đường {i}: tại x = {vn(x)} đường có y = {vn(u)}')
        if m.get('giong',True):
            for p in((X(x),oy),(ox,Y(y))):
                if math.dist(p,(X(x),Y(y)))>1:h.duong([(X(x),Y(y)),p],'#7A8794',1.6,dut=True)
        h.tron(X(x),Y(y),5.5,h.nhan_manh,'#FFFFFF',1.2);h.moc[m.get('ten') or f'moc{len(h.moc)+1}']=(X(x),Y(y))
        if m.get('nhan'):d=m.get('lech',[9,-14]);h.chu(X(x)+d[0],Y(y)+d[1],m['nhan'],canh='trai' if d[0]>=0 else 'phai')
    for v,s_ in k.get('vach_x') or []:h.duong([(X(v),oy-4),(X(v),oy+4)],DEN,1.8,tinh=False);h.chu(X(v),oy+h.co*.95,s_)
    for v,s_ in k.get('vach_y') or []:h.duong([(ox-4,Y(v)),(ox+4,Y(v))],DEN,1.8,tinh=False);h.chu(ox-10,Y(v),s_,canh='phai')
    if not k.get('an_so') and not k.get('vach_x') and not k.get('vach_y'):
        lx,ly=_le(bx),_le(by)
        for v in vach(x0,x1,bx):
            if abs(X(v)-ox)>1 or (x0>=0 and x0!=0):h.duong([(X(v),oy-4),(X(v),oy+4)],DEN,1.6,tinh=False);h.chu(X(v),oy+h.co*.95,vn(v,lx))
        for v in vach(y0,y1,by):
            if abs(Y(v)-oy)>1 or (y0>=0 and y0!=0):h.duong([(ox-4,Y(v)),(ox+4,Y(v))],DEN,1.6,tinh=False);h.chu(ox-10,Y(v),vn(v,ly),canh='phai')
    if x0<=0<=x1 and y0<=0<=y1:h.chu(ox-9,oy+h.co*.8,'O',canh='phai')
    h.chu(W+38,oy,tx['ten'],canh='trai');h.chu(ox+12,-26,ty['ten'],canh='trai');h.moc['O']=(ox,oy)
    h.toa_do=lambda p:(X(p[0]),Y(p[1]))
def _kh(h,t,L,k):
    """kí hiệu linh kiện nằm ngang, tâm tại gốc. Trả về nửa bề dài phần kí hiệu"""
    n='#FFFFFF';d=2.6;v=DEN
    if t in('ampe','von','den','dong_co'):
        h.tron(0,0,21,n,v,d)
        if t=='den':
            for a in(1,-1):h.duong([(-14.8,-14.8*a),(14.8,14.8*a)],v,d,tinh=False)
        else:h.chu(0,0,dict(ampe='**A**',von='**V**',dong_co='**M**')[t])
        return 21
    if t in('dien_tro','bien_tro','cau_chi'):
        h.hop(-30,-11,60,22,n,v,d)
        if t=='bien_tro':h.duong([(-22,24),(22,-26)],v,2.2,mui='cuoi')
        if t=='cau_chi':h.duong([(-30,0),(30,0)],v,1.8)
        return 30
    if t=='pin':h.duong([(-5,-20),(-5,20)],v,2.6);h.duong([(5,-10),(5,10)],v,5.5);return 5       # vạch dài là cực dương, ở phía điểm đầu
    if t=='tu':
        for s in(-1,1):h.duong([(s*5,-17),(s*5,17)],v,3)
        return 5
    if t in('khoa_mo','khoa_dong'):
        for s in(-1,1):h.tron(s*20,0,3.6,v,v,1)
        h.duong([(-20,0),(17,-19) if t=='khoa_mo' else (20,0)],v,d);return 20
    if t=='cuon_cam':h.ve('M-32 0'+''.join(f' A8 8 0 0 1 {-32+16*i} 0' for i in range(1,5)),None,v,d);return 32
    if t=='diot':h.duong([(-11,-13),(11,0),(-11,13)],v,d,kin=True,nen=v);h.duong([(11,-14),(11,14)],v,3);return 11
    raise LoiVe(f'chưa có linh kiện "{t}". Có: pin, dien_tro, bien_tro, den, ampe, von, khoa_mo, khoa_dong, tu, cuon_cam, diot, dong_co, cau_chi')
@kieu
def mach_dien(h,k):
    """sơ đồ mạch điện. Kiểm mạch kín, đoản mạch, vôn kế mắc song song"""
    dv=k.get('don_vi',95);D={n:(float(p[0])*dv,float(p[1])*dv) for n,p in (k.get('diem') or {}).items()};LK=k.get('linh_kien') or [];day=k.get('day') or [];HO=k.get('dau_ho') or []
    if not D or not LK:raise LoiVe('mach_dien cần "diem" và "linh_kien"')
    for q in [x[1:3] for x in LK]+day:
        for n in q:
            if n not in D:raise LoiVe(f'không có điểm "{n}". Có: {", ".join(D)}')
        if D[q[0]][0]!=D[q[1]][0] and D[q[0]][1]!=D[q[1]][1]:h.nhac.append(f'đoạn {q[0]}-{q[1]} chéo, sơ đồ mạch thường vẽ ngang dọc')
    h.moc.update(D)
    def nhom(E):
        c={n:n for n in D}
        def t(n):
            while c[n]!=n:n=c[n]
            return n
        for a,b in E:c[t(a)]=t(b)
        return t
    bac={n:sum(n in q for q in [x[1:3] for x in LK]+day) for n in D}
    for n,b in bac.items():
        if b==0:_l(h,f'điểm {n} không nối với gì')
        if b==1 and n not in HO:_l(h,f'mạch hở tại điểm {n}. Nếu cố ý (đầu ra) thì ghi tên điểm vào "dau_ho"')
    t=nhom(day+[x[1:3] for x in LK if x[0] in('ampe','khoa_dong')])
    for x in LK:
        if x[0]=='pin' and t(x[1])==t(x[2]):_l(h,'ĐOẢN MẠCH: hai cực nguồn chỉ nối nhau qua dây, ampe kế hoặc khoá đóng')
        if x[0]=='von':
            if t(x[1])==t(x[2]):_l(h,'vôn kế bị nối tắt hai đầu')
            u=nhom(day+[y[1:3] for y in LK if y is not x])
            if u(x[1])!=u(x[2]):_l(h,'vôn kế đang mắc nối tiếp, phải mắc song song với phần cần đo')
        if x[0]=='ampe':
            u=nhom(day)
            for y in LK:
                if y is not x and {u(y[1]),u(y[2])}=={u(x[1]),u(x[2])}:_l(h,f'ampe kế đang mắc song song với {y[0]}, phải mắc nối tiếp')
    for a,b in day:h.duong([D[a],D[b]],DEN,2.6)
    for x in LK:
        t_,a,b,*r=x;p,q=D[a],D[b];L=math.dist(p,q);c=((p[0]+q[0])/2,(p[1]+q[1])/2);g=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
        if L<2:raise LoiVe(f'{t_}: hai đầu trùng nhau')
        with h.dat(*c,quay=g):w=_kh(h,t_,L,k)
        if L/2<=w:_l(h,f'{t_} {a}-{b}: hai điểm quá gần, không đủ chỗ cho kí hiệu')
        with h.dat(*c,quay=g):h.duong([(-L/2,0),(-w,0)],DEN,2.6);h.duong([(w,0),(L/2,0)],DEN,2.6)
        if r and r[0]:
            ph=r[1] if len(r)>1 else 'tren';o=dict(ampe=21,von=21,den=21,dong_co=21,dien_tro=11,bien_tro=27,cau_chi=11,pin=20,tu=17,khoa_mo=20,khoa_dong=6,cuon_cam=9,diot=14)[t_]+8;ngang=abs(math.cos(math.radians(g)))>.7;s=-1 if ph=='tren' else 1
            if ngang:h.chu(c[0],c[1]+s*(o+h.co*.55),r[0])
            else:h.chu(c[0]+s*(o+2),c[1],r[0],canh='phai' if s<0 else 'trai')
    for n,b in bac.items():
        if b>2:h.tron(*D[n],4.8,DEN,DEN,1)
        elif b==1:h.tron(*D[n],4.8,'#FFFFFF',DEN,2)
    for n,(s,dx,dy) in ((n,(v+[10,-16])[:3] if len(v)==1 else v) for n,v in ((n,v if isinstance(v,list) else [v]) for n,v in (k.get('nhan') or {}).items())):x,y=h.P(n);h.chu(x+dx,y+dy,s)
    for a,b,*r in k.get('chieu') or []:
        p,q=h.P(a),h.P(b);m=lambda f:(p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f);h.mui(m(.56),p,14,h.nhan_manh)
        if r:ngang=abs(q[0]-p[0])>abs(q[1]-p[1]);h.chu(m(.5)[0]+(0 if ngang else 14),m(.5)[1]-(h.co*.95 if ngang else 0),r[0],canh='giua' if ngang else 'trai')
@kieu
def thau_kinh(h,k):
    """ảnh qua thấu kính mỏng, vị trí ảnh và ba tia đặc biệt đều tính từ f, d, h"""
    f,d,hv=(abs(float(k[x])) if x in k else None for x in('f','d','h'));loai=k.get('loai','hoi_tu')
    if None in(f,d,hv) or not f or not d or not hv:raise LoiVe('thau_kinh cần "f", "d", "h" (cùng đơn vị) và "loai": "hoi_tu" hoặc "phan_ki"')
    F=f if loai=='hoi_tu' else -f
    if abs(d-F)<1e-9:raise LoiVe('vật đặt đúng tiêu điểm thì không có ảnh (ảnh ở vô cực), không vẽ được hình này')
    da=F*d/(d-F);ha=-hv*da/d;xm=max(d,f*1.25,abs(da))*1.12;s=k.get('rong',620)/(xm+max(xm*.55,da*1.12 if da>0 else f*1.35));P=lambda x,y:(x*s,-y*s);phai=max(xm*.55,da*1.12 if da>0 else f*1.35);H_=max(hv,abs(ha))*1.25
    if H_*s<70:H_=70/s
    h.duong([P(-xm,0),P(phai,0)],DEN,1.8);a=h.dam;c=H_*s
    h.duong([(0,-c),(0,c)],a,3.2)
    for t in(-1,1):
        if loai=='hoi_tu':h.duong([(-10,t*c-t*13),(0,t*c),(10,t*c-t*13)],a,3.2)
        else:h.duong([(-10,t*c+t*13),(0,t*c),(10,t*c+t*13)],a,3.2)
    B,B1=(-d,hv),(da,ha);that=da>0
    def tia(y0,qua):            # tia tới từ B tới điểm (0,y0) trên thấu kính, tia ló đi qua (hoặc kéo dài qua) ảnh B1
        p=P(*B);m=P(0,y0);h.duong([p,m],h.nhan_manh,2.2);h.mui(((p[0]+m[0])/2+5,(p[1]+m[1])/2+(m[1]-p[1])/(m[0]-p[0])*5),p,12,h.nhan_manh)
        g=(ha-y0)/da;xe=phai;e=P(xe,y0+g*xe);h.duong([m,e],h.nhan_manh,2.2);u=.5 if not that else min(.5,da/phai*.55);q=P(xe*u,y0+g*xe*u);h.mui(q,m,12,h.nhan_manh)
        if not that:h.duong([m,P(*B1)],h.nhan_manh,1.8,dut=True)
    tia(hv,1);tia(0,2)
    if k.get('ba_tia') and abs(d-F)>1e-6:
        y=hv*(-F)/(d-F) if loai=='hoi_tu' else hv*f/(d+f);tia(y,3)
    h.duong([P(-d,0),P(*B)],DEN,3.4,mui='cuoi');h.duong([P(da,0),P(*B1)],'#2E8B57',3.4,mui='cuoi',dut=None if that else True)
    r=h.co
    for n,p,dx,dy in(('A',(-d,0),0,r),('B',B,0,-r),("A'",(da,0),0,-r if ha<0 else r),("B'",B1,0,r if ha<0 else -r)):x,y=P(*p);h.chu_tranh(x,y,n,[(0,dy*.9,'giua'),(0,-dy*.9,'giua'),(12,dy*.7,'trai'),(-12,dy*.7,'phai'),(12,-dy*.7,'trai')]);h.moc[n]=(x,y)
    for n,x in((('F',-f),("F'",f)) if loai=='hoi_tu' else (("F'",-f),('F',f))):
        q=P(x,0);h.tron(*q,4.2,DEN,DEN,1);h.chu_tranh(*q,n,[(0,r*.95,'giua'),(0,-r*.95,'giua'),(8,-r*.95,'trai'),(-8,r*.95,'phai')]);h.moc[n]=q
    h.chu_tranh(0,0,'O',[(-9,r*.9,'phai'),(-9,-r*.9,'phai'),(9,-r*.9,'trai')]);h.moc['O']=(0,0);h.nhac.append(f'ảnh {"thật" if that else "ảo"}, d\' = {vn(da)}, chiều cao ảnh {vn(abs(ha))}, {"ngược" if ha<0 else "cùng"} chiều vật')
# ---------------- ĐỊA
def _cung(cx,cy,r,a,b):
    p=lambda g:(cx+r*math.cos(math.radians(g)),cy+r*math.sin(math.radians(g)));return p(a),p(b),1 if abs(b-a)>180 else 0
@kieu
def bieu_do(h,k):
    """biểu đồ cột, đường, cột kết hợp đường (khí hậu), tròn. Vẽ đúng số liệu đã ghi, không làm tròn"""
    dang=k.get('dang','cot');B=[h.dam,'#F2994A','#4DB06A','#8E5BB5','#EF6A5B','#F2C94C','#5FB4C9','#A08060']
    if dang=='tron':
        S=k.get('so_lieu') or [];t=sum(float(q[1]) for q in S)
        if not S:raise LoiVe('biểu đồ tròn cần "so_lieu": [["Nitơ", 78.1], ...]')
        dv=k.get('don_vi','%')
        if dv=='%' and abs(t-100)>.05:_l(h,f'các phần cộng lại bằng {vn(t)}%, không phải 100%')
        r=k.get('ban_kinh',130);g=-90
        for i,q in enumerate(S):
            v=float(q[1]);m=q[2] if len(q)>2 else B[i%len(B)];e=g+360*v/t;p,z,l=_cung(0,0,r,g,e)
            if v>0:h.ve(f'M0 0 L{p[0]} {p[1]} A{r} {r} 0 {l} 1 {z[0]} {z[1]} Z' if v/t<.9999 else f'M{-r} 0 A{r} {r} 0 1 1 {r} 0 A{r} {r} 0 1 1 {-r} 0 Z',m,'#FFFFFF',2,tinh=False)
            g=e
        x=r+42;y=-(len(S)-1)*h.co*.85
        for i,q in enumerate(S):m=q[2] if len(q)>2 else B[i%len(B)];h.hop(x,y-10,20,20,m,None,0,4);h.chu(x+32,y,f'{q[0]}: {vn(float(q[1]))}'+('%' if dv=='%' else ' '+dv),canh='trai');y+=h.co*1.7
        return
    N=k.get('nhom') or [];C=k.get('cot') or [];D=k.get('duong') or []
    if not N or not(C or D):raise LoiVe('biểu đồ cần "nhom" (tên từng cột) và "cot" hoặc "duong"')
    for q in C+D:
        if len(q.get('so') or [])!=len(N):raise LoiVe(f'"{q.get("ten")}" có {len(q.get("so") or [])} số, cần {len(N)} số')
    W,H=k.get('rong',max(480,len(N)*48)),k.get('cao',270);hai=bool(C and D and k.get('hai_truc',True))
    def truc(Q,t,ben):
        V=[float(v) for q in Q for v in q['so']];a,b=min(0,min(V)),max(0,max(V));t=t or {};s=t.get('buoc') or _buoc((b-a) or 1);a=t.get('tu',math.floor(a/s+1e-9)*s);b=t.get('den',math.ceil(b/s-1e-9)*s)
        if max(V)>b+1e-9 or min(V)<a-1e-9:raise LoiVe(f'trục {ben} từ {a} đến {b} không chứa hết số liệu')
        return a,b,s,(lambda v:H-(v-a)/(b-a)*H)
    trai=C if C else D;a,b,s,Y=truc(trai if hai else C+D,k.get('truc_trai'),'trái')
    if a>0 and C:_l(h,'trục của biểu đồ cột phải bắt đầu từ 0')
    n=math.floor((b-a)/s+1e-9)
    for i in range(n+1):
        v=a+i*s;h.duong([(0,Y(v)),(W,Y(v))],'#DDE3EA',1,tinh=False);h.chu(-10,Y(v),vn(v,_le(s)),canh='phai')
    if hai:
        a2,b2,s2,Y2=truc(D,k.get('truc_phai'),'phải')
        for i in range(math.floor((b2-a2)/s2+1e-9)+1):h.chu(W+10,Y2(a2+i*s2),vn(a2+i*s2,_le(s2)),canh='trai')
        h.duong([(W,0),(W,H)],DEN,2)
    else:Y2=Y
    w=W/len(N);u=w*.68/max(1,len(C))
    so_=k.get('hien_so',len(N)*max(1,len(C))<=8)
    for i,q in enumerate(C):
        m=q.get('mau') or B[i%8]
        for j,v in enumerate(q['so']):
            x=j*w+w*.16+i*u;y=Y(float(v));z=Y(0);h.hop(x+1,min(y,z),u-2,abs(z-y) or .5,m,None,0)
            if so_:h.chu(x+u/2,min(y,z)-h.co*.62,vn(float(v)))
    for i,q in enumerate(D):
        m=q.get('mau') or (h.nhan_manh if C else B[i%8]);P=[(j*w+w/2,Y2(float(v))) for j,v in enumerate(q['so'])]
        if len(P)>1:h.duong(P,m,3,tinh=not C)
        for (x,y),v in zip(P,q['so']):
            h.tron(x,y,4.8,m,'#FFFFFF',1.2)
            if k.get('hien_so') and not C:h.chu(x,y-h.co*.85,vn(float(v)))
    h.duong([(0,0),(0,H)],DEN,2);h.duong([(0,Y(0) if a<=0 else H),(W,Y(0) if a<=0 else H)],DEN,2)
    dai=max(h.kich(str(t))[0] for t in N)>w-6
    for j,t in enumerate(N):h.chu(j*w+w/2,H+h.co*.5,str(t),rong=w-6 if dai else None,doc='tren')
    y=-h.co*1.7
    if k.get('ten_trai'):h.chu(0,y,k['ten_trai'],canh='giua')
    if k.get('ten_phai') and hai:h.chu(W,y,k['ten_phai'],canh='giua')
    if not k.get('ten_trai') or hai and not k.get('ten_phai'):_l(h,'biểu đồ thiếu đơn vị trên trục: ghi "ten_trai"'+(' và "ten_phai"' if hai else '')+', ví dụ "mm"')
    if len(C)+len(D)>1:
        _,_,_,yb=h.B;T=[(q,q.get('mau') or B[i%8],0) for i,q in enumerate(C)]+[(q,q.get('mau') or (h.nhan_manh if C else B[i%8]),1) for i,q in enumerate(D)];ww=[h.kich(q['ten'])[0]+62 for q,_,_ in T];x=(W-sum(ww))/2;y=yb+h.co*1.1
        for (q,m,l),v in zip(T,ww):
            if l:h.duong([(x,y),(x+28,y)],m,3);h.tron(x+14,y,4.8,m,'#FFFFFF',1.2)
            else:h.hop(x+4,y-9,20,18,m,None,0,3)
            h.chu(x+36,y,q['ten'],canh='trai');x+=v
@kieu
def lop(h,k):
    """các lớp xếp chồng (đất, khí quyển) hoặc các lớp đồng tâm (Trái Đất). "ti_le": true thì bề dày vẽ đúng theo số"""
    L=k.get('lop') or [];ti=k.get('ti_le')
    if len(L)<2:raise LoiVe('"lop" cần ít nhất hai lớp, mỗi lớp {"ten": ..., "day": ..., "mau": ..., "ghi": ...}')
    if ti and any(not isinstance(q.get('day'),(int,float)) or q['day']<=0 for q in L):raise LoiVe('"ti_le": true thì lớp nào cũng cần "day" là số')
    B=['#CFE8FF','#A9D3F5','#F7D794','#F5B971','#E98B6D','#C96A54'];H=k.get('cao',340);t=sum(q['day'] for q in L) if ti else 0;C=[H*q['day']/t if ti else H/len(L) for q in L];W=k.get('rong',300)
    if not ti:h.nhac.append('bề dày các lớp KHÔNG theo tỉ lệ. Nên ghi điều này trong chú thích ảnh')
    G=[]
    if k.get('dang','ngang')=='ngang':
        y=0
        for i,(q,c) in enumerate(zip(L,C)):h.hop(0,y,W,c,q.get('mau') or B[i%6],'#FFFFFF',1.5);G.append((W,y+c/2,q));h.moc[f'lop{i+1}']=(W/2,y+c/2);h.moc[f'ranh{i+1}']=(0,y+c);y+=c
        h.hop(0,0,W,H,None,DEN,2)
        for i,(x,yy,q) in enumerate(G):
            if C[i]>h.co*1.3 and h.kich(q['ten'],dam=True)[0]<W-20:h.chu(W/2,yy,q['ten'],dam=True,mau=MUC if tuong_phan(q.get('mau') or B[i%6],MUC)>4.5 else '#FFFFFF')
            else:q['_ngoai']=1
        G=[(x,yy,(q['ten'] if q.get('_ngoai') else '')+(': ' if q.get('_ngoai') and q.get('ghi') else '')+(q.get('ghi') or '')) for x,yy,q in G]
    else:                       # đồng tâm, lớp đầu là lớp ngoài cùng, cắt hình quạt
        r=H;g=k.get('goc',70);a,b=-90-g/2,-90+g/2
        for i,(q,c) in enumerate(zip(L,C)):
            p,z,_=_cung(0,0,r,a,b);h.ve(f'M0 0 L{p[0]} {p[1]} A{r} {r} 0 0 1 {z[0]} {z[1]} Z',q.get('mau') or ['#8D6E4F','#E98B6D','#F5B971','#F7D794','#FFF1C1'][i%5],'#FFFFFF',1.5,tinh=False);m=r-c/2;e=math.radians(b);G.append((m*math.cos(e),m*math.sin(e),q['ten']+(': '+q['ghi'] if q.get('ghi') else '')));h.moc[f'lop{i+1}']=(0,-m);r-=c
        p,z,_=_cung(0,0,H,a,b);h.ve(f'M0 0 L{p[0]} {p[1]} A{H} {H} 0 0 1 {z[0]} {z[1]} Z',None,DEN,2)
    G=[q for q in G if q[2]];rc=k.get('rong_ghi',280);x=max([q[0] for q in G] or [0])+46;y=-1e9
    for gx,gy,s in G:
        c=h.kich(s,rong=rc)[1];yy=max(gy,y+c/2+5);h.duong([(gx,gy),(x-22,yy),(x-8,yy)],DEN,1.6);h.tron(gx,gy,3,DEN,DEN,1);h.chu(x,yy,s,canh='trai',rong=rc);y=yy+c/2
# ---------------- SƠ ĐỒ
@kieu
def so_do(h,k):
    """sơ đồ: "chuoi" (nối tiếp), "vong" (chu trình), "nhanh" (phân nhánh)"""
    dang=k.get('dang','chuoi');rg=k.get('rong_o',180)
    def o(s):w,c=h.kich(s,rong=rg-24);return max(w+26,k.get('rong_toi_thieu',90)),c+18
    def ve(x,y,s,w,c,cap=0):
        n,v,m=((h.dam,h.dam,'#FFFFFF') if tuong_phan(h.dam,'#FFFFFF')>4.5 else ('#24476B','#24476B','#FFFFFF')) if cap==0 else (h.nhat,h.vien,MUC);h.hop(x-w/2,y-c/2,w,c,n,v,2,10);h.chu(x,y,s,rong=rg-24,mau=m);h.moc[tron(s)]=(x,y)
    if dang=='nhanh':
        ng=k.get('huong','ngang')=='ngang';kc=k.get('khoang',18);kx=k.get('khoang_cap',56)
        def dung(n):
            n=n if isinstance(n,dict) else {'ten':n};w,c=o(n['ten']);C=[dung(q) for q in n.get('con') or []];b=sum(q['b'] for q in C)+kc*max(0,len(C)-1);return dict(s=n['ten'],w=w,c=c,C=C,b=max(b,c if ng else w))
        G=dung({'ten':k['goc'],'con':k.get('con')} if k.get('goc') else {});cap={}
        def do(n,l=0):
            cap[l]=max(cap.get(l,0),n['w'] if ng else n['c']);[do(q,l+1) for q in n['C']]
        do(G);vt=lambda l:sum(cap[i]+kx for i in range(l))+cap[l]/2
        def dat(n,l,b0):
            p=(vt(l),b0+n['b']/2) if ng else (b0+n['b']/2,vt(l));t=b0+(n['b']-(sum(q['b'] for q in n['C'])+kc*max(0,len(n['C'])-1)))/2
            for q in n['C']:
                z=dat(q,l+1,t);t+=q['b']+kc
                if ng:x=p[0]+n['w']/2;e=z[0]-q['w']/2;m=vt(l)+cap[l]/2+kx/2;h.duong([(x,p[1]),(m,p[1]),(m,z[1]),(e,z[1])],DEN,2.2,mui='cuoi' if k.get('mui') else None)
                else:y=p[1]+n['c']/2;e=z[1]-q['c']/2;m=vt(l)+cap[l]/2+kx/2;h.duong([(p[0],y),(p[0],m),(z[0],m),(z[0],e)],DEN,2.2,mui='cuoi' if k.get('mui') else None)
            ve(*p,n['s'],n['w'],n['c'],min(l,1));return p
        dat(G,0,0);return
    M=[q if isinstance(q,list) else [q] for q in k.get('muc') or []]          # [chữ, chữ trên mũi tên đi tới ô sau]
    if len(M)<2:raise LoiVe('so_do cần "muc" có ít nhất hai ô')
    K_=[o(q[0]) for q in M];mt=k.get('mau_mui') or h.nhan_manh
    if dang=='chuoi':
        ng=k.get('huong','ngang')=='ngang';p=0;c=[]
        for q,(w,cc) in zip(M,K_):
            ve(*((p+w/2,0) if ng else (0,p+cc/2)),q[0],w,cc,1);e=p+(w if ng else cc)
            if q is not M[-1]:
                nh=q[1] if len(q)>1 else '';d=max(52,h.kich(nh)[0]+26) if ng and nh else 52
                if ng:h.duong([(e+5,0),(e+d-5,0)],mt,3,mui='cuoi');nh and h.chu(e+d/2,-h.co*.95,nh)
                else:h.duong([(0,e+5),(0,e+d-5)],mt,3,mui='cuoi');nh and h.chu(14,e+d/2,nh,canh='trai')
                p=e+d
        return
    if dang!='vong':raise LoiVe('"dang" của so_do: "chuoi", "vong" hoặc "nhanh"')
    n=len(M);rx,ry=k.get('ban_kinh',[170,120]);G=[math.radians(-90+360*i/n) for i in range(n)]
    while True:
        P=[(rx*math.cos(g),ry*math.sin(g)) for g in G]
        if all(abs(P[i][0]-P[j][0])>(K_[i][0]+K_[j][0])/2+34 or abs(P[i][1]-P[j][1])>(K_[i][1]+K_[j][1])/2+38 for i in range(n) for j in range(i)) or rx>900:break
        rx*=1.06;ry*=1.06
    for i in range(n):
        j=(i+1)%n;a,b=G[i],G[j] if j else G[0]+2*math.pi;X=[(rx*math.cos(a+(b-a)*t/120),ry*math.sin(a+(b-a)*t/120)) for t in range(121)]
        ngoai=lambda p,c,s:abs(p[0]-c[0])>s[0]/2+6 or abs(p[1]-c[1])>s[1]/2+6
        Z=[p for p in X if ngoai(p,P[i],K_[i]) and ngoai(p,P[j],K_[j])]
        if len(Z)<8:_l(h,f'mũi tên từ "{M[i][0]}" quá ngắn, tăng "ban_kinh"');continue
        h.duong(Z[::4]+([Z[-1]] if (len(Z)-1)%4 else []),mt,3,mui='cuoi',cong=True)
        if len(M[i])>1 and M[i][1]:
            m=(a+b)/2;x,y=rx*math.cos(m),ry*math.sin(m);cs,sn=math.cos(m),math.sin(m);w,c=h.kich(M[i][1],rong=k.get('rong_nhan',170));h.chu(x+cs*(w/2+22),y+sn*(c/2+16),M[i][1],rong=k.get('rong_nhan',170))
    for q,p,s in zip(M,P,K_):ve(*p,q[0],*s,1)
    if k.get('tam'):h.chu(0,0,k['tam'],dam=True,rong=rx*1.1)
