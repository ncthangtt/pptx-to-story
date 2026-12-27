"""Phân cấp nội dung trên slide: ý chính, ý nhánh có đường nối, trọng tâm (công thức hay kết quả chính), kết luận, sơ đồ tổng kết.
Các trường của khối dùng ở đây (xem KE_HOACH.md): bac, trong_tam, trong_tam_nen, suy_ra, mau, the, so. Trường của slide: tam."""
import re
import cong_thuc
from dung import *
BAC=('chinh','nhanh','dan')
MAU={'cam':'C2560A','do':'B3261E','luc':'2B7F50','xanh':'2468C8','tim':'6D3FB0'}
RIENG=('bac','trong_tam','suy_ra','mau','the','so')
G_=16;NOI=34;CHAT=[False]            # khoảng hở thường, khoảng hở có đường nối
def co(b):return any(b.get(t) for t in RIENG)
def soat(n,b,mau=False):
    L=[];chu=lambda x:isinstance(x,str) and x.strip()
    if b.get('bac') is not None and b['bac'] not in BAC:L.append(f'{n}: "bac" là một trong {", ".join(BAC)}')
    if b.get('mau') is not None and b['mau'] not in MAU:L.append(f'{n}: "mau" là một trong {", ".join(MAU)}')
    if b.get('trong_tam_nen') not in(None,'dam','nhat'):L.append(f'{n}: "trong_tam_nen" là "dam" hoặc "nhat"')
    for t in('trong_tam','the','so'):
        if b.get(t) is not None and not chu(b[t]):L.append(f'{n}: "{t}" phải là chữ')
    if b.get('suy_ra') and not(b.get('trong_tam') and b.get('chu')):L.append(f'{n}: "suy_ra" cần có cả "chu" và "trong_tam"')
    if (any(b.get(t) for t in RIENG if t not in('mau','so')) if mau else co(b)) and (b.get('bang') or not b.get('chu')):L.append(f'{n}: bac, trong_tam, mau, the, so chỉ dùng cho khối có "chu", không dùng cho bảng hay khối chỉ có ảnh')
    if co(b) and isinstance(b.get('anh'),list) and len(b['anh'])>1:L.append(f'{n}: khối có phân cấp chỉ kèm được một ảnh')
    if b.get('ket') and b.get('bac'):L.append(f'{n}: đã là "ket" thì không ghi "bac"')
    return L
def phang_lang(S):
    """slide có từ ba khối chữ ngang hàng, không khối nào nổi hơn: cần người nghĩ xem ý nào là chính"""
    B=S.get('khoi') or [];return S.get('kieu')=='noi_dung' and not S.get('tam') and not S.get('bo_cuc') and len(B)>=3 and all(b.get('chu') for b in B) and not any(co(b) or b.get('ket') or b.get('nhan') or b.get('nen') for b in B)
class Bac:
    """phần đo và vẽ của khối có phân cấp. k là Khoi trong ke_hoach.py"""
    def __init__(p,k):
        b=k.b;p.k=k;p.s=k.s;p.bac=b.get('bac');p.tt=b.get('trong_tam');p.suy=bool(b.get('suy_ra'));p.the=b.get('the');p.so=b.get('so');p.mau=MAU[b['mau']] if b.get('mau') else None
        p.dam=b.get('trong_tam_nen',('nhat' if p.bac=='nhanh' else 'dam'))=='dam';p.rong_tt=0;p.cung=[]
        if p.tt:
            c=p._cao_tt(900);w=60
            while w<900 and (p._cao_tt(w)>c+1 or cong_thuc.co([p.tt]) and cong_thuc.dan(p.s,[p.tt],w,*p.s.M['than'],b=True)[2]):w+=10
            p.rong_tt=w+44
    def _cao_tt(p,w):return p.s.cao([p.tt],w,b=True)
    def _le(p):return 0 if p.bac=='dan' else 20+(8 if p.mau else 0),0 if p.bac=='dan' else 20
    def bo(p,w):
        """chia chỗ trong khối rộng w: kiểu xếp và chiều cao từng phần"""
        k=p.k;a,b=p._le();W=w-a-b-(32 if p.so else 0);o=dict(W=W,kieu='doc',tt=0,the=0,anh=0)
        if p.tt:
            if p.suy:
                f=max([p.rong_tt,w*.36]+p.cung)
                if w-f-72>=200:o.update(kieu='suy',f=f,W=w-f-72-a-b-(32 if p.so else 0))
            elif w>=560 and p.rong_tt<=w*.5 and not k.anh:
                f=max(p.rong_tt,190);o.update(kieu='ngang',f=f,W=W-f-18)
            o['tt']=p._cao_tt((o['f'] if o['kieu']!='doc' else W)-20)+(20 if '{' in p.tt and '|' in p.tt else 24)
        o['chu']=k._cao(k.chu,o['W'])
        if p.the:f,pt=p.s.M['than'];o['the']=p.s.cao([p.the],W-30,b=True)+12
        return o
    def do(p,w,ep=1):
        k=p.k;o=p.bo(w);v=4 if p.bac=='dan' else 14 if CHAT[0] else 24
        if o['kieu']!='doc':h=max(o['chu']+v,o['tt']+(20 if o['kieu']=='ngang' else 0))
        else:h=o['chu']+v+(o['tt']+10 if o['tt'] else 0)+(o['the']+10 if o['the'] else 0)
        if o['kieu']!='doc' and o['the']:h+=o['the']+10
        if k.anh:h+=k._anh_cao(w,120*ep)
        return max(h,56 if p.bac!='dan' else 0)
    def _tt(p,l,t,r,b):
        M=p.s.M;return [p.s.the(l,t,r,b,M['nhan'] if p.dam else M['nhat'],None if p.dam else M['nhan'],2,bong=False),p.s.tb(l+10,t,r-l-20,[p.tt],h=b-t,va='m',b=True,mau='lt1,00' if p.dam else 'dk1,00',align='Center')]
    def ve(p,giay,l,t,r,b,moc=None):
        k=p.k;s=p.s;M=s.M;o=p.bo(r-l);a,ph=p._le();chinh=p.bac=='chinh';it=[]
        t0=t;t+=k.ho();rk=r if o['kieu']!='suy' else r-o['f']-72
        if p.bac!='dan':it.append(s.the(l+(16 if p.so else 0),t,rk,b,M['nhat'] if chinh or k.ket or k.b.get('nen')=='nhat' else None,M['nhan'] if chinh or k.ket else None,2,bong=not(chinh or k.ket)))
        if p.mau:it.append(s.thanh(l+(16 if p.so else 0),t+14,l+7+(16 if p.so else 0),b-14,p.mau))
        le=0 if p.bac=='dan' else 7 if CHAT[0] else 12;x=l+a;y=t+le+(12 if k.nhan_ngoai else 0);d=b-le;W=o['W']
        if p.so:it+=s.sotron(l+18,(t+b)/2 if not k.anh else y+20,p.so,d=40);x+=32
        if k.anh:
            c=k._ct_cao(r-l);ha=d-y-o['chu']-8-(o['tt']+10 if o['tt'] else 0)-(o['the']+10 if o['the'] else 0);it+=k._ve_anh(l+12,y,r-12,y+ha);y+=ha+8
        if o['the']:
            f,pt=M['than'];tw=min(layout(doc([p.the],fam=f,pt=pt,b=True),2000)[1][0][0][1]+44,rk-l-24);xg=(l+rk)/2
            it+=[s.the(xg-tw/2,d-o['the'],xg+tw/2,d,p.mau or M['nhan'],bo=o['the']/2,bong=False),s.tb(xg-tw/2+6,d-o['the'],tw-12,[p.the],h=o['the'],va='m',b=True,mau='lt1,00',align='Center')];d-=o['the']+10
        dong=len(k._dong(W));giua=chinh or k.ket or k.anh and p.bac=='nhanh' or not p.so and not p.mau and p.bac!='dan' and o['kieu']!='ngang' and not any(isinstance(q,tuple) for q in k.chu) and (k.anh or dong<=2 or len(k.chu)==dong and o['kieu']=='suy')
        if o['kieu']=='ngang' and chinh or any(isinstance(q,tuple) for q in k.chu):giua=False           # có gạch đầu dòng thì canh trái
        if o['tt']:
            if o['kieu']=='doc':
                f=min(max(p.rong_tt+20,min(W,240)),W);xg=x+W/2;it+=p._tt(xg-f/2,d-o['tt'],xg+f/2,d);d-=o['tt']+10
            elif o['kieu']=='ngang':h=min(d-y+8,o['tt']+14);g=(y+d)/2;it+=p._tt(r-ph-o['f']+6,g-h/2,r-ph+6,g+h/2)
            else:g=(t+b)/2;it.append(s.muiten(rk+13,g-16,rk+59,g+16,M['nhan']));it+=p._tt(r-o['f'],t,r,b)
        it.append(s.tb(x,y-4,W,k.chu,h=d-y+8,va='m',align='Center' if giua else 'Left'))
        if k.nhan_ngoai:it+=k._nhan(l,t,rk)
        s.nhom(giay,*it,moc=moc)
def nhom_hang(B):
    """gom khối thành các dải từ trên xuống: ('mot',[k]) chiếm cả hàng, ('nhanh',[...]) chung một hàng, ('vung',[...]) để máy tự xếp"""
    H=[]
    for k in B:
        q=k.b.get('bac');loai='nhanh' if q=='nhanh' else 'mot' if q in('chinh','dan') or k.ket or k.b.get('suy_ra') else 'vung'
        if loai!='mot' and H and H[-1][0]==loai:H[-1][1].append(k)
        else:H.append((loai,[k]))
    o=[]
    for loai,K in H:
        if loai=='nhanh' and len(K)>4:
            m=(len(K)+1)//2;o+=[(loai,K[:m]),(loai,K[m:])]
        else:o.append((loai,K))
    return o
def dan(s,B,L,T,R,Bt,dan_vung,ep=None):
    """dàn các dải. Trả về (điểm phạt, [(khối,l,t,r,b)], số px thiếu, đường nối)"""
    H=nhom_hang(B);W=R-L;n=len(H);suy=[k for k in B if k.b.get('suy_ra')]
    for k in suy:k.cap.cung=[q.cap.rong_tt for q in suy]       # các bước suy ra thẳng cột với nhau
    can=[];muon=[]
    noi=[i>0 and H[i][0]=='nhanh' and len(H[i][1])>1 and len(H[i-1][1])==1 and H[i-1][1][0].b.get('bac')!='dan' for i in range(n)]
    def mot(loai,K,l,t,r,b):
        if loai=='nhanh':
            m=(r-l-16*(len(K)-1))/len(K);h=max(k.do(m) for k in K);return sum(k.hep(m) for k in K),[(k,l+j*(m+16),t,l+j*(m+16)+m,b) for j,k in enumerate(K)],max(0,h-(b-t))
        e=ep if isinstance(ep,str) and any(k.loai=='anh' for k in K) and any(k.loai!='anh' for k in K) else None;return dan_vung(s,K,l,t,r,b,e)
    for i,(loai,K) in enumerate(H):
        w=W
        if loai=='mot':h=K[0].do(w);can.append(h);muon.append(min(h*1.12,h+14) if not K[0].anh else K[0].dep(w))
        else:
            h=mot(loai,K,L,0,L+w,0)[2];can.append(h);m=(w-16*(len(K)-1))/len(K)
            muon.append(max(k.dep(m) if k.anh else min(k.do(m)*1.2,k.do(m)+24) for k in K) if loai=='nhanh' else max(h*1.15,410 if any(k.loai=='anh' for k in K) else 0))
    ho=[0]+[(26 if CHAT[0] else NOI) if noi[i] else 10 if CHAT[0] else G_ for i in range(1,n)];du=Bt-T-sum(can)-sum(ho);thieu=max(0,-du)
    them=[max(0,m-c) for m,c in zip(muon,can)];tm=sum(them) or 1;q=min(1,max(0,du)/tm);can=[c+x*q for c,x in zip(can,them)];con=max(0,du-tm*q)
    if n>1:g=min(10,con/(n-1));ho=[0]+[x+g for x in ho[1:]];con-=g*(n-1)
    y=T+min(con/2,14);o=[];N=[];P=0
    for i,(loai,K) in enumerate(H):
        y+=ho[i];r=R
        if loai=='mot':z=[(K[0],L,y,r,y+can[i])]
        else:
            p,z,_=mot(loai,K,L,y,r,y+can[i])[:3];P+=p
            if loai=='nhanh':z=[(k,l,y,rr,y+can[i]) for k,l,_,rr,_ in z]
        if noi[i]:N.append((z[0][0],o[-1],[(a+c)/2 for _,a,_,c,_ in z],y))
        o+=z;y=max(c[4] for c in z)
    if tm>1:P+=(1-q)*8                                # khối phải co lại thì kém thoáng hơn
    return P,o,thieu,N
def ve_noi(s,giay,cha,X,y1):
    """đường nối từ khối cha xuống giữa các khối con"""
    k,l,t,r,b=cha;xg=(l+r)/2 if not k.b.get('suy_ra') else l+80;y=(b+y1)/2;mau='#'+s.M['nhan'];X=sorted(X);n=lambda *a:s.net_cheo(*a,2.5,mau)
    s.nhom(giay,n(xg,b,xg,y),n(min(X+[xg]),y,max(X+[xg]),y),*[n(x,y,x,y1) for x in X])
def so_do(s,B,tam,T,Bt,den=None):
    """sơ đồ tổng kết: chủ đề ở giữa, 2 đến 6 ý hai bên. den: vùng của nhân vật ở góc, tránh được mà vẫn ở giữa slide thì tránh"""
    cham=lambda V:den and any(r>den[0]-6 and b>den[1]-6 for _,_,_,r,b in V);PA=[]
    for D in (Bt,den[1]-8) if den else (Bt,):
        PA+=[q for q in(f(s,B,tam,T,D,1020) for f in(_bon_goc,_hai_ben)) if q]
    thieu,V,ve=min(PA,key=lambda q:(max(0,q[0]),bool(cham(q[1]))))
    if thieu>0:s.warn.append((f'CHẬT: thiếu {thieu:.0f}px chiều cao, bớt chữ (không tự thu nhỏ cỡ chữ)',s.ten))
    ve()
NHO=28                                             # phần nhãn BÀI <số> nhô lên khỏi ô giữa
def _o_giua(s,tam,w):
    """chữ ở ô giữa sơ đồ: nhãn BÀI <số> nền vàng viền trắng gối lên mép trên của ô, tên bài ở trong ô. Trả về (chiều cao ô, bề ngang nhãn, hàm tạo theo mép trái chữ và mép trên ô)"""
    f,pt=s.M['dau'];K=dict(font=f,b=True,align='Center');so=re.search(r'B0*(\d+)$',s.B.ma);so='BÀI '+so[1] if so else ''
    ten=re.sub(r'^\s*bài\s+\d+\s*[.:–-]?\s*','',tam,flags=re.I) or tam;tr=2*28+8-NHO if so else 16;h=s.cao(ten,w,pt=pt,ls=26,**K);rn=min(w+4,layout(doc([so],fam=f,pt=pt+4,b=True),2000)[1][0][0][1]+44) if so else 0
    def ve(l,t):
        o=[s.tb(l,t+tr,w,ten,h=h+2,pt=pt,ls=26,mau='lt1,00',**K)]
        if so:
            xg=l+w/2;q=s.tb(xg-rn/2,t-NHO+4,rn,so,h=54,va='m',pt=pt+4,mau=s.M['mau_dau'],**K);q.set('name','So bai');o+=[s.the(xg-rn/2,t-NHO,xg+rn/2,t-NHO+56,'FFD84D','FFFFFF',4,bo=28),q]
        return o
    return tr+h+16,rn,ve
def _bon_goc(s,B,tam,T,Bt,R):
    """3 hoặc 4 ý: chủ đề nằm giữa hai hàng, mỗi góc một ý. Trả về (px thiếu, vị trí, hàm vẽ) hoặc None"""
    M=s.M;f,pt=M['dau'];n=len(B)
    if n not in(3,4):return None
    xg0=(60+R)/2;w=min(430,(R-60-100)/2);mau='#'+M['nhan'];net=lambda *a:s.net_cheo(*a,2.5,mau);rt=min(520,max(300,layout(doc([tam],fam=f,pt=pt,b=True),2000)[1][0][0][1]+70));ht,rn,chu=_o_giua(s,tam,rt-40);nho=NHO if rn else 0;lx=max(40,rn/2+18);co_=(Bt-T-ht-nho-28)/2
    H=[k.do(w) for k in B];h1,h2=max(H[:2]),max(H[2:])
    if h1+h2>2*co_:return None
    g=min(50,(2*co_-h1-h2)/2);h1+=g;h2+=g;y0=T+(2*co_-h1-h2)/2;yt=y0+h1+14+nho;yb=yt+ht;y2=yb+14;V=[]
    for i,k in enumerate(B):
        l=60+(i%2)*(R-60-w) if not(n==3 and i==2) else xg0-w/2;t,b=(y0,y0+h1) if i<2 else (y2,y2+h2);V.append((k,l,t,l+w,b))
    def ve():
        s.nhom(.3,s.the(xg0-rt/2,yt,xg0+rt/2,yb,M['nhan'],'FFFFFF',4,bo=min(30,ht/2)),*chu(xg0-rt/2+20,yt))
        for i,(k,l,t,r,b) in enumerate(V):
            xg=xg0-lx if i%2==0 else xg0+lx;y=(t+k.ho()+b)/2
            s.nhom(1+i,*([net(xg0,yb,xg0,y2+k.ho())] if n==3 and i==2 else [net(xg,min(y,yt),xg,max(y,yt)) if i<2 else net(xg,yb,xg,y),net(r,y,xg,y) if i%2==0 else net(xg,y,l,y)]));k.ve(1+i,l,t,r,b)
    return 0,V,ve
def _hai_ben(s,B,tam,T,Bt,R):
    """chủ đề ở giữa, các ý thành hai cột trái phải"""
    M=s.M;f,pt=M['dau'];n=len(B)
    tr=B[:(n+1)//2];ph=B[(n+1)//2:];w=min(376,max([350]+[layout(doc([k.nhan],fam=f,pt=pt,b=True),2000)[1][0][0][1]+68 for k in B if k.nhan]));w=min(w,(R-60-190)/2);xt,xp=60,R-w;q=(R-60-2*w)*.13;gt,gp=60+w+q,R-w-q;mau='#'+M['nhan'];net=lambda *a:s.net_cheo(*a,2.5,mau)
    ht,rn,chu=_o_giua(s,tam,gp-gt-16);cy=(T+Bt+(NHO if rn else 0))/2;V=[];thieu=0
    for K,x in((tr,xt),(ph,xp)):
        if not K:continue
        h=[k.do(w) for k in K];du=Bt-T-sum(h)-18*(len(K)-1);thieu=max(thieu,-du)
        g=max(0,du)/len(K);c=min(g,60);y=T+(g-c)*len(K)/2
        for k,hh in zip(K,h):V.append((k,x,y,x+w,y+hh+c));y+=hh+c+18
    V.sort(key=lambda v:B.index(v[0]))
    def ve():
        s.nhom(.3,s.the(gt,cy-ht/2,gp,cy+ht/2,M['nhan'],'FFFFFF',4,bo=26),*chu(gt+8,cy-ht/2))
        for i,(k,l,t,r,b) in enumerate(V):
            y=(t+k.ho()+b)/2;xm=r+q/2 if l<300 else gp+q/2;ym=min(max(y,cy-ht/2+14),cy+ht/2-14)
            D=[net(r,y,gt,y) if l<300 else net(gp,y,l,y)] if abs(ym-y)<2 else [net(r,y,xm,y),net(xm,min(y,ym),xm,max(y,ym)),net(xm,ym,gt,ym)] if l<300 else [net(xm,y,l,y),net(xm,min(y,ym),xm,max(y,ym)),net(gp,ym,xm,ym)]
            s.nhom(1+i,*D);k.ve(1+i,l,t,r,b)
    return thieu,V,ve
