"""Thư viện bố cục mẫu. Slide ghi "bo_cuc": "<tên>", công cụ dàn các khối theo mẫu đó thay vì tự xếp thẻ.
Mẫu chỉ quyết định chỗ đặt, không đổi chữ. Mỗi khối vẫn là một nhóm riêng nên vẫn hiện theo lời đọc và sửa tay được trong Storyline.
Cách chọn mẫu và nguyên tắc: BO_CUC.md"""
import re,copy
import cong_thuc,phan_cap
from dung import *
LE=18                                                  # lề trái phải trong khung
ST=[(23,16),(21,12),(20,10),(18,9),(17,5)]                            # (giãn dòng, lề trên dưới): rộng rãi trước, chật mới ép lại; cỡ chữ không bao giờ đổi. Hai mức cuối chỉ dùng cho font có dòng cao sẵn như Mulish, mức cuối chỉ cho ma trận quá nhiều chữ
MO_TA={                                                # tên: (ít nhất, nhiều nhất số khối ở phần thân, dùng cho nội dung nào)
 'so_sanh':(2,4,'hai đến bốn đối tượng đặt cạnh nhau, mỗi khối có "nhan" là tên đối tượng'),
 'phan_loai':(2,4,'một ý bao trùm ("bac": "chinh" ở khối đầu) chia thành các loại, mỗi khối có "nhan"'),
 'ma_tran':(4,12,'so sánh theo nhiều tiêu chí: mỗi khối có "nhan" là cột và "tieu_chi" là hàng'),
 'buoc':(2,6,'quy trình, các bước có thứ tự, có mũi tên nối'),
 'the_y':(2,6,'các ý ngang hàng, không có thứ tự; có số thì ghi "so"'),
 'truoc_sau':(2,6,'trước và sau, nguyên nhân và kết quả: mỗi khối có "nhom" là một trong hai vế'),
 'hoi_tu':(2,8,'hai nhóm ý cùng dẫn tới một kết luận ở giữa: mỗi khối có "nhom", khối cuối có "ket"'),
 'nhom':(3,8,'các thẻ gom thành nhiều nhóm, mỗi khối có "nhom" là tên nhóm'),
 'dong_thoi_gian':(3,6,'mốc thời gian: "nhan" là năm hoặc giai đoạn'),
 'luoi_anh':(2,10,'nhiều ảnh, biểu tượng ngang hàng, mỗi khối một ảnh và chú thích'),
 'anh_chinh':(2,8,'ảnh, đồ thị, sơ đồ lớn một bên, các ý giải thích bên kia'),
 'vi_du':(2,7,'ví dụ có lời giải: khối đầu là đề, các khối sau là lời giải từng bước'),
 'cong_thuc':(2,5,'khối đầu có "trong_tam" là công thức chính, các khối sau là chú giải, điều kiện'),
 'chu_trinh':(3,6,'các giai đoạn lặp lại thành vòng')}
_ds=lambda x:x if isinstance(x,list) else [x] if x else []
def tach(B,lay=lambda k:getattr(k,'b',k)):
    """(khối đầu, thân, khối cuối): câu dẫn, ý bao trùm ở đầu và kết luận ở cuối luôn chiếm cả hàng"""
    B=list(B);i=0;j=len(B)
    while i<j and lay(B[i]).get('bac') in('chinh','dan'):i+=1
    while j>i and lay(B[j-1]).get('ket'):j-=1
    return B[:i],B[i:j],B[j:]
def soat(n,S):
    m=S.get('bo_cuc');L=[];B=S.get('khoi') or []
    for t in('nhom','tieu_chi'):
        if any(b.get(t) for b in B) and m not in(('ma_tran',) if t=='tieu_chi' else ('truoc_sau','hoi_tu','nhom')):L.append(f'{n}: "{t}" chỉ dùng với "bo_cuc": '+('"ma_tran"' if t=='tieu_chi' else '"truoc_sau", "hoi_tu", "nhom"'))
    if m is None:return L
    if m not in MO_TA:return L+[f'{n}: "bo_cuc" là một trong {", ".join(MO_TA)} (xem BO_CUC.md)']
    if S.get('kieu')!='noi_dung':return L+[f'{n}: "bo_cuc" chỉ dùng cho slide noi_dung']
    if S.get('tam') and m!='chu_trinh':L.append(f'{n}: đã có "tam" (sơ đồ tổng kết) thì không ghi "bo_cuc"')
    if isinstance(S.get('hang'),list):L.append(f'{n}: đã có "bo_cuc" thì không ghi "hang" dạng danh sách')
    dau,T,cuoi=tach(B);a,b,_=MO_TA[m]
    if not a<=len(T)<=b:L.append(f'{n}: bố cục "{m}" cần {a} đến {b} khối ở phần thân (không tính câu dẫn, ý chính ở đầu và kết luận ở cuối), đang có {len(T)}')
    if any(x.get('bang') for x in T):L.append(f'{n}: bảng không đặt trong bố cục "{m}" được. Bỏ "bo_cuc" hoặc để bảng ở slide xếp thường')
    can={'so_sanh':['nhan'],'phan_loai':['nhan'],'ma_tran':['nhan','tieu_chi'],'truoc_sau':['nhom'],'hoi_tu':['nhom'],'nhom':['nhom'],'dong_thoi_gian':['nhan'],'luoi_anh':['anh']}.get(m,[])
    for t in can:
        q=[i for i,x in enumerate(T,1+len(dau)) if not x.get(t)]
        if q:L.append(f'{n}: bố cục "{m}" cần "{t}" ở mọi khối phần thân, thiếu ở khối {", ".join(map(str,q))}')
    if m=='phan_loai' and not dau:L.append(f'{n}: bố cục "phan_loai" cần khối đầu có "bac": "chinh" là ý bao trùm. Không có thì dùng "so_sanh"')
    if m in('truoc_sau','hoi_tu') and len(dict.fromkeys(x.get('nhom') for x in T))!=2:L.append(f'{n}: bố cục "{m}" cần đúng hai "nhom"')
    if m=='hoi_tu' and (len(cuoi)!=1 or not cuoi[0].get('chu')):L.append(f'{n}: bố cục "hoi_tu" cần đúng một khối "ket" có chữ ở cuối, sẽ nằm giữa slide')
    if m=='anh_chinh' and not(any(_chi_anh(x) for x in T) and any(x.get('chu') for x in T)):L.append(f'{n}: bố cục "anh_chinh" cần ít nhất một khối chỉ có ảnh và một khối chữ')
    if m=='anh_chinh' and (sum(map(_chi_anh,T))>3 or any(x.get('chu') and x.get('anh') for x in T)):L.append(f'{n}: bố cục "anh_chinh" nhận tối đa ba khối ảnh, khối chữ không kèm ảnh')
    if m=='cong_thuc' and T and not T[0].get('trong_tam'):L.append(f'{n}: bố cục "cong_thuc" cần "trong_tam" ở khối đầu')
    if m=='vi_du' and T and not T[0].get('chu'):L.append(f'{n}: bố cục "vi_du" cần khối đầu là đề bài có "chu"')
    if m in('cong_thuc','vi_du') and any(not x.get('chu') for x in T[1:] if not(m=='vi_du' and _chi_anh(x))):L.append(f'{n}: các khối sau của bố cục "{m}" cần "chu"')
    return L
_chi_anh=lambda b:bool(b.get('anh')) and not b.get('chu')
NAM=re.compile(r'(?<!\d)([12]\d{3})(?!\d)|\bthế kỉ\b|\bTCN\b|^\s*(năm|tháng|ngày)\s+\d|\bgiai đoạn \d',re.I)
def goi_y(S,so=None):
    """đoán mẫu hợp nội dung. so: các vòng số vẽ trên PPT. Trả về (tên mẫu, lí do) hoặc None; không chắc thì None"""
    if S.get('kieu')!='noi_dung' or S.get('tam') or S.get('bo_cuc') or S.get('lop'):return None
    _,T,cuoi=tach(S.get('khoi') or []);n=len(T);nh=[b.get('nhan') or '' for b in T]
    if n<2 or any(b.get('bang') for b in T):return None
    if all(b.get('tieu_chi') for b in T):return 'ma_tran','hàng tiêu chí và cột đối tượng'
    if n>=3 and all(map(_chi_anh,T)) and n<=10:return 'luoi_anh',f'{n} ảnh ngang hàng'
    if 3<=n<=6 and all(NAM.search(x) for x in nh):return 'dong_thoi_gian','nhãn là các mốc thời gian'
    if n<=7 and re.match(r'(ví dụ|bài toán|đề bài|bài tập)',nh[0],re.I) and any(re.match(r'(bài |lời )?giải',x,re.I) for x in nh[1:]):return 'vi_du','có đề và lời giải'
    if T[0].get('trong_tam') and 2<=n<=5 and all(b.get('chu') and not b.get('anh') and not b.get('trong_tam') for b in T[1:]):return 'cong_thuc','một công thức chính và các chú giải'
    A=[b for b in T if _chi_anh(b)];C=[b for b in T if not _chi_anh(b)]
    if n==2 and len(A)==2 and all(nh):return 'so_sanh','hai ảnh có nhãn đặt cạnh nhau'
    if A and C and len(A)<=2 and n<=7 and not any(b.get('anh') for b in C):return 'anh_chinh','ảnh lớn kèm các ý giải thích'
    if A or not all(b.get('chu') for b in T):return None
    if so and n<=6 and all(b.get('so') for b in T):
        ngang=max(v.t for v in so)-min(v.t for v in so)<.05;dau=min(int(b['so']) for b in T)==1
        return ('buoc','PPT đánh số từ 1. Không phải trình tự thì đổi thành "the_y"') if ngang and dau and not all(nh) else ('the_y','các ý được đánh số. Là trình tự thì đổi thành "buoc"')
    if n==2 and all(nh):return 'so_sanh','hai nội dung có nhãn đặt cạnh nhau'
    if 3<=n<=4 and all(nh) or 3<=n<=6 and all(b.get('anh') for b in T):return 'the_y','các ý ngang hàng'
    return None
# ================================================================ viên gạch dựng
def gom(s,f):
    """chạy hàm vẽ nhưng lấy các vật ra thay vì gắn vào slide"""
    O=[];s.nhom=lambda g,*it,mo=True,moc=None:O.extend(it);s.mot=lambda g,x,mo=True,moc=None:O.append(x)
    try:f()
    finally:del s.nhom,s.mot
    return O
def mau_nhan(s,k,i=0,hai=False):
    """màu của một đối tượng: tên giống nhau thì cùng màu trong cả bài. hai: hai đối tượng đối nhau, mỗi bên một màu"""
    M=s.M;B=s.B;D=B.__dict__.setdefault('mau_ten',{});t=re.sub(r'[\W_]+',' ',(k.b.get('nhan') or k.b.get('nhom') or '').lower()).strip();t=re.sub(r'^(các|những) ','',t)
    if k.b.get('mau'):D[t]=phan_cap.MAU[k.b['mau']]
    if t and t in D:return D[t]
    m=M['nhan'] if not hai or i%2==0 else M.get('nhan2','B4530A')
    if t and hai:D[t]=m
    return m
class O:
    """ruột của một khối: chữ, ảnh, khung trọng tâm. Khung ngoài do bố cục vẽ"""
    def __init__(o,k):
        o.b=k.b;o.goc=k;o.k=type(k)(k.s,{t:v for t,v in k.b.items() if t not in('nhan','so','mau','bac','nhom','tieu_chi','moc','ket','nen')});o.s=k.s;o.i=0
    def chu_cao(o,w,st):return o.k._cao(o.k.chu,w,ls=st[0]) if o.k.chu else 0
    def dong(o,w):return len(o.k._dong(w-2*LE)) if o.k.chu else 0
    def cao(o,w,st,anh=112):
        """chiều cao ít nhất khi khung rộng w, tính cả lề"""
        k=o.k;W=w-2*LE
        if k.cap:return k.cap.do(w)-24+2*st[1]
        if not k.anh:return o.chu_cao(W,st)+2*st[1]
        if not k.chu:return anh+k._ct_cao(w)+2*st[1]
        d=o.chu_cao(W,st)+anh+k._ct_cao(W+24)+10+2*st[1]
        if len(k.anh)>1 or w<300:return d
        return min(d,*[max(o.chu_cao(W-W*q-16,st),anh+k._ct_cao(W*q+24))+2*st[1] for q in(.28,.34,.42,.5) if W-W*q-16>=150])
    def dep(o,w,st):
        """chiều cao để ảnh hiện đủ lớn"""
        k=o.k;c=o.cao(w,st)
        if not k.anh:return c+18
        cw=(w-2*LE-12*(len(k.anh)-1))/len(k.anh);h=max(cw/t for t in k.ti);return max(c,min(c-112+h,c+170))
    def ve(o,l,t,r,b,st,giua=True,tren=False):
        """giua: chữ canh giữa ngang. tren: chữ bắt đầu từ mép trên để các cột thẳng hàng"""
        k=o.k;s=o.s;l+=LE;r-=LE;t+=st[1];b-=st[1];W=r-l;al='Center' if giua else 'Left'
        if k.cap:
            it=gom(s,lambda:k.cap.ve(0,l-LE,t-st[1]+(12-min(12,st[1])),r+LE,b+st[1]));return it[1:]
        if not k.anh:return [s.tb(l,t-4,W,k.chu,h=b-t+4,va='t' if tren else 'm',align=al,ls=st[0])]
        if not k.chu:return k._ve_anh(l,t,r,b)
        uv=[]
        for q in(.28,.31,.34,.38,.42,.46,.5,.55,.6) if len(k.anh)==1 and W>264 else ():
            a=W*q
            if W-a-16<150 or o.chu_cao(W-a-16,st)>b-t+4:continue
            h=min(b-t-k._ct_cao(a+24),a/k.ti[0]);uv.append((h*h*k.ti[0]*1.1,a))
        hc=o.chu_cao(W,st);cw=(W-12*(len(k.anh)-1))/len(k.anh);h=b-t-hc-10-k._ct_cao(W+24)
        if h>40:uv.append((sum(min(h,cw/x)**2*x for x in k.ti),0))
        a=max(uv)[1] if uv else 0
        if a:return [s.tb(l,t-4,W-a-16,k.chu,h=b-t+4,va='m',align='Left',ls=st[0]),*k._ve_anh(r-a,t,r,b)]
        return [s.tb(l,t,W,k.chu,align=al,ls=st[0]),*k._ve_anh(l,t+hc+10,r,b)]
HS=42                                                  # cao của dải tiêu đề trên đầu thẻ
def dau_cao(s,x,w,le=10):
    f,pt=s.M['dau'];return max(HS,s.cao(x,w-2*le,font=f,pt=pt,b=True,ls=24,align='Center')+14)
def dai(s,l,t,r,b,x,mau,bo=14):
    """dải màu có chữ trắng, liền với mép trên của thẻ"""
    f,pt=s.M['dau'];e=s.the(l,t,r,b,mau,bo=bo,bong=False);c=e.find('rndC')
    for q in('rBL','rBR'):c.set(q,'0')
    return [e,s.tb(l+10,t,r-l-20,x,h=b-t,va='m',font=f,pt=pt,b=True,mau='lt1,00',align='Center',ls=24)]
def the_dau(s,o,l,t,r,b,hd,mau,st,giua,tren=False,nhe=False):
    """thẻ có dải tiêu đề màu"""
    it=[s.the(l,t,r,b)];x=o.b.get('nhan')
    if x:it+=[de_muc(s,x,r-l-2*LE,al='Center',l=l+LE,t=t+st[1])] if nhe else dai(s,l,t,r,t+hd,x,mau)
    return it+o.ve(l,t+(hd if x else 0),r,b,st,giua,tren)
def gan(s,o,it):
    """gắn một khối vào slide, hiện theo thứ tự khối, nhớ nhãn để khớp giọng"""
    s.nhom(.5+o.i,*it,moc=o.b.get('moc'));s.khoi[-1]['nhan']=o.b.get('nhan')
def de_muc(s,x,w,mau=None,al='Left',l=0,t=0):
    f,pt=s.M['dau'];return s.tb(l,t,w,x,font=f,pt=pt,b=True,ls=24,align=al,mau='#'+mau if mau else s.M['mau_dau'])
def canh_giua(DS,ws,gioi=3):return all(o.dong(w)<=gioi and not any(isinstance(q,tuple) for q in o.k.chu) for o,w in zip(DS,ws))
class PA:
    """một phương án: can là chiều cao ít nhất, dep là chiều cao đẹp, phat là điểm trừ, ve(t,b) để vẽ"""
    def __init__(p,can,dep,ve,phat=0,neo=None):p.can,p.dep,p.ve,p.phat,p.neo=can,max(can,dep),ve,phat,neo
# ================================================================ các mẫu: mỗi hàm trả về danh sách phương án
def _luoi(s,D,L,R,st,cot,hai=False,noi=False,ho=20,phat=0,tl=None,nhe=None):
    nhe=getattr(s.B,'kieu_the','dai')=='nhe' if nhe is None else nhe
    """thẻ có dải tiêu đề xếp thành lưới cot cột, hàng cuối thiếu thì canh giữa"""
    HG=[D[i:i+cot] for i in range(0,len(D),cot)];w=(R-L-ho*(cot-1))/cot;ws=[(R-L-ho*(cot-1))*q for q in tl] if tl else [w]*cot
    hd=[max((s.cao(o.b['nhan'],x-2*LE,font=s.M['dau'][0],pt=s.M['dau'][1],b=True,ls=24)+st[1]-4 if nhe else dau_cao(s,o.b['nhan'],x)) if o.b.get('nhan') else 0 for o,x in zip(h,ws)) for h in HG];ca=[max(o.cao(x,st)+(hd[i] if o.b.get('nhan') else 0) for o,x in zip(h,ws)) for i,h in enumerate(HG)];de=[max(o.dep(x,st)+(hd[i] if o.b.get('nhan') else 0) for o,x in zip(h,ws)) for i,h in enumerate(HG)]
    giua=canh_giua(D,[w]*len(D)) if not tl else canh_giua(D,ws);tren=not giua and cot>1 and not any(o.k.anh for o in D) and not all(o.k.cap for o in D)
    X=[L+sum(ws[:j])+ho*j+ws[j]/2 for j in range(cot)]
    def ve(t,b):
        du=b-t-sum(ca)-ho*(len(HG)-1);tm=sum(d-c for d,c in zip(de,ca)) or 1
        for i,h in enumerate(HG):
            hh=ca[i]+(de[i]-ca[i])/tm*du if tm>1 else ca[i]+du/len(HG);x=L+(R-L-sum(ws[:len(h)])-ho*(len(h)-1))/2
            for j,o in enumerate(h):gan(s,o,the_dau(s,o,x,t,x+ws[j],t+hh,hd[i],mau_nhan(s,o.goc,j,hai),st,giua,tren,nhe));x+=ws[j]+ho
            t+=hh+ho
    hep=sum(max(0,o.dong(ws[j%cot])-8)*3+(60 if ws[j%cot]<200 else 0) for j,o in enumerate(D))
    return PA(sum(ca)+ho*(len(HG)-1),sum(de)+ho*(len(HG)-1),ve,phat+hep+(8 if len(D)%cot else 0)+(max(ca)-min(ca))*.03+(4 if tl else 0),X if noi else None)
def so_sanh(s,S,D,L,R,st,H,noi=False):
    n=len(D);o=[_luoi(s,D,L,R,st,n,hai=n==2,noi=noi)]
    if n==2:o+=[_luoi(s,D,L,R,st,2,hai=True,noi=noi,tl=(q,1-q)) for q in(.58,.42,.65,.35)]
    return o
def phan_loai(s,S,D,L,R,st,H):return so_sanh(s,S,D,L,R,st,H,True)
def the_y(s,S,D,L,R,st,H):
    n=len(D);so=any(o.b.get('so') for o in D);o=[] if so else [_luoi(s,D,L,R,st,c,phat=0 if c==n else 3) for c in range(2,min(n,4)+1) if n<=c or n>=4]
    return o+([_ngang(s,D,L,R,st,False)] if n<=4 else [])*so+[_doc(s,D,L,R,st,False)]*(so or n<=3)
def _so(o,j,S):return o.b.get('so') or str(j+1)
def _ngang(s,D,L,R,st,mui):
    """các bước nằm ngang: số tròn, đầu mục, chữ, ảnh. Chữ các cột cùng một mức, ảnh cùng một mức"""
    n=len(D);ho=20;w=(R-L-ho*(n-1))/n;tr=60 if mui else 26;hd=max(s.cao(o.b['nhan'],w-24,font=s.M['dau'][0],pt=s.M['dau'][1],b=True,ls=24)+6 if o.b.get('nhan') else 0 for o in D);le=(14 if mui else 34)
    cap=[o for o in D if o.k.cap];hc=max([o.chu_cao(w-28,st) for o in D if not o.k.cap] or [0]);co=any(o.k.anh for o in D if not o.k.cap);ct=max([o.k._ct_cao(w) for o in D] or [0]);can=tr+le+hd+hc+(100+ct+12 if co else 0)+st[1]
    can=max([can]+[tr+le+hd+o.cao(w,st) for o in cap]);giua=canh_giua(D,[w]*n,5);ha=max([(w-32)/t for o in D for t in o.k.ti] or [0])
    def ve(t,b):
        yc=t+24;tc=t+(tr if mui else 24)
        for j,o in enumerate(D):
            l=L+j*(w+ho);r=l+w;xg=l+w/2;m=mau_nhan(s,o.goc) if o.b.get('mau') else s.M['nhan'];it=[]
            if mui and j:it.append(s.net_cheo(xg-w-ho+30,yc,xg-32,yc,3,'#'+s.M['nhan'],mui=True))
            it+=[s.the(l,tc,r,b),*s.sotron(xg,yc,_so(o,j,S=None),d=48,nen=m)];y=tc+le
            if o.b.get('nhan'):it.append(de_muc(s,o.b['nhan'],w-24,m if o.b.get('mau') else None,'Center',l+12,y))
            y+=hd
            if o.k.cap:it+=o.ve(l,y,r,b,st)
            elif not o.k.anh:it.append(s.tb(l+14,y,w-28,o.k.chu,h=None if co or not giua else b-st[1]-y,va='m' if giua and not co else 't',align='Center' if giua else 'Left',ls=st[0]))
            else:it+=[s.tb(l+14,y,w-28,o.k.chu,align='Center' if giua else 'Left',ls=st[0])]*bool(o.k.chu)+o.k._ve_anh(l+16,y+hc+12,r-16,b-st[1])
            gan(s,o,it)
    return PA(can,can+(max(0,min(ha,190)-100) if co else 24),ve,(40 if w<215 else 0)+sum(max(0,o.dong(w)-5)*6 for o in D))
def _doc(s,D,L,R,st,mui):
    """các bước xếp dọc: số tròn bên trái, chữ, ảnh thành một cột bên phải"""
    co=any(o.k.anh for o in D if not o.k.cap);ti=max([t for o in D for t in o.k.ti] or [1]);l0=L+30;wa=min((R-l0)*.34,300) if co else 0;ho=14 if st[0]>20 else 8;w=R-l0-56-(wa+18 if co else 20)
    hd=[s.cao(o.b['nhan'],w,font=s.M['dau'][0],pt=s.M['dau'][1],b=True,ls=24)+4 if o.b.get('nhan') else 0 for o in D]
    ca=[max(h+(o.k.cap.do(w)-20 if o.k.cap else o.chu_cao(w,st))+(2*st[1] if st[1]>10 else 16),60,(78 if o.k.anh and not o.k.cap else 0)) for h,o in zip(hd,D)];de=[max(c+14,min(wa/ti+12,c+60) if co else 0) for c in ca]
    def ve(t,b):
        du=(b-t-sum(ca)-ho*(len(D)-1));tm=sum(d-c for d,c in zip(de,ca)) or 1;yt=None
        for j,o in enumerate(D):
            h=ca[j]+du*(de[j]-ca[j])/tm;m=mau_nhan(s,o.goc) if o.b.get('mau') else s.M['nhan'];yc=t+h/2;it=[]
            if mui and j:it.append(s.net_cheo(L+24,yt+26,L+24,yc-27,3,'#'+s.M['nhan'],mui=True))
            it+=[s.the(l0,t,R,t+h),*s.sotron(L+24,yc,_so(o,j,S=None),d=48,nen=m)];x=l0+40;hc=ca[j]-(2*st[1] if st[1]>10 else 16)-hd[j];y=yc-(hc+hd[j])/2
            if hd[j]:it.append(de_muc(s,o.b['nhan'],w,m if o.b.get('mau') else None,l=x,t=y))
            if o.k.cap:it+=gom(s,lambda:o.k.cap.ve(0,x-20,y+hd[j]-10,x+w+20,t+h-4))[1:]
            else:
                it.append(s.tb(x,y+hd[j],w if o.k.anh or not co else R-x-20,o.k.chu,h=t+h-6-y-hd[j] if not hd[j] else None,va='m' if not hd[j] else 't',ls=st[0])) if hd[j] else it.append(s.tb(x,t+4,w if o.k.anh or not co else R-x-20,o.k.chu,h=h-8,va='m',ls=st[0]))
                if o.k.anh:it+=o.k._ve_anh(R-wa-8,t+6,R-12,t+h-6)
            gan(s,o,it);yt=yc;t+=h+ho
    return PA(sum(ca)+ho*(len(D)-1),sum(de)+ho*(len(D)-1),ve,14)
def buoc(s,S,D,L,R,st,H):return ([_ngang(s,D,L,R,st,True)] if len(D)<=5 else [])+[_doc(s,D,L,R,st,True)]
def _xep_chong(s,D,l,r,st,ho=14):
    """các thẻ chồng dọc trong một cột, đầu mục là chữ màu nằm trong thẻ. Trả về (cần, đẹp, vẽ)"""
    w=r-l;hd=[s.cao(o.b['nhan'],w-2*LE,font=s.M['dau'][0],pt=s.M['dau'][1],b=True,ls=24)+st[1]-2 if o.b.get('nhan') else 0 for o in D];ca=[h+o.cao(w,st) for h,o in zip(hd,D)];de=[h+o.dep(w,st) for h,o in zip(hd,D)];giua=canh_giua(D,[w]*len(D),2)
    def ve(t,b,them=lambda j:[]):
        du=b-t-sum(ca)-ho*(len(D)-1);tm=sum(d-c for d,c in zip(de,ca)) or 1
        for j,o in enumerate(D):
            h=ca[j]+du*(de[j]-ca[j])/tm;it=them(j)+[s.the(l,t,r,t+h)]
            if hd[j]:it.append(de_muc(s,o.b['nhan'],w-2*LE,al='Center' if giua or o.k.anh else 'Left',l=l+LE,t=t+st[1]))
            gan(s,o,it+o.ve(l,t+hd[j],r,t+h,st,giua));t+=h+ho
    return sum(ca)+ho*(len(D)-1),sum(de)+ho*(len(D)-1),ve
def _nhom_cua(D):
    N={}
    for o in D:N.setdefault(o.b['nhom'],[]).append(o)
    return list(N.items())
def truoc_sau(s,S,D,L,R,st,H):
    (a,A),(b_,C)=_nhom_cua(D);o=[]
    for q in(.5,.56,.44,.62,.38):
        W=R-L-84;w1=W*q;x2=L+w1+84;c1,d1,v1=_xep_chong(s,A,L,L+w1,st);c2,d2,v2=_xep_chong(s,C,x2,R,st);hd=max(dau_cao(s,a,w1),dau_cao(s,b_,W-w1))
        def ve(t,b,w1=w1,x2=x2,v1=v1,v2=v2,hd=hd):
            f,pt=s.M['dau'];dd=lambda l,r,x,k,i:[s.the(l,t,r,t+hd,mau_nhan(s,k,i,True),bo=12,bong=False),s.tb(l+12,t,r-l-24,x,h=hd,va='m',font=f,pt=pt,b=True,mau='lt1,00',align='Center',ls=24)]
            kn=lambda k,t_:type(k)(s,dict(chu='.',nhan=t_,**({'mau':k.b['mau']} if k.b.get('mau') else {})))
            m=(t+hd+12+b)/2;v1(t+hd+12,b,lambda j:dd(L,L+w1,a,kn(A[0].goc,a),0) if not j else []);v2(t+hd+12,b,lambda j:dd(x2,R,b_,kn(C[0].goc,b_),1)+[s.muiten(L+w1+16,m-24,x2-16,m+24,s.M['nhan'])] if not j else [])
        o.append(PA(max(c1,c2)+hd+12,max(d1,d2)+hd+12,ve,abs(c1-c2)*.05+(0 if q==.5 else 3)))
    return o
def nhom(s,S,D,L,R,st,H):
    """mỗi nhóm là một vùng nền nhạt có tên nhóm ở trên, bên trong là các thẻ trắng"""
    N=_nhom_cua(D);le=14;f,pt=s.M['dau'];ho=14 if st[0]>20 else 9;hn=s.cao('A',300,font=f,pt=pt,b=True,ls=24)+(14 if st[0]>20 else 9);du_=12 if st[0]>20 else 9
    P=[_luoi(s,q,L+le,R-le,st,min(len(q),4),ho=14,nhe=True) for _,q in N]
    def ve(t,b):
        tm=sum(p.dep-p.can for p in P) or 1;du=b-t-sum(p.can+hn+du_ for p in P)-ho*(len(P)-1)
        for (x,q),p in zip(N,P):
            h=p.can+du*(p.dep-p.can)/tm;s.nhom(.5+q[0].i,s.the(L,t,R,t+hn+h+du_,s.M['nhat'],s.M['vien'],1.5,bong=False),de_muc(s,x,R-L-40,l=L+20,t=t+(hn-pt*PX*.92*1.2)/2+2,al='Center'));p.ve(t+hn,t+hn+h);t+=hn+h+du_+ho
    return [PA(sum(p.can+hn+du_ for p in P)+ho*(len(P)-1),sum(p.dep+hn+du_ for p in P)+ho*(len(P)-1),ve,sum(p.phat for p in P))]
def hoi_tu(s,S,D,L,R,st,H):
    """hai nhóm ở hai bên cùng dẫn tới kết luận ở giữa. Khối cuối là kết luận"""
    K,D=D[-1],D[:-1];(a,A),(b_,C)=_nhom_cua(D);o=[];f,pt=s.M['dau'];M=s.M
    for wg in(.3,.34,.38):
        w=(R-L)*wg;x1,x2=L,R-w;gl=(R-L)-2*w-112;hd=max(dau_cao(s,a,w),dau_cao(s,b_,w));c1,d1,v1=_xep_chong(s,A,x1,x1+w,st,10);c2,d2,v2=_xep_chong(s,C,x2,R,st,10)
        if gl<200:continue
        ck=K.cao(gl,st)+16
        def ve(t,b,w=w,x2=x2,hd=hd,v1=v1,v2=v2,gl=gl,ck=ck):
            dd=lambda l,x:[s.the(l,t,l+w,t+hd,M['nhan'],bo=12,bong=False),s.tb(l+10,t,w-20,x,h=hd,va='m',font=f,pt=pt,b=True,mau='lt1,00',align='Center',ls=24)]
            v1(t+hd+10,b,lambda j:dd(L,a) if not j else []);v2(t+hd+10,b,lambda j:dd(x2,b_) if not j else []);m=(t+b)/2;h=min(b-t,max(ck+30,(b-t)*.62));l=L+w+56;r=x2-56
            gan(s,K,[s.net_cheo(L+w+10,m,l-10,m,6,'#'+M['nhan'],mui=True),s.net_cheo(x2-10,m,r+10,m,6,'#'+M['nhan'],mui=True),s.the(l,m-h/2,r,m+h/2,M['nhat'],M['nhan'],2,bong=False),*K.ve(l,m-h/2,r,m+h/2,st,True)])
        o.append(PA(max(c1+hd+10,c2+hd+10,ck),max(d1,d2)+hd+40,ve,abs(gl-300)*.02+max(0,K.dong(gl)-9)*3))
    return o
def ma_tran(s,S,D,L,R,st,H):
    if st[0]<18:L-=20;R+=20
    f,pt=s.M['dau'];C=list(dict.fromkeys(o.b['nhan'] for o in D));T=list(dict.fromkeys(o.b['tieu_chi'] for o in D));O_={(o.b['tieu_chi'],o.b['nhan']):o for o in D};o_=[]
    wt=min(190,max(max(width(w,f,True,False,pt*PX) for x in T for w in x.split())+(26 if st[0]>18 else 16),84));ho=12 if st[0]>20 else 8 if st[0]>18 else 5
    for tl in([1/len(C)]*len(C),)+(((.56,.44),(.44,.56)) if len(C)==2 else ()):
        W=R-L-wt-ho*len(C);ws=[W*q for q in tl];X=[L+wt+ho+sum(ws[:j])+ho*j for j in range(len(C))];hd=max(dau_cao(s,c,w) for c,w in zip(C,ws))
        ca=[max([O_[x,c].cao(w,st,90) for c,w in zip(C,ws) if (x,c) in O_]+[s.cao(x,wt-12,font=f,pt=pt,b=True,ls=24)+16]) for x in T];de=[max([c0+14]+[O_[x,c].dep(w,st)-22 for c,w in zip(C,ws) if (x,c) in O_ and O_[x,c].k.anh]) for x,c0 in zip(T,ca)]
        def ve(t,b,ws=ws,X=X,hd=hd,ca=ca,de=de):
            du=b-t-hd-sum(ca)-ho*len(T);tm=sum(d-c for d,c in zip(de,ca)) or 1;y=t+hd+ho;da=set()
            for i,x in enumerate(T):
                h=ca[i]+du*(de[i]-ca[i])/tm
                for j,c in enumerate(C):
                    o=O_.get((x,c))
                    if not o:continue
                    it=[];m=mau_nhan(s,o.goc,j,len(C)==2)
                    if c not in da:da.add(c);it+=[s.the(X[j],t,X[j]+ws[j],t+hd,m,bo=12,bong=False),s.tb(X[j]+12,t,ws[j]-24,c,h=hd,va='m',font=f,pt=pt,b=True,mau='lt1,00',align='Center',ls=24)]
                    if ('h',x) not in da:da.add(('h',x));it+=[s.the(L,y,L+wt,y+h,s.M['nhat'],s.M['vien'],1.5,bo=12,bong=False),s.tb(L+6,y,wt-12,x,h=h,va='m',font=f,pt=pt,b=True,mau=s.M['mau_dau'],align='Center',ls=24)]
                    gan(s,o,it+[s.the(X[j],y,X[j]+ws[j],y+h,bo=12),*o.ve(X[j],y,X[j]+ws[j],y+h,st,False)])
                y+=h+ho
        o_.append(PA(hd+sum(ca)+ho*len(T),hd+sum(de)+ho*len(T),ve,0 if len(set(tl))==1 else 2))
    return o_
def dong_thoi_gian(s,S,D,L,R,st,H):
    f,pt=s.M['dau'];n=len(D);wn=[width(o.b['nhan'],f,True,False,pt*PX)+36 for o in D];m='#'+s.M['nhan'];PH=[]
    vien=lambda o,xg,y,w:[s.the(xg-w/2,y,xg+w/2,y+40,mau_nhan(s,o.goc) if o.b.get('mau') else s.M['nhan'],'FFFFFF',3,bo=20,bong=False),s.tb(xg-w/2+6,y,w-12,o.b['nhan'],h=40,va='m',font=f,pt=pt,b=True,mau='lt1,00',align='Center')]
    if n<=4:                                           # trục ngang ở trên, thẻ bên dưới
        ho=20;w=(R-L-ho*(n-1))/n;ca=max(o.cao(w,st) for o in D);de=max(o.dep(w,st) for o in D);giua=canh_giua(D,[w]*n)
        def ve(t,b,w=w,ho=ho,giua=giua):
            s.nhom(.3,s.net_cheo(L,t+20,R+16,t+20,4,m,mui=True))
            for j,o in enumerate(D):l=L+j*(w+ho);xg=l+w/2;gan(s,o,[s.net_cheo(xg,t+40,xg,t+60,2.5,m),*vien(o,xg,t,min(wn[j],w)),s.the(l,t+60,l+w,b),*o.ve(l,t+60,l+w,b,st,giua,not giua and not any(q.k.anh for q in D))])
        PH.append(PA(ca+60,de+60,ve,(200 if max(wn)>w else 0)+sum(max(0,o.dong(w)-8)*3 for o in D)))
    if n>=4 and not any(o.k.anh for o in D):           # thẻ so le trên dưới trục
        w=(R-L-20)*2/(n+1);bu=(R-L-w)/(n-1);tr,du_=D[::2],D[1::2];c1=max(o.cao(w-20,st) for o in tr);c2=max(o.cao(w-20,st) for o in du_);giua=canh_giua(D,[w]*n)
        def ve2(t,b,w=w,giua=giua):
            du=(b-t-c1-c2-88)/2;yt=t+c1+du+44;s.nhom(.3,s.net_cheo(L,yt,R+16,yt,4,m,mui=True))
            for j,o in enumerate(D):
                xg=L+w/2+j*bu;l,r=xg-(w-20)/2,xg+(w-20)/2;y0,y1=(t,yt-44) if j%2==0 else (yt+44,b);gan(s,o,[s.net_cheo(xg,min(yt,y1),xg,max(yt,y0),2.5,m),*vien(o,xg,yt-20,min(wn[j],bu-10)),s.the(l,y0,r,y1),*o.ve(l,y0,r,y1,st,giua)])
        PH.append(PA(c1+c2+88,c1+c2+118,ve2,(200 if max(wn)>bu-10 else 0)+4+sum(max(0,o.dong(w-20)-7)*3 for o in D)))
    wp=max(wn);xt=L+wp/2;l=L+wp+26;ho=12 if st[0]>20 else 8;ca=[max(o.cao(R-l,st,80),52) for o in D];de=[o.dep(R-l,st) if o.k.anh else c+12 for o,c in zip(D,ca)]                      # trục dọc
    def ve3(t,b):
        du=b-t-sum(ca)-ho*(n-1);tm=sum(d-c for d,c in zip(de,ca)) or 1;HH=[c+du*(d-c)/tm for c,d in zip(ca,de)];s.nhom(.3,s.net_cheo(xt,t+HH[0]/2,xt,b-HH[-1]/2,4,m))
        for o,h in zip(D,HH):gan(s,o,[s.net_cheo(xt+wp/2,t+h/2,l,t+h/2,2.5,m),*vien(o,xt,t+h/2-20,wp),s.the(l,t,R,t+h),*o.ve(l,t,R,t+h,st,False)]);t+=h+ho
    PH.append(PA(sum(ca)+ho*(n-1),sum(de)+ho*(n-1),ve3,10));return PH
def luoi_anh(s,S,D,L,R,st,H):
    n=len(D);o=[]
    for c in range(1 if n<3 else 2,min(n,5)+1):
        h=-(-n//c)
        if c*h-n>=c or n in(4,6,8,10) and c*h!=n:continue
        ho=16;w=(R-L-ho*(c-1))/c;ct=max(x.k._ct_cao(w) for x in D);hh=(H-ho*(h-1))/h;ha=min(hh-ct-24,min((w-24)/t for x in D for t in x.k.ti));dt=sum(min(hh-ct-24,(w-24)/x.k.ti[0])**2*x.k.ti[0] for x in D if hh-ct-24>0)
        dep=(min(max((w-24)/t for x in D for t in x.k.ti),260)+ct+24)*h+ho*(h-1);can=(70+ct+24)*h+ho*(h-1)
        def ve(t,b,c=c,w=w,h=h,ct=ct):
            hh=(b-t-ho*(h-1))/h
            for i in range(h):
                q=D[i*c:i*c+c];x=L+(R-L-w*len(q)-ho*(len(q)-1))/2
                for y in q:
                    it=[s.the(x,t,x+w,t+hh),*[z for z in y.k._ve_anh(x+12,t+10,x+w-12,t+hh-ct-10+y.k._ct_cao(w))]]
                    if ct and len(y.k.ct)==1:z=it[-1];q0=z.find('loc');cao_=float(q0.get('b'))-float(q0.get('t'));setloc(z,float(q0.get('l')),t+hh-ct-6,float(q0.get('r')),t+hh-ct-6+cao_)     # chú thích các ô cùng một mức
                    gan(s,y,it);x+=w+ho
                t+=hh+ho
        o.append(PA(can,dep,ve,400-dt/900))
    return o
def _bang_y(s,D,l,r,st,tieu=None):
    """một khung chung cho nhiều ý, ngăn nhau bằng vạch mảnh: ít khung mà mỗi ý vẫn hiện riêng. Trả về (cần, đẹp, vẽ)"""
    w=r-l;so=any(o.b.get('so') for o in D);x=l+LE+(46 if so else 0);W=r-LE-x;f,pt=s.M['dau'];ht=dau_cao(s,tieu,w) if tieu else 0;ke=2*st[1]-6 if st[1]>8 else 12
    hd=[s.cao(o.b['nhan'],W,font=f,pt=pt,b=True,ls=24)+4 if o.b.get('nhan') else 0 for o in D];hc=[o.k.cap.do(W+2*LE)-20 if o.k.cap else o.chu_cao(W,st) for o in D];ca=[a+b for a,b in zip(hd,hc)];can=ht+sum(ca)+ke*(len(D)-1)+2*st[1]
    def ve(t,b,mau=None):
        du=b-t-can;k=ke+(du*.8/(len(D)) if len(D)>1 else 0);k=min(k,ke+34);y=t+ht+st[1]+(b-t-can-(k-ke)*(len(D)-1))/2
        for j,o in enumerate(D):
            it=[]
            if not j:it+=[s.the(l,t,r,b)]+(dai(s,l,t,r,t+ht,tieu,mau or s.M['nhan']) if tieu else [])
            else:it.append(s.net_cheo(x,y-k/2,r-LE,y-k/2,1.5,'#'+s.M['vien']))
            if o.b.get('so'):it+=s.sotron(l+LE+19,y+min(ca[j]/2,19),o.b['so'],d=38)
            if hd[j]:it.append(de_muc(s,o.b['nhan'],W,mau_nhan(s,o.goc) if o.b.get('mau') else None,l=x,t=y))
            if o.k.cap:it+=gom(s,lambda:o.k.cap.ve(0,x-20,y+hd[j]-10,x+W+20,y+ca[j]+10))[1:]
            else:it.append(s.tb(x,y+hd[j],W,o.k.chu,ls=st[0]))
            gan(s,o,it);y+=ca[j]+k
    return can,can+min(60,14*len(D)),ve
def anh_chinh(s,S,D,L,R,st,H):
    A=[o for o in D if o.k.loai=='anh'];C=[o for o in D if o.k.loai!='anh'];P=[]
    for q in(.36,.42,.48,.54,.6,.66):
        for trai in((True,) if S.get('hang')=='anh_trai' else (False,)):
            wa=(R-L)*q;xa,xc=(L,L+wa+18) if trai else (R-wa,L);wc=R-L-wa-18;can,dep,vc=_bang_y(s,C,xc,xc+wc,st);ct=[o.k._ct_cao(wa) for o in A];ho=14;kh=sum(ct)+24*len(A)+ho*(len(A)-1);tn=[(wa-24)/o.k.ti[0] if len(o.k.anh)==1 else (wa-36)/2/max(o.k.ti) for o in A];hp=min(max(can,kh+sum(tn),dep),H);kk=min(1,(hp-kh)/sum(tn));dt=sum((a*kk)**2*o.k.ti[0] for a,o in zip(tn,A)) if kk>0 else 0
            def ve(t,b,wa=wa,xa=xa,vc=vc,ct=ct,tn=tn,kh=kh):
                y=t;kk=(b-t-kh)/sum(tn)
                for o,a,c in zip(A,tn,ct):h=a*kk+c+24;gan(s,o,[s.the(xa,y,xa+wa,y+h),*o.k._ve_anh(xa+12,y+12,xa+wa-12,y+h-12)]);y+=h+ho
                vc(t,b)
            P.append(PA(max(can,kh+70*len(A)),hp,ve,300-dt/700+max(0,hp-can)*.12+(80 if wc<300 else 0)+sum(max(0,o.dong(wc)-6)*6 for o in C)+max(0,wa*(kh+sum(tn)*max(kk,0))-dt)/2600))
    if len(A)==2 and all(len(o.k.anh)==1 for o in A):
        for q in(.54,.6,.66):
            wa=(R-L)*q;wc=R-L-wa-18;w1=(wa-14)/2;trai=S.get('hang')=='anh_trai';xa,xc=(L,L+wa+18) if trai else (R-wa,L);can,dep,vc=_bang_y(s,C,xc,xc+wc,st);ct=max(o.k._ct_cao(w1) for o in A);ha=min(max((w1-24)/o.k.ti[0] for o in A),H-24-ct)
            def vn(t,b,wa=wa,xa=xa,vc=vc,w1=w1):
                for j,o in enumerate(A):l=xa+j*(w1+14);gan(s,o,[s.the(l,t,l+w1,b),*o.k._ve_anh(l+12,t+12,l+w1-12,b-12)])
                vc(t,b)
            dt=sum(min(ha,(w1-24)/o.k.ti[0])**2*o.k.ti[0] for o in A);cao=max(can,ha+24+ct)
            if ha>60:P.append(PA(max(can,ct+94),max(cao,dep),vn,300-dt/700+(80 if wc<300 else 0)+sum(max(0,o.dong(wc)-6)*6 for o in C)+max(0,wa*cao-dt)/2600))
    if len(A)==1 and len(A[0].k.anh)==1 and A[0].k.ti[0]>2 and len(C)<=3:
        o,n=A[0],len(C);ct=o.k._ct_cao(R-L);w=(R-L)/n;hd=[s.cao(c.b['nhan'],w-2*LE,font=s.M['dau'][0],pt=s.M['dau'][1],b=True,ls=24)+4 if c.b.get('nhan') else 0 for c in C];c2=max(h+c.cao(w,st) for h,c in zip(hd,C));ha=min((R-L-24)/o.k.ti[0],H-c2-14-24-ct,300)
        def vt(t,b):
            y=b-c2-14-min(20,max(0,b-t-c2-14-ct-24-ha)*.3);gan(s,o,[s.the(L,t,R,y),*o.k._ve_anh(L+12,t+12,R-12,y-12)]);y+=14
            for j,c in enumerate(C):
                l=L+j*w;it=[s.the(L,y,R,b)] if not j else [s.net_cheo(l,y+14,l,b-14,1.5,'#'+s.M['vien'])]
                if hd[j]:it.append(de_muc(s,c.b['nhan'],w-2*LE,l=l+LE,t=y+st[1]))
                gan(s,c,it+c.ve(l,y+hd[j],l+w,b,st,False))
        if ha>60:P.append(PA(c2+14+24+ct+60,c2+14+24+ct+ha+10,vt,300-ha*ha*o.k.ti[0]/700+sum(max(0,c.dong(w)-7)*6 for c in C)))
    return P
def vi_du(s,S,D,L,R,st,H):
    de,C=D[0],D[1:];A=[o for o in C if o.k.loai=='anh'];C=[o for o in C if o.k.loai!='anh'];P=[];x=C[0].b.get('nhan') if C else None
    if x:C[0]=copy.copy(C[0]);C[0].b={k:v for k,v in C[0].b.items() if k!='nhan'}      # nhãn đầu của lời giải lên thành dải tiêu đề
    for q in(.36,.42,.48):
        w=(R-L-20)*q;hd=dau_cao(s,de.b['nhan'],w) if de.b.get('nhan') else 0;c1=hd+de.cao(w,st);ca=sum(100+o.k._ct_cao(w)+24+12 for o in A);c2,d2,vc=_bang_y(s,C,L+w+20,R,st,x)
        def ve(t,b,w=w,hd=hd,c1=c1,vc=vc):
            ha=(b-t-c1)/len(A)-12 if A else 0;b1=t+c1 if A else b
            gan(s,de,the_dau(s,de,L,t,L+w,b1,hd,s.M.get('nhan2',s.M['nhan']),st,False,not de.k.anh and not A));y=b1+12
            for o in A:gan(s,o,[s.the(L,y,L+w,y+ha),*o.k._ve_anh(L+12,y+10,L+w-12,y+ha-10)]);y+=ha+12
            vc(t,b)
        P.append(PA(max(c1+ca,c2),max(c1+ca*1.6,d2),ve,abs(c1+ca-c2)*.05))
    return P
def cong_thuc_(s,S,D,L,R,st,H):
    h0,C=D[0],D[1:];k=h0.k;M=s.M;W=R-L;hc=h0.chu_cao(W-80,st);ht=k.cap._cao_tt(W-120)+34;wt=min(W-80,max(k.cap.rong_tt+90,360));c0=hc+(10 if hc else 0)+ht+2*st[1];nen=M['nhat'];n=len(C)
    w=W/n;hd=[s.cao(o.b['nhan'],w-32,font=M['dau'][0],pt=M['dau'][1],b=True,ls=24)+4 if o.b.get('nhan') else 0 for o in C];ca=max(a+o.chu_cao(w-32,st) for a,o in zip(hd,C))+2*st[1];giua=canh_giua(C,[w]*n)
    def ve(t,b):
        du=b-t-c0-ca-16;c=c0+du*.5;y=t+st[1]+du*.15;xg=540;f=[s.the(L,t,R,t+c,nen,M['nhan'],2,bong=False)]
        if hc:f.append(s.tb(L+40,y,W-80,k.chu,align='Center',ls=st[0]))
        y+=hc+(10 if hc else 0);hh=t+c-st[1]-du*.1-y;gan(s,h0,f+[s.the(xg-wt/2,y,xg+wt/2,y+hh,M['nhan'],bong=False),s.tb(xg-wt/2+10,y,wt-20,[h0.b['trong_tam']],h=hh,va='m',b=True,mau='lt1,00',align='Center')]);t=t+c+16
        for j,o in enumerate(C):
            l=L+j*w;it=[s.the(L,t,R,b)] if not j else [s.net_cheo(l,t+16,l,b-16,1.5,'#'+M['vien'])];y=t+st[1]
            if hd[j]:it.append(de_muc(s,o.b['nhan'],w-32,mau_nhan(s,o.goc) if o.b.get('mau') else None,'Center' if giua else 'Left',l+16,y))
            gan(s,o,it+[s.tb(l+16,y+hd[j]-4,w-32,o.k.chu,h=b-st[1]-y-hd[j]+4,va='m' if giua else 't',align='Center' if giua else 'Left',ls=st[0])])
    return [PA(c0+16+ca,c0+ca+76,ve,60 if w<220 else 0)]
def chu_trinh(s,S,D,L,R,st,H):
    """hai hàng nối thành vòng theo chiều kim đồng hồ: hàng trên trái sang phải, hàng dưới phải sang trái"""
    n=len(D);a=(n+1)//2;ho=64;w=(R-L-ho*(a-1))/a;w=min(w,400);hd=max(dau_cao(s,o.b['nhan'],w) if o.b.get('nhan') else 0 for o in D);tr,du_=D[:a],D[a:];c1,c2=[max(o.cao(w,st)+(hd if o.b.get('nhan') else 0) for o in q) for q in(tr,du_)];tam=S.get('tam');f,pt=s.M['dau'];kh=52 if not tam else 86;giua=canh_giua(D,[w]*n);m='#'+s.M['nhan']
    def ve(t,b):
        du=(b-t-c1-c2-kh)/2;h1,h2=c1+du,c2+du;x0=540-(w*a+ho*(a-1))/2;V=[(x0+j*(w+ho),t,h1) for j in range(a)];k=len(du_);x1=540-(w*k+ho*(k-1))/2 if k<a and k>1 or a==2 and k==1 else x0+(a-k)*(w+ho) if k==a else x0;V+=[(x1+(k-1-j)*(w+ho),b-h2,h2) for j in range(k)]
        if tam:e=s.tb(200,t+h1,680,tam,h=kh,va='m',font=f,pt=pt,b=True,mau=s.M['mau_dau'],align='Center');s.mot(.3,e)
        for j,o in enumerate(D):
            l,y,h=V[j];it=[]
            def mt(p,q):
                (l1,y1,g1),(l2,y2,g2)=p,q
                if y1==y2:x=l1+w+8 if l2>l1 else l1-8;z=l2-8 if l2>l1 else l2+w+8;return s.net_cheo(x,y1+g1/2,z,y1+g1/2,4,m,mui=True)
                xa,xb=l1+w/2,l2+w/2;return s.net_cheo(xa,y1+g1+6 if y2>y1 else y1-6,xb,y2-6 if y2>y1 else y2+g2+6,4,m,mui=True)
            if j:it.append(mt(V[j-1],V[j]))
            if j==n-1:it.append(mt(V[j],V[0]))
            gan(s,o,it+the_dau(s,o,l,y,l+w,y+h,hd,mau_nhan(s,o.goc) if o.b.get('mau') else s.M['nhan'],st,giua))
    return [PA(c1+c2+kh,c1+c2+kh+50,ve)]
MAU_={'so_sanh':so_sanh,'phan_loai':phan_loai,'ma_tran':ma_tran,'buoc':buoc,'the_y':the_y,'truoc_sau':truoc_sau,'nhom':nhom,'dong_thoi_gian':dong_thoi_gian,'hoi_tu':hoi_tu,'luoi_anh':luoi_anh,'anh_chinh':anh_chinh,'vi_du':vi_du,'cong_thuc':cong_thuc_,'chu_trinh':chu_trinh}
# ================================================================ ghép đầu, thân, cuối
def ve(s,S,B,t,day,ne=None,L=60,R=1020):
    """dàn cả slide theo mẫu. ne: góc trên trái của nhân vật; nằm gọn phía trên được mà không phải ép chữ thì chọn cách đó"""
    m=S['bo_cuc'];dau,T,cuoi=tach(B)
    if m=='hoi_tu':T=T+cuoi;cuoi=[]
    D=[O(k) for k in T];W=R-L;noi=m=='phan_loai';m0=len(lib.RONG);w0=len(s.warn)
    for o in D:o.i=B.index(o.goc)
    def thu(st,d):
        ph=[k.do(W) for k in dau+cuoi];ho=16 if st[0]>20 else 10;gd=[ho]*len(dau);gc=[ho]*len(cuoi)
        if noi and dau:gd[-1]=34 if st[0]>20 else 28
        H=d-t-sum(ph)-sum(gd)-sum(gc);P=MAU_[m](s,S,D,L,R,st,H);p=min(P,key=lambda p:(max(0,p.can-H),p.phat+max(0,p.can-H*.97)));return max(0,p.can-H),p,H,ph,gd,gc,d
    DS=[];cao_dong=lib.natural(s.M['than'][0])>1.2
    for n,st in enumerate(ST if cao_dong else ST[:3]):
        if st[1]<9 and st[0]<18 and m!='ma_tran':continue
        a=thu(st,day)
        if a[0]<=0 and ne:
            b=thu(st,ne[1]-8)
            if b[0]<=0 and b[1].dep<=b[2]+30 and b[1].phat<=a[1].phat+6:a=b
        DS.append((a[0],a[1].phat+12*n,n,a))              # chật một mức mà bố cục hợp hơn hẳn thì vẫn chọn
        if a[0]<=0 and a[1].phat<=12:break
    thieu,p,H,ph,gd,gc,d=min(DS,key=lambda q:q[:3])[3];del lib.RONG[m0:],s.warn[w0:]
    if thieu>0:s.warn.append((f'CHẬT: thiếu {thieu:.0f}px chiều cao ở bố cục "{m}". Thử mẫu khác, bớt ảnh, hoặc chuyển một phần thành bảng nổi (không tự thu nhỏ cỡ chữ)',s.ten))
    h=max(p.can,min(p.dep+(0 if any(o.k.anh for o in D) else .25*max(0,H-p.dep)),H));con=max(0,H-h);g=min(8,con/(len(ph)+1)) if ph else 0;con-=g*len(ph);y=t+min(con*.42,60);cha=None
    for i,k in enumerate(dau):
        k.ve(.5+B.index(k),L,y,R,y+ph[i]);cha=(k,L,y,R,y+ph[i]);y+=ph[i]+gd[i]+g
    if noi and cha and p.neo:phan_cap.ve_noi(s,.5+D[0].i,cha,p.neo,y)
    p.ve(y,y+h);y+=h
    for i,k in enumerate(cuoi):y+=gc[i]+g;q=ph[len(dau)+i];k.ve(.5+B.index(k),L,y,R,y+q);y+=q
