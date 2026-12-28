"""Dựng bài từ file kế hoạch ke_hoach.json: tự dàn trang, quiz, bảng nổi (layer), khớp giọng.
Dùng: python3 ke_hoach.py <ke_hoach.json> <ra.story> <thư mục đầu vào> [thư mục ảnh thu nhỏ]
Cách viết kế hoạch: xem KE_HOACH.md. Không thu nhỏ cỡ chữ quy định: chật quá thì báo để người làm bớt chữ hoặc tách khối."""
import sys,os,json,re,glob,copy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dung
from dung import *
import bai_tap,hinh_can,phan_cap,mau_bo_cuc,dam_mau
KIEU=('bia','muc_tieu','noi_dung_bai','phan','noi_dung','trac_nghiem')+bai_tap.DANG
TRUONG=dict(bai={'ma','mon','ten','chuong','slide','nguon_anh','ghi_chu','template','giong','can_xem_lai','diem','mo_ta_anh','vi_tri_anh','cong_thuc_dung','tu_mau','kieu_the'},
 slide={'kieu','ten','tieu_de','phu','so','y','khoi','chu_thich','cau_hoi','dap_an','dung','phan_hoi_dung','phan_hoi_sai','anh','lop','giong','giong_du','loi_thoai','con','nhieu','ngoai_ppt','ghi_chu','dong','nhom','hang','tam','bo_cuc'},
 khoi={'nhan','chu','anh','chu_thich','bang','cot','nen','moc','ket','cot_dau','ghi_chu','bac','trong_tam','trong_tam_nen','suy_ra','mau','the','so','nhom','tieu_chi'},lop={'nut','tieu_de','chu','anh','chu_thich','moc'})
class LoiKeHoach(SystemExit):pass
NHAP=os.environ.get('NHAP')=='1'
def soat(K,V):
    """không dựng nếu kế hoạch còn lỗi"""
    L=soat_loi(K,V)
    if L:raise LoiKeHoach('DỪNG: kế hoạch có '+str(len(L))+' chỗ cần sửa\n  '+'\n  '.join(L))
def chuan(K):
    """số viết trần trong bảng, đáp án, chữ (ví dụ [1, 2, 3]) thì đổi thành chữ"""
    chu=lambda x:[chu(y) for y in x] if isinstance(x,list) else str(x).replace('.',',') if isinstance(x,float) else str(x) if isinstance(x,int) and not isinstance(x,bool) else x
    if isinstance(K,dict) and isinstance(K.get('slide'),list):
        for s in K['slide']:
            if not isinstance(s,dict):continue
            for t in('y','dap_an','cau_hoi','tieu_de','phu','so'):
                if t in s:s[t]=chu(s[t])
            if 'dong' in s:s['dong']=chu(s['dong'] if isinstance(s['dong'],list) else [s['dong']])
            if isinstance(s.get('nhieu'),list):s['nhieu']=chu(s['nhieu'])
            for b in s['nhom'] if isinstance(s.get('nhom'),list) else []:
                if isinstance(b,dict):b.update({t:chu(b[t]) for t in('ten','the') if t in b})
            if s.get('kieu')=='dung_sai' and isinstance(s.get('y'),list):s['y']=[[x[0],'Đúng' if x[1] is True else 'Sai' if x[1] is False else x[1]] if isinstance(x,list) and len(x)==2 else x for x in s['y']]
            for b in [x for q in('khoi','lop') if isinstance(s.get(q),list) for x in s[q] if isinstance(x,dict)]:
                for t in('chu','bang','nhan','nut','tieu_de'):
                    if t in b:b[t]=chu(b[t])
    return K
CHU_HOAC_DS=('chu','y','cau_hoi','phu','anh','chu_thich','phan_hoi_dung','phan_hoi_sai','giong','loi_thoai')
def soat_kieu(K):
    """sai kiểu dữ liệu (chữ thay vì danh sách,...): báo riêng trước, vì các bước sau cần đúng kiểu"""
    L=[];la_chu=lambda x:isinstance(x,str);ds_chu=lambda x:isinstance(x,list) and all(la_chu(y) for y in x)
    if not isinstance(K,dict):return ['ke_hoach.json phải là một đối tượng { ... }']
    for t in('ma','mon','ten','chuong','template'):
        if K.get(t) is not None and not la_chu(K[t]):L.append(f'bài: "{t}" phải là chữ')
    if not isinstance(K.get('slide'),list):return L+['bài: "slide" phải là danh sách [ {...}, {...} ]']
    def truong(b,n):
        for t in CHU_HOAC_DS:
            x=b.get(t)
            if x is None or t=='giong' and x is False or la_chu(x):continue
            if t=='y' and b.get('kieu')=='dung_sai':continue        # bai_tap.soat xem
            if t=='y' and isinstance(x,list) and all(la_chu(q) or ds_chu(q) and len(q)==2 for q in x):continue
            if not ds_chu(x):L.append(f'{n}: "{t}" phải là chữ hoặc danh sách chữ')
        if la_chu(b.get('y')):b['y']=[b['y']]
        for t in('nhan','nut','tieu_de','ten','so','moc','tieu_chi','bo_cuc'):
            if b.get(t) is not None and not la_chu(b[t]):L.append(f'{n}: "{t}" phải là chữ')
    for i,s in enumerate(K['slide'],1):
        if not isinstance(s,dict):L.append(f'slide {i}: phải là một đối tượng {{ ... }}');continue
        truong(s,f'slide {i}')
        for t in('khoi','lop'):
            x=s.get(t)
            if x is None:continue
            if not isinstance(x,list) or not all(isinstance(b,dict) for b in x):L.append(f'slide {i}: "{t}" phải là danh sách các đối tượng, ví dụ [ {{"chu": "..."}} ]');continue
            for k,b in enumerate(x,1):
                n=f'slide {i} {"khối" if t=="khoi" else "lớp"} {k}';truong(b,n);g=b.get('bang')
                if g is not None and not(isinstance(g,list) and g and all(isinstance(r,list) and r and all(la_chu(c) or ds_chu(c) for c in r) for r in g)):L.append(f'{n}: "bang" phải là danh sách các hàng, mỗi hàng là danh sách chữ')
                if b.get('cot') is not None and not(isinstance(b['cot'],list) and all(isinstance(c,(int,float)) and c>0 for c in b['cot'])):L.append(f'{n}: "cot" phải là danh sách số dương')
        if s.get('dap_an') is not None and not ds_chu(s['dap_an']):L.append(f'slide {i}: "dap_an" phải là danh sách chữ')
        if s.get('dung') is not None and not(la_chu(s['dung']) or ds_chu(s['dung'])):L.append(f'slide {i}: "dung" phải là chữ cái hoặc danh sách chữ cái, ví dụ ["B"]')
    return L
def dau_le(x):
    """dấu định dạng gõ lẻ (mở mà không đóng) làm hỏng phần chữ còn lại"""
    if isinstance(x,list):return next((k for y in x for k in[dau_le(y)] if k),None)
    if not isinstance(x,str):return None
    t=re.sub(r'\\[_^~*\\$]','',cong_thuc.MAU_CT.sub('',x));return next((f'dấu {d} bị lẻ trong "{x[:60]}". Viết đủ cặp mở và đóng; muốn hiện đúng dấu đó thì viết \\{d[0]} (trong JSON là hai dấu gạch chéo)' for d in('**','_','^','~') if t.count(d)%2),None)
def soat_loi(K,V):
    """đọc kế hoạch, trả về mọi chỗ sai cùng lúc"""
    L=soat_kieu(chuan(K));C=[]
    if L:return L
    if K.get('can_xem_lai') and not NHAP:L.append(f'bản nháp còn {len(K["can_xem_lai"])} mục trong "can_xem_lai" chưa xem. Xem và sửa từng mục rồi xoá mục đó; xoá hết mới dựng bản chính. Mục đầu: '+str(K['can_xem_lai'][0])[:150])
    def la(x,k,noi):
        for t in sorted(set(x)-TRUONG[k]):L.append(f'{noi}: không hiểu trường "{t}". Có: {", ".join(sorted(TRUONG[k]))}')
    la(K,'bai','bài')
    if K.get('kieu_the') not in(None,'dai','nhe'):L.append('bài: "kieu_the" là "dai" (đầu thẻ là dải màu) hoặc "nhe" (đầu thẻ là chữ màu)')
    L+=dam_mau.soat(K.get('tu_mau'))
    for t in('ma','mon','ten','slide'):
        if not K.get(t):L.append(f'bài: thiếu "{t}"')
    mon=tim_mon(K.get('mon'),K.get('ma') or '')
    if K.get('mon') and not mon:L.append(f'bài: chưa có môn "{K["mon"]}" cho mã {K.get("ma")}. Có: {", ".join(MON)}. Thêm môn hoặc lớp mới: xem THEM_MON.md')
    elif mon and not MON[mon].get('vo'):L.append(f'bài: môn {mon} mới khai font, chưa có template nên chưa dựng được. Có template rồi thì xem THEM_MON.md')
    def anh(x,noi):
        for f in x if isinstance(x,list) else [x] if x else []:
            if not hinh_can.tim_anh(V,f) and not NHAP:L.append(f'{noi}: THIẾU ẢNH "{f}" trong hinh_anh/')
    for i,s in enumerate(K.get('slide') or [],1):
        n=f'slide {i}';la(s,'slide',n)
        if s.get('kieu') not in KIEU:L.append(f'{n}: "kieu" phải là một trong {", ".join(KIEU)}');continue
        for o,b in [(n,s)]+[(f'{n} khối {k}',b) for k,b in enumerate(s.get('khoi') or [],1)]+[(f'{n} lớp {k}',b) for k,b in enumerate(s.get('lop') or [],1)]:
            for t in('tieu_de','phu','y','dong','cau_hoi','dap_an','phan_hoi_dung','phan_hoi_sai','chu','nhan','bang','chu_thich'):
                d=dau_le(b.get(t))
                if d:L.append(f'{o}: {d}')
                d=cong_thuc.loi(b.get(t)) or (f'"{t}" chưa hỗ trợ công thức $...$, viết công thức vào "chu"' if t in('nhan','tieu_de','chu_thich') and cong_thuc.co(b.get(t)) else None)
                if d:L.append(f'{o}: {d}')
        if s['kieu']!='bia' and not (s.get('tieu_de') or s.get('ten')):L.append(f'{n}: thiếu "tieu_de"')
        anh(s.get('anh'),n)
        if s['kieu'] in('muc_tieu','noi_dung_bai') and not s.get('y'):L.append(f'{n}: thiếu "y" (danh sách các ý)')
        if s['kieu']=='noi_dung' and not s.get('khoi'):L.append(f'{n}: thiếu "khoi"')
        for k,b in enumerate(s.get('khoi') or [],1):L+=phan_cap.soat(f'{n} khối {k}',b,bool(s.get('bo_cuc')))
        L+=mau_bo_cuc.soat(n,s)
        if s.get('tam') and s.get('bo_cuc')!='chu_trinh' and not (s['kieu']=='noi_dung' and isinstance(s['tam'],str) and 2<=len(s.get('khoi') or [])<=6 and all(b.get('chu') and not b.get('anh') for b in s['khoi'])):L.append(f'{n}: "tam" là chữ ở giữa sơ đồ tổng kết, cần 2 đến 6 khối, khối nào cũng có "chu" và không có ảnh')
        hg=s.get('hang')
        if hg is not None:
            KB=s.get('khoi') or []
            if s['kieu']!='noi_dung' or not (hg in('anh_phai','anh_trai') or isinstance(hg,list) and hg and all(isinstance(x,int) and 1<=x<=4 for x in hg)):L.append(f'{n}: "hang" chỉ dùng cho slide noi_dung, là số khối mỗi hàng (ví dụ [3, 1], mỗi hàng tối đa 4) hoặc "anh_phai", "anh_trai"')
            elif isinstance(hg,list) and sum(hg)!=len(KB):L.append(f'{n}: "hang" cộng lại là {sum(hg)}, slide có {len(KB)} khối')
            elif not isinstance(hg,list) and not (any(b.get('anh') and not b.get('chu') and not b.get('bang') for b in KB) and any(b.get('chu') or b.get('bang') for b in KB)):L.append(f'{n}: "hang": "{hg}" cần có khối chỉ gồm ảnh và khối chữ riêng')
        if s['kieu'] in bai_tap.DANG:L+=bai_tap.soat(s,n)
        if s['kieu']=='trac_nghiem':
            A=s.get('dap_an') or [];d=s.get('dung');d=d if isinstance(d,list) else [d] if d else []
            if not s.get('cau_hoi'):L.append(f'{n}: thiếu "cau_hoi"')
            if len(set(d))<len(d):L.append(f'{n}: "dung" ghi trùng đáp án')
            if not 2<=len(A)<=6:L.append(f'{n}: "dap_an" cần từ 2 đến 6 đáp án')
            if not d:L.append(f'{n}: CHƯA CÓ ĐÁP ÁN ĐÚNG. Điền "dung", ví dụ "dung": ["B"]')
            elif any(x not in 'ABCDEF'[:len(A)] or len(x)!=1 for x in d):L.append(f'{n}: "dung" phải là chữ cái trong {", ".join("ABCDEF"[:len(A)])}')
        for k,b in enumerate(s.get('khoi') or [],1):
            la(b,'khoi',f'{n} khối {k}');anh(b.get('anh'),f'{n} khối {k}')
            if not any(b.get(t) for t in('chu','anh','bang')):L.append(f'{n} khối {k}: trống, cần "chu", "anh" hoặc "bang"')
            if b.get('bang') and len({len(r) for r in b['bang']})>1:L.append(f'{n} khối {k}: các hàng của bảng không cùng số cột')
            if b.get('bang') and b.get('cot') and len(b['cot'])!=len(b['bang'][0]):L.append(f'{n} khối {k}: "cot" phải có {len(b["bang"][0])} số')
        for k,b in enumerate(s.get('lop') or [],1):
            la(b,'lop',f'{n} lớp {k}');anh(b.get('anh'),f'{n} lớp {k}')
            if not b.get('nut') or not(b.get('chu') or b.get('anh')):L.append(f'{n} lớp {k}: cần "nut" và "chu" hoặc "anh"')
    return L
# ================================================================ dàn trang
G_=16   # khoảng hở giữa các khối
def doan(x):
    """chuỗi hoặc danh sách; dòng bắt đầu bằng "- " hoặc "* " là gạch đầu dòng"""
    return [('*',re.sub(r'^[-*•]\s+','',t)) if re.match(r'^[-*•]\s+',t) else t for t in ([x] if isinstance(x,str) else x or [])]
class Khoi:
    """một khối nội dung: thẻ chữ (có thể kèm ảnh, nhãn), ảnh, bảng. do(w) là chiều cao tối thiểu khi rộng w."""
    def __init__(k,s,b):
        k.s=s;k.b=b;k.chu=doan(b.get('chu'));k.anh=b.get('anh') if isinstance(b.get('anh'),list) else [b['anh']] if b.get('anh') else [];k.nhan=b.get('nhan');k.ct=b.get('chu_thich');k.ct=k.ct if isinstance(k.ct,list) else [k.ct] if k.ct else []
        k.loai='bang' if b.get('bang') else 'chu' if k.chu else 'anh';k._d={};k.ti=[(lambda m:m['w']/m['h'])(s.B.anh(f)) for f in k.anh];k.LE=20;k.ep=1
        k.phang=cong_thuc.phang(k.chu);k.ket=bool(b.get('ket'));k.nhan_ngoai=bool(k.nhan) and k.loai!='bang';k.cap=phan_cap.Bac(k) if phan_cap.co(b) else None
    def ho(k):return 21 if k.nhan_ngoai else 0       # nhãn đè lên mép trên khung
    def _cao(k,P,w,**o):return k.s.cao(P,w,**o)+(8 if len(P)>1 else 2)
    def _cot(k,w):
        """độ rộng cột bảng: theo độ dài chữ, không hẹp hơn từ dài nhất"""
        T=cong_thuc.phang(k.b['bang']);n=len(T[0]);f,pt=k.s.M['than'];px=pt*PX
        dai=lambda v:max([width(t,f,True,False,px) for p in(v if isinstance(v,list) else [v]) for t in re.sub(r'\*\*|~','',p).split()] or [0])
        ca=lambda v:sum(width(re.sub(r'\*\*|~','',p),f,False,False,px) for p in(v if isinstance(v,list) else [v]))
        toi=[max(dai(r[j]) for r in T)+24 for j in range(n)];muon=[max(ca(r[j]) for r in T)**.6+60 for j in range(n)]
        if k.b.get('cot'):q=[float(x) for x in k.b['cot']];return [w*x/sum(q) for x in q]
        q=[w*x/sum(muon) for x in muon]
        for _ in range(8):
            thieu=[j for j in range(n) if q[j]<toi[j]-.5]
            if not thieu or sum(toi)>w:break
            for j in thieu:q[j]=toi[j]
            du=[j for j in range(n) if j not in thieu and q[j]>toi[j]];c=sum(q)-w;t=sum(q[j]-toi[j] for j in du) or 1
            for j in du:q[j]-=c*(q[j]-toi[j])/t
        return q
    def _vua(k,w):
        f,pt=k.s.M['than'];T=cong_thuc.phang(k.b['bang']);return all(max(width(x,f,True,False,pt*PX) for r in T for p in(r[j] if isinstance(r[j],list) else [r[j]]) for x in(re.sub(r'\*\*|~|[_^]','',p).split() or ['']))+20<=c+1 for j,c in enumerate(k._cot(w)))
    def _hang(k,cot,px=10,py=6):
        f,pt=k.s.M['than'];o=[]
        for i,r in enumerate(k.b['bang']):o.append(max(cong_thuc.dan(k.s,v if isinstance(v,list) else [v],cot[j]-2*px,f,pt,b=i==0 or j==0 and k.b.get('cot_dau',True))[0]+4 if cong_thuc.co(v) else layout(doc(v if isinstance(v,list) else [v],fam=f,pt=pt,b=i==0 or j==0 and k.b.get('cot_dau',True),ls=20),cot[j]-2*px)[0] for j,v in enumerate(r))+2*py+2)
        return o
    def do(k,w):
        w=round(w)
        if w not in k._d:
            if k.loai=='bang':h=sum(k._hang(k._cot(w)))+(34 if k.nhan else 0)
            elif k.loai=='anh':h=k._anh_cao(w,130*k.ep)
            elif k.cap:h=k.cap.do(w,k.ep)+(12 if k.nhan_ngoai else 0)
            else:
                W=w-2*k.LE;h=k._cao(k.chu,W)+(42 if k.nhan_ngoai else 28)
                if k.nhan_ngoai:h=max(h,70)
                if k.anh:h=min(h+k._anh_cao(w,120*k.ep),max(k._cao(k.chu,W*.56)+36,150*k.ep)) if len(k.anh)==1 and w>420 else h+k._anh_cao(w,110*k.ep)
            k._d[w]=h+k.ho()
        return k._d[w]
    def _ct_cao(k,w):
        """chiều cao dòng chú thích dưới ảnh"""
        f,pt=k.s.M['chu'];n=max(1,len(k.anh));cw=(w-24-(n-1)*12)/n
        return max([k._cao([c],cw,font=f,pt=pt,i=True) for c in k.ct] or [0])+(6 if k.ct else 0)
    def _anh_cao(k,w,toi):return toi+k._ct_cao(w)+20
    def dep(k,w):
        """chiều cao mà ảnh hiện hết bề rộng, để chia phần thừa"""
        if not k.anh:return k.do(w)*1.25+10
        n=len(k.anh);cw=(w-24-(n-1)*12)/n;h=max(cw/t for t in k.ti)
        return min(k.do(w)-120+h,430) if k.loai=='chu' else min(h+k._ct_cao(w)+20,430)+k.ho()
    def hep(k,w):
        """phạt khi bề rộng không hợp: chữ dồn cột hẹp, dòng ngắn trong khung quá rộng"""
        if k.loai=='anh':return 0 if w>=170 else 40
        if k.loai=='bang':return 0 if k._vua(w) else 400
        P=0;f,pt=k.s.M['than'];W=w-2*k.LE
        if W<190:P+=60
        m=max([width(t.replace('**',''),f,False,False,pt*PX) for p in k.phang for t in (p[1] if isinstance(p,tuple) else p).split()] or [0])
        if m>W:P+=400
        n=layout(doc(k.phang,fam=f,pt=pt),W)[1];so=sum(len(x) for x in n);P+=max(0,so-7)*3
        if k.nhan:
            if layout(doc([k.nhan],fam=k.s.M['dau'][0],pt=k.s.M['dau'][1],b=True),2000)[1][0][0][1]+44>w-30:P+=120
        return P
    def ben(k,W,H):
        """khung chữ kèm một ảnh, trong lòng khung W x H: đặt ảnh bên phải hay bên dưới, rộng bao nhiêu thì ảnh to nhất mà chữ vẫn đủ chỗ"""
        UV=[]
        for q in(.3,.36,.42,.5,.58,.66) if W>380 else ():
            a=W*q
            if W-a-14<180 or k._cao(k.chu,W-a-14)>H:continue
            c=k._ct_cao(a+24);h=min(H-c,a/k.ti[0]);UV.append((h*h*k.ti[0]*1.15,a if h>=a/k.ti[0]-1 else h*k.ti[0]))
        h=H-k._cao(k.chu,W)-10-k._ct_cao(W+24);duoi=(min(h,W/k.ti[0])**2*k.ti[0],None) if h>50 else None
        return max(UV+([duoi] if duoi else []),key=lambda x:x[0]) if UV or duoi else (0,None)
    # ---- vẽ
    def ve(k,*a):
        n=len(k.s.khoi);k._ve(*a)
        for q in k.s.khoi[n:]:q['nhan']=k.nhan
    def _ve_anh(k,l,t,r,b):
        o=[];n=len(k.anh);cw=(r-l-(n-1)*12)/n;c=k._ct_cao(r-l+24)
        for i,f in enumerate(k.anh):
            x=l+i*(cw+12);al=k.ct[i] if i<len(k.ct) else k.ct[0] if k.ct else k.nhan or ''
            e=k.s.anh(f,x,t,cw,b-t-c,alt=re.sub(r'\*\*|~','',al));o.append(e)
            if i<len(k.ct) and len(k.ct)>1:o.append(k.s.chu(x,b-c+6,cw,[k.ct[i]]))
        if len(k.ct)==1:y=max(float(e.find('loc').get('b')) for e in o);o.append(k.s.chu(l,min(y+6,b-c+6),r-l,[k.ct[0]]))
        return o
    def _ve(k,giay,l,t,r,b):
        if k.cap:return k.cap.ve(giay,l,t,r,b,k.b.get('moc'))
        s=k.s;M=s.M;nen=M['nhat'] if k.b.get('nen')=='nhat' or k.ket else None;moc=k.b.get('moc')
        if k.loai=='bang':
            if k.nhan:s.nhom(giay,*s.nhan(l,t,k.nhan,h=30),moc=moc) if False else s.mot(giay,s.tb(l,t,r-l,[k.nhan],b=True,mau=M['mau_phu']),moc=moc);t+=34
            cot=k._cot(r-l);H=k._hang(cot);du=min(max(0,(b-t-sum(H))/len(H)),12);H=[h+du for h in H];sang=int(M['nhan'][:2],16)*.3+int(M['nhan'][2:4],16)*.59+int(M['nhan'][4:],16)*.11<150
            y0=t+max(0,(b-t-sum(H))/2 if b-t-sum(H)<60 else 0);T=[[' ' if cong_thuc.co(v) else v for v in r_] for r_ in k.b['bang']];can=[('Center' if j==0 or all(len(str(x[j]))<16 for x in cong_thuc.phang(k.b['bang'])[1:]) else 'Left') for j in range(len(cot))]
            s.mot(giay,s.bang(l,y0,cot,H,T,dau=M['nhan'],dau_chu='lt1,00' if sang else None,cot0=M['nhat'] if k.b.get('cot_dau',True) else 'FFFFFF',vien=M['vien'],canh=can,dam0=k.b.get('cot_dau',True),pad=6),moc=moc)
            O=[s.tb(l+sum(cot[:j])+10,y0+sum(H[:i]),cot[j]-20,v,h=H[i],va='m',b=i==0 or j==0 and k.b.get('cot_dau',True),mau='lt1,00' if i==0 and sang else 'dk1,00',align='Center' if i==0 else can[j]) for i,r_ in enumerate(k.b['bang']) for j,v in enumerate(r_) if cong_thuc.co(v)]
            if O:s.nhom(giay,*O,moc=moc)                       # ô có công thức: ô bảng để trống, công thức đặt đè lên
            return
        t+=k.ho();it=[s.the(l,t,r,b,nen,M['vien'] if k.ket else None,1.5)]
        if k.loai=='anh':it+=k._ve_anh(l+12,t+(26 if k.nhan_ngoai else 10),r-12,b-10)
        else:
            tt=t+(24 if k.nhan_ngoai else 8);W=r-l-2*k.LE;kieu=dict(va='m',align='Center' if k.ket or len(k.chu)==1 and len(k._dong(W))<=1 and not k.nhan else 'Left')
            a=k.ben(W,b-tt-10)[1] if len(k.anh)==1 else None
            if a:it+=k._ve_anh(r-k.LE-a,tt+2,r-k.LE+4,b-10);it.append(s.tb(l+k.LE,tt,W-a-14,k.chu,h=b-tt-8,**kieu))
            elif k.anh:
                h=k._cao(k.chu,W)+8;it.append(s.tb(l+k.LE,tt+2,W,k.chu,h=h));it+=k._ve_anh(l+12,tt+h+4,r-12,b-10)
            else:it.append(s.tb(l+k.LE,tt,W,k.chu,h=b-tt-8,**kieu))
        if k.nhan_ngoai:it+=k._nhan(l,t,r)
        s.nhom(giay,*it,moc=moc)
    def _dong(k,w):f,pt=k.s.M['than'];return [x for q in layout(doc(k.phang,fam=f,pt=pt),w)[1] for x in q]
    def _nhan(k,l,t,r):
        f,pt=k.s.M['dau'];w=layout(doc([k.nhan],fam=f,pt=pt,b=True),2000)[1][0][0][1]+44
        if w>r-l-20:k.s.warn.append(('NHÃN DÀI HƠN KHUNG',k.nhan));w=r-l-20
        return k.s.nhan(l+20 if w<r-l-60 else l+(r-l-w)/2,t-21,k.nhan,w=w)
def chia(n):
    """mọi cách chia n khối liên tiếp thành các hàng, mỗi hàng 1 đến 4 khối"""
    if n==0:yield [];return
    for a in range(1,min(4,n)+1):
        for r in chia(n-a):yield [a]+r
def dan(s,B,L,T,R,Bt,ep=None):
    """dàn các khối vào khung (L,T,R,Bt). Trả về [(khối,l,t,r,b)] theo thứ tự hiện và số px thiếu.
    ep: cách xếp do người ghi trong "hang": [3, 1] là số khối mỗi hàng, "anh_phai" hoặc "anh_trai" là dồn ảnh về một cột"""
    W=R-L;H=Bt-T;n=len(B);UV=[]
    def hang(K,TL,w0,x0,h_co):
        w=w0-G_*(len(K)-1);ws=[w*q for q in TL];h=max(k.do(x) for k,x in zip(K,ws));return ws,h
    TY={1:[(1,)],2:[(.5,.5),(.6,.4),(.4,.6),(.68,.32),(.32,.68)],3:[(1/3,)*3,(.4,.3,.3),(.3,.4,.3),(.3,.3,.4)],4:[(.25,)*4]}
    def xep(K,w0,x0,t0,h0,chia_):
        """trả về (điểm phạt, vị trí) cho một cách chia hàng"""
        i=0;HG=[];P=0
        for a in chia_:
            q=K[i:i+a];i+=a;best=None
            for TL in TY[a]:
                ws,h=hang(q,TL,w0,x0,h0);p=sum(k.hep(x) for k,x in zip(q,ws))+h*.12+(0 if len(set(TL))==1 else 2);bang=[k for k in q if k.loai=='bang']
                if bang and a>2:p+=60
                hc=[k.do(x) for k,x in zip(q,ws)];p+=(max(hc)-min(hc))*.06
                if best is None or p<best[0]:best=(p,ws,h,q)
            P+=best[0];HG.append(best)
        tong=sum(h[2] for h in HG)+G_*(len(HG)-1);du=h0-tong
        if du<-.5:P+=300-du*4
        muon=[max(0,max(k.dep(x) for k,x in zip(h[3],h[1]))-h[2]) for h in HG];tm=sum(muon) or 1;them=[m*min(1,max(0,du)/tm) for m in muon];con=max(0,du)-sum(them)
        P+=con*.10
        for h,th in zip(HG,them):
            for k,x in zip(h[3],h[1]):
                if k.anh:
                    if k.loai=='chu' and len(k.anh)==1:dt=k.ben(x-40,h[2]+th-k.ho()-20)[0]
                    else:cao=h[2]+th-k.ho()-20-k._ct_cao(x)-(0 if k.loai=='anh' else k._cao(k.chu,x-40)+12);bx=(x-24-12*(len(k.anh)-1))/len(k.anh);dt=min(min(bx/q_,max(cao,1))**2*q_ for q_ in k.ti)
                    P+=max(0,230-dt**.5)*.16
        P+=(len(HG)-1)*1.5;y=t0+min(con/2,16);o=[]
        for h,th in zip(HG,them):
            hh=h[2]+th;x=x0
            for k,w in zip(h[3],h[1]):o.append((k,x,y,x+w,y+hh));x+=w+G_
            y+=hh+G_
        return P,o,max(0,-du)
    kb=(lambda b:Bt if b is None else b)
    for c in [ep] if isinstance(ep,list) else [] if ep else chia(n) if n<=7 else [[1]*n,[2]*(n//2)+[1]*(n%2),[3]*(n//3)+([n%3] if n%3 else [])]:
        UV.append(xep(B,W,L,T,H,c))
    # cột ảnh bên phải (hoặc trái), chữ xếp bên còn lại
    A=[k for k in B if k.loai=='anh'];C=[k for k in B if k.loai!='anh']
    nho=lambda o2:sum(max(0,300-min(r-l-24,(b-t_-20-k._ct_cao(r-l))*k.ti[0])) for k,l,t_,r,b in o2)*.4 if ep else 0      # người đã chọn cột ảnh thì ưu tiên ảnh to
    if A and C and not isinstance(ep,list) and (ep or len(C)<=4 and len(A)<=3):
        if ep and len(C)>1:                            # ảnh cạnh các khối đầu, khối chữ cuối trải hết bề ngang ở dưới
            cu=C[-1]
            for q in(.38,.44,.5,.56,.62,.68,.74):
                wt=W*q-G_/2;wa=W-wt-G_;xt,xa=(L,L+wt+G_) if ep=='anh_phai' else (L+wa+G_,L);hc=cu.do(W)
                p1,o1,t1=xep(C[:-1],wt,xt,T,H-hc-G_,[1]*(len(C)-1));p2,o2,t2=xep(A,wa,xa,T,H-hc-G_,[1]*len(A));y=max(z[4] for z in o1+o2)+G_;o=o1+o2+[(cu,L,y,R,y+hc)]
                UV.append((p1+p2+4+nho(o2),[next(z for z in o if z[0] is k) for k in B],max(t1,t2)))
        for q in(.38,.44,.5,.56,.62,.68,.74) if ep else(.5,.56,.62,.68):
            for phai in(ep=='anh_phai',) if ep else(True,False):
                wt=W*q-G_/2;wa=W-wt-G_;xt,xa=(L,L+wt+G_) if phai else (L+wa+G_,L)
                p1,o1,t1=xep(C,wt,xt,T,H,[1]*len(C));p2,o2,t2=xep(A,wa,xa,T,H,[1]*len(A));o=o1+o2
                UV.append((p1+p2+3+nho(o2)+(0 if phai else 1.5)+(4 if B.index(A[0])==0 and phai else 0),[next(z for z in o if z[0] is k) for k in B],max(t1,t2)))
    return min(UV,key=lambda x:x[0]) if UV else None
def _chon(PA):
    """cách dàn tốt nhất: đủ chỗ trước, đẹp sau"""
    return min((q for q in PA if q),key=lambda q:(max(0,q[2]),q[0]))
def _tren_den(f,day,ne):
    """dàn trải hết bề ngang, ở giữa slide. Gom hẳn phía trên nhân vật mà không xấu hơn mấy thì chọn cách đó để giữ được nhân vật"""
    a=f(day)
    if not ne or a is None or not any(r>ne[0] and b>ne[1] for _,_,_,r,b in a[1]):return a
    b=f(ne[1]-8);return b if b and b[2]<=0 and (a[2]>0 or b[0]<=a[0]+8) else a
def dan_cap(s,B,t,day,ep,ne):
    """dàn theo phân cấp. ne: góc trên trái của nhân vật, nằm gọn phía trên được thì tốt. Trả về (điểm phạt, vị trí, px thiếu, đường nối) hoặc None nếu slide này không cần"""
    ro=any(k.cap for k in B)
    if isinstance(ep,list) or not(ro or any(k.ket for k in B) and len(B)>1):return None
    def thu(t0):
        return _tren_den(lambda d:phan_cap.dan(s,B,60,t0,1020,d,dan,ep),day,ne)
    phan_cap.CHAT[0]=False;b=thu(t)
    if b[2]>0 and ro:                                  # chật: bớt lề và khoảng hở, rồi mới cho ảnh nhỏ lại
        phan_cap.CHAT[0]=True
        for e in(1,.62):
            for k in B:k.ep=e;k._d={}
            b=thu(t-6)
            if b[2]<=0:break
        return b
    return b if ro or b[2]<=0 else None                # kế hoạch không ghi bậc: chật thì để cách xếp thường thử
def noi_dung(s,S,t):
    m0=len(lib.RONG);B=[Khoi(s,b) for b in S['khoi']];NUT=S.get('lop') or [];ep=S.get('hang');day=590-(58 if NUT else 0);t+=14;ne=s.den and s.den[:2]
    if S.get('bo_cuc'):mau_bo_cuc.ve(s,S,B,t,day,ne);return nut_lop(s,NUT,540) if NUT else None
    if S.get('tam'):phan_cap.so_do(s,B,S['tam'],t,day,ne);return nut_lop(s,NUT,540) if NUT else None
    def thu():
        return _tren_den(lambda d:dan(s,B,60,t,1020,d,ep),day,ne)+([],)
    kq=dan_cap(s,B,t,day,ep,ne) or thu()
    if kq[2]>0 and not any(k.cap for k in B):            # chật: cho ảnh nhỏ bớt rồi dàn lại, chữ vẫn giữ cỡ quy định
        for k in B:k.ep=.62;k._d={}
        q=thu();kq=q if q[2]<kq[2] else kq
    p,o,thieu,N=kq
    if thieu>0:s.warn.append((f'CHẬT: thiếu {thieu:.0f}px chiều cao, bớt chữ hoặc bỏ bớt ảnh (không tự thu nhỏ cỡ chữ)',s.ten))
    del lib.RONG[m0:]          # các lần đo thử không tính
    for i,(k,l,tt,r,b) in enumerate(o):
        for con,cha,X,y in N:
            if con is k:phan_cap.ve_noi(s,.5+i,cha,X,y)
        k.ve(.5+i,l,tt,r,b)
    if NUT:nut_lop(s,NUT,540)
# ================================================================ bảng nổi và trắc nghiệm
def nut_lop(s,DS,t):
    """hàng nút ở đáy slide, bấm nút nào thì mở bảng nổi của nút đó"""
    f,pt=s.M['dau'];ws=[layout(doc([d['nut']],fam=f,pt=pt,b=True),2000)[1][0][0][1]+60 for d in DS];tong=sum(ws)+16*(len(ws)-1);bot=min(28,max(0,-(-(tong-960)//len(ws))));ws=[w-bot for w in ws];tong-=bot*len(ws)      # nút hẹp lề lại khi hàng nút dài quá
    x=540-tong/2
    if tong>960:s.warn.append(('CÁC NÚT MỞ BẢNG NỔI RỘNG QUÁ SLIDE',str(round(tong))))
    for i,(d,w) in enumerate(zip(DS,ws)):
        e=s.nut(x,t,x+w,t+44,d['nut']);y=s.lop(d['nut']);bang_noi(y,d);s.bam(e,'hien_lop',y);s.mot(.5+len(s.khoi),e,moc=d.get('moc'));x+=w+16
def bang_noi(y,d):
    k=Khoi(y,{q:d[q] for q in('chu','anh','chu_thich') if d.get(q)});td=d.get('tieu_de') or d['nut'];w=780 if k.anh or len(' '.join(str(c) for c in k.chu))>160 else 640;h=min(max(k.do(w-40)+130,240),540)
    if k.anh:h=min(max(h,430),540)
    if k.do(w-40)+130>540:y.warn.append(('CHẬT TRONG BẢNG NỔI',d['nut']))
    l,t=540-w/2,304-h/2;f,pt=y.M['dau'];y.mot(0,y.mo_nen(),False)
    it=[y.the(l,t,l+w,t+h,'FFFFFF',y.M['vien'],2,bong=False),y.tb(l+24,t+18,w-48,td,font=f,pt=pt,b=True,mau=y.M['mau_dau'],align='Center')]
    y.nhom(0,*it,mo=False);kw=k.b;kw['nen']='nhat' if k.loai=='chu' and not k.anh else None;k.ve(0,l+20,t+58,l+w-20,t+h-66)
    n=y.nut(540-70,t+h-54,540+70,t+h-12,'Đóng');y.bam(n,'dong_lop',y);y.mot(0,n,False)
def phan_hoi(s,ten,tieu,x,mau,nut,am=None):
    y=s.lop(ten);y.am=am;P=doan(x);h=min(max(y.cao(P,640)+150,210),520);l,tt=540-360,304-h/2;M=s.M;f,pt=M['dau'];y.mot(0,y.mo_nen(),False);n=y.nut(540-90,tt+h-58,540+90,tt+h-14,nut,nen=mau)
    if y.cao(P,640)+150>520:s.warn.append(('CHẬT TRONG PHẢN HỒI',ten))
    y.nhom(0,y.the(l,tt,l+720,tt+h,'FFFFFF',mau,3,bong=False),y.tb(l+40,tt+22,640,tieu,font=f,pt=pt,b=True,mau='#'+mau,align='Center'),y.tb(l+40,tt+62,640,P,h=h-130,va='m',align='Center' if len(P)==1 or tieu!='Chính xác' and len(P)==2 else 'Left'));y.bam(n,'dong_lop',y);y.mot(0,n,False);return y
def trac_nghiem(s,S,t):
    ph=lambda *a,**k:phan_hoi(s,*a,**k)
    M=s.M;A=S['dap_an'];n=len(A);A=[re.sub(r'^\s*[A-Fa-f][.)]\s*','',a) for a in A] if all(re.match(r'\s*'+x+r'[.)]\s*\S',a,re.I) for x,a in zip('ABCDEF',A)) else A;d=S['dung'];d=[d] if isinstance(d,str) else d;nhieu=len(d)>1 or S.get('nhieu');anh=S.get('anh');t+=12
    wq=960 if not anh else 610;CH=doan(S['cau_hoi']);hq=max(s.cao(CH,wq-48)+28,64);s.nhom(.5,s.the(60,t,60+wq,t+hq,M['nhat']),s.tb(84,t,wq-48,CH,h=hq,va='m'))
    if anh:
        a=anh[0] if isinstance(anh,list) else anh;ct=S.get('chu_thich');dy=min(540,s.den[1]-8) if s.den else 540;s.nhom(.5,s.the(686,t,1020,dy),s.anh(a,698,t+10,310,dy-t-20-(34 if ct else 0),alt=ct or 'Hình của câu hỏi'),*([s.chu(698,dy-34,310,ct)] if ct else []))
    day=536;y0=t+hq+18;ng=[]
    CT_=(1,2) if max(len(a) for a in cong_thuc.phang(A))>42 or anh else (2,1);xg=60+wq/2;CH_=[(wq,536,c) for c in CT_]
    if s.den and 60+wq>s.den[0]-8:CH_=[(wq,s.den[1]-8,c) for c in CT_]+[(2*(s.den[0]-12-540),536,c) for c in CT_]+CH_      # giữ nhân vật: đáp án nằm hẳn phía trên, không đủ chỗ thì hẹp đều hai bên; vẫn chật thì trải hết, nhân vật tự bỏ
    for wd,day,cot in CH_:
        w=(wd-(cot-1)*18)/cot;hang=-(-n//cot);cao=[max(s.cao([f'{"ABCDEF"[i]}. {A[i]}' for i in range(r*cot,min(n,r*cot+cot))][k:k+1],w-52) for k in range(min(cot,n-r*cot)))+24 for r in range(hang)]
        if sum(max(52,c) for c in cao)+14*(hang-1)<=day-y0:break
    cao=[max(52,c) for c in cao];du=min(22,max(0,(day-y0-sum(cao)-14*(hang-1))/hang));cao=[c+du for c in cao]
    if sum(cao)+14*(hang-1)>day-y0+.5:s.warn.append((f'CHẬT: đáp án thiếu {sum(cao)+14*(hang-1)-day+y0:.0f}px',S['cau_hoi'][:50]))
    O=[];y=y0;nen_ct={}
    for r in range(hang):
        for k in range(cot):
            i=r*cot+k
            if i>=n:break
            l=xg-wd/2+k*(w+18);ct=cong_thuc.co(A[i]);rc=width('D. ',M['than'][0],True,False,M['than'][1]*PX);e=s.the(l,y,l+w,y+cao[r],'FFFFFF',M['vien'],2,bong=False,mo=1 if ct else None);chu=f'**{"ABCDEF"[i]}.** {A[i]}'
            if ct:nen_ct[i]=s.the(l,y,l+w,y+cao[r],'FFFFFF',None,bong=False),s.tb(l+26+rc,y,w-52-rc,A[i],h=cao[r],va='m')      # công thức nằm dưới, khung bấm trong suốt nằm trên
            settext(e,s.tb(0,0,w-52,f'**{"ABCDEF"[i]}.**' if ct else chu,align='Left').find('text').text)
            e.set('name','Dap an '+'ABCDEF'[i]);e.set('vertAlign','m')
            m=e.find('textMargin');[m.set(a,v) for a,v in zip('ltrb',('26','5','26','5'))]
            s.trang_thai(e,Hover=(M['nhat'],M['nhan'],2),Selected=(M['nhat'],M['nhan'],3),dung=('E3F8E0','2E9E44',3),Sai=('FFE3E1','D64545',3),Disabled=('F1F3F5','C9CED6',2),duc=35 if ct else None) if not nhieu else s.trang_thai(e,Hover=(M['nhat'],M['nhan'],2),Selected=(M['nhat'],M['nhan'],3.5),Disabled=('E3F8E0','2E9E44',3) if 'ABCDEF'[i] in d else ('F1F3F5','C9CED6',2),duc=35 if ct else None)
            O.append(e)
        y+=cao[r]+14
    s.giu_bai=True;pd=S.get('phan_hoi_dung') or 'Chính xác!';ps=S.get('phan_hoi_sai') or 'Chưa chính xác, em hãy thử lại.';hai=n>2 or nhieu   # hai: có hai lượt làm
    DA=' và '.join([', '.join(d[:-1]),d[-1]]) if len(d)>1 else d[0];pc=[f'Đáp án đúng: **{DA}**'+(f'**.** {A["ABCDEF".index(d[0])]}' if len(d)==1 else '')]+[]+doan(S.get('phan_hoi_dung'))
    def hien(giay,i,e):
        if i in nen_ct:s.nhom(giay,*nen_ct[i])
        s.mot(giay,e)
    D=[O['ABCDEF'.index(x)] for x in d];LD=ph('dung','Chính xác',pd,'2E9E44','Đóng','dung.mp3');LS=ph('Sai','Chưa chính xác',ps,'D64545','Làm lại','sai.mp3')
    LH=ph('Het luot','Chưa chính xác',pc,'D64545','Đóng','sai.mp3') if hai else None
    if not nhieu:
        c=D[0];X=[e for e in O if e is not c]                # hai lượt: lượt đầu đánh dấu đáp án sai, lượt sau hiện đáp án đúng rồi khoá
        for e in X:
            K=[q for q in X if q is not e];chua=[(e,False,'Sai'),(c,False,'dung')]
            s.bam(e,'hien_lop',LS,neu=chua+[(q,False,'Sai') for q in K])
            for q in K:s.bam(e,'hien_lop',LH,neu=chua+[(q,True,'Sai')])
            s.bam(e,'doi',e,'Sai',neu=[(c,False,'dung')])
            for q in K:s.bam(e,'doi',c,'dung',neu=[(q,True,'Sai')])
        if s.B.diem:
            for q in X:s.bam(c,'bien',s.B.diem,5,neu=[(c,False,'dung'),(q,True,'Sai')],phep='add')
            s.bam(c,'bien',s.B.diem,10,neu=[(c,False,'dung')]+[(q,False,'Sai') for q in X],phep='add')
        s.bam(c,'hien_lop',LD,neu=[(c,False,'dung')]);s.bam(c,'doi',c,'dung')
        for i,e in enumerate(O):hien(1.5+i,i,e)
    else:
        for i,e in enumerate(O):hien(1.5+i,i,e)
        # trạng thái của nút giữ lượt làm: Normal lượt 1, Lan2 lượt 2, Xong đã khoá; Rong, Rong2 chỉ dùng trong một lần bấm khi chưa chọn gì
        LT=ph('Chua chon','Chưa làm xong','Em hãy chọn đáp án rồi bấm Kiểm tra.','C77700','Đóng')
        b=s.nut(540-100,548,540+100,592,'Kiểm tra');v=(M['nhan'],M['nhan'],0);s.trang_thai(b,Lan2=v,Rong=v,Rong2=v,Xong=('C9CED6','C9CED6',0));khac=lambda *T:[(b,False,x) for x in T];trong=[(e,False,'Selected') for e in O];het=[(e,e in D,'Selected') for e in O];lech=[(e,e not in D,'Selected') for e in O]
        s.bam(b,'doi',b,'Rong2',neu=[(b,True,'Lan2')]+trong);s.bam(b,'doi',b,'Rong',neu=khac('Lan2','Rong2','Xong')+trong)
        for x in('Rong','Rong2'):s.bam(b,'hien_lop',LT,neu=[(b,True,x)])
        if s.B.diem:s.bam(b,'bien',s.B.diem,5,neu=[(b,True,'Lan2')]+het,phep='add');s.bam(b,'bien',s.B.diem,10,neu=khac('Lan2','Rong','Rong2','Xong')+het,phep='add')
        s.bam(b,'hien_lop',LD,neu=khac('Xong')+het)
        for q in lech:s.bam(b,'hien_lop',LH,neu=[(b,True,'Lan2'),q])
        for q in lech:s.bam(b,'hien_lop',LS,neu=khac('Lan2','Rong','Rong2','Xong')+[q])
        s.bam(b,'doi',b,'Xong',neu=khac('Rong','Rong2')+het)
        for q in lech:s.bam(b,'doi',b,'Xong',neu=[(b,True,'Lan2'),q])
        for q in lech:s.bam(b,'doi',b,'Lan2',neu=khac('Rong','Rong2','Xong')+[q])
        s.bam(b,'doi',b,'Normal',neu=[(b,True,'Rong')]);s.bam(b,'doi',b,'Lan2',neu=[(b,True,'Rong2')])
        for e in O:s.bam(b,'doi',e,'Disabled',neu=[(b,True,'Xong')])
        s.mot(1.5+len(O),b)
    s.khoa_dap_an(xg-wd/2,y0-6,xg+wd/2,596)
# ================================================================ các kiểu slide
def danh_sach(s,S,so=False):
    """mục tiêu, nội dung bài: danh sách thẻ xếp dọc"""
    M=s.M;f,pt=M['dau'];s.mot(0,s.tb(60,46,960,viet_hoa(S.get('tieu_de') or S['ten']),font=f,pt=pt,b=True,mau=M['mau_dau'],align='Center'),False);Y=S['y'];n=len(Y);D=[];tr=104
    if S.get('phu'):s.mot(0,s.tb(60,84,960,doan(S['phu']),align='Center'),False);tr=124
    for i,x in enumerate(Y):
        a,x=(x if isinstance(x,list) else (str(i+1),x));D.append((a,doan(x)))
    wa=max(max(layout(doc([a],fam=f,pt=pt,b=True),900)[1][0][0][1] for a,_ in D)+36,64);PA=[(110,970,560,16)]
    if s.den:PA=[(110,970,s.den[1]-8,22)]+PA      # danh sách nằm hẳn trên nhân vật; không đủ chỗ thì trải xuống, nhân vật bị che sẽ tự bỏ
    for L,R,D_,v0 in PA:
        w=R-L-wa-44;CH=[s.cao(x,w) for _,x in D];co=D_-tr;h=[[max(c+v,64) for c in CH] for v in(28,22,16) if v>=v0];H=next((q for q in h if sum(q)+(12 if v0>16 else 8)*(n-1)<=co),None)
        if H:break
    H=H or [c+16 for c in CH];ho=min(30,(co-sum(H))/max(1,n))
    if sum(H)+8*(n-1)>co:s.warn.append((f'CHẬT: danh sách thiếu {sum(H)+8*(n-1)-co:.0f}px',s.ten))
    ho=max(8,ho);t=tr+max(0,(co-sum(H)-ho*(n-1))/2)*.6
    for i,((a,x),h) in enumerate(zip(D,H)):
        s.nhom(.5+i,s.the(L,t,R,t+h),s.the(L,t,L+wa,t+h,M['nhan'],bong=False),s.tb(L,t,wa,a,h=h,va='m',font=f,pt=pt,b=True,mau='lt1,00',align='Center'),s.tb(L+wa+22,t,w,x,h=h,va='m'));t+=h+ho
def phan(s,S):
    """slide chuyển phần. "y": các mục của phần, thành thẻ nhỏ trong cùng khung, [số, chữ] thì có vòng số"""
    M=s.M;f,pt=M['dau'];td=S.get('tieu_de') or S['ten'];Y=[(str(y[0]),y[1]) if isinstance(y,list) else (None,y) for y in S.get('y') or []];m=re.match(r'^((?:PHẦN|CHƯƠNG)\s+[IVX\d]+)\s*[.:\-–]?\s*(.+)$',td,re.I);P=[viet_hoa(td)] if Y or not m else [m[1].upper()+'.',viet_hoa(m[2])];K=dict(font=f,pt=30,b=True,mau=M['mau_dau'],align='Center',ls=27);h=s.cao(P,720,**K)
    phu=doan(S.get('phu')) if S.get('phu') else [];hp=s.cao(phu,680)+16 if phu else 0;n=len(Y);w=min(230,(700-18*(n-1))/n) if n else 0;so=any(a for a,_ in Y);hy=max(s.cao(c,w-24,b=True,align='Center') for _,c in Y)+(62 if so else 44) if Y else 0;kh=(26+24*so) if Y else 0;tong=h+hp+kh+hy;cao=max(170,tong+70);t=300-cao/2;kg=M.get('phan_khung')
    if kg and cao<=kg[3]-kg[1]+20:cao=min(cao,kg[3]-kg[1]);t=(kg[1]+kg[3]-cao)/2           # template đã có sẵn khung thì đặt chữ vào khung đó
    else:s.mot(0,s.the(150,t,930,t+cao,'FFFFFF',M['vien'],3,28),False)
    y=t+(cao-tong)/2;s.mot(0,s.tb(180,y,720,P,**K),False)
    if phu:s.mot(.5,s.tb(200,y+h+16,680,phu,align='Center'))
    y+=h+hp+kh
    for i,(a,c) in enumerate(Y):
        l=540-(w*n+18*(n-1))/2+i*(w+18);s.nhom(1+i,s.the(l,y,l+w,y+hy,M['nhat'],M['vien'],1.5,bong=False),*(s.sotron(l+w/2,y,a,d=46) if a else []),s.tb(l+12,y+(18 if so else 0),w-24,c,h=hy-(18 if so else 0),va='m',b=True,mau=M['mau_dau'],align='Center'))
def vi_tri(K):return [i for i,S in enumerate(K['slide'],1) if not S.get('ngoai_ppt')]
def dung_bai(K,ra,V,nho=None):
    soat(K,V);mm=tim_mon(K['mon'],K['ma']);cong_thuc.bo_cuc.DUNG=bool(K['cong_thuc_dung'] if 'cong_thuc_dung' in K else MON[mm].get('cong_thuc_dung'));tp=os.path.join(V,K['template']) if K.get('template') else (sorted(glob.glob(V+'/T_*.story')) or [None])[0]
    if not tp:raise SystemExit(f'DỪNG: chưa có template. Chép file template của môn vào {V} và đặt tên bắt đầu bằng T_, ví dụ T_mon.story')
    lib.TU_MAU[:]=dam_mau.luat(K.get('tu_mau'))
    B=Bai(K['ma'],K['mon'],K['ten'],tp,V+'/ppt.pptx',V+'/hinh_anh',{k:(v,'') if isinstance(v,str) else tuple(v) for k,v in (K.get('nguon_anh') or {}).items()});ten=set()
    B.kieu_the=K.get('kieu_the','dai')
    if K.get('diem'):B.diem=B.bien('tongdiem','num',0)
    for i,S in enumerate(K['slide'],1):
        k=S['kieu'];td=re.sub(r'\*\*|~|[_^`]','',S.get('ten') or S.get('tieu_de') or K['ten']);T=td;q=2
        if S.get('phu') and not S.get('ten') and k=='noi_dung':T=td=f'{td}: {S["phu"]}' if isinstance(S['phu'],str) else td
        while T in ten:T=f'{td} ({q})';q+=1
        ten.add(T)
        if S.get('ngoai_ppt'):B.them+=1
        if k=='bia':B.bia(K.get('chuong') or '');ten.add(B.ten);continue
        s=B.slide('phan' if k=='phan' and B.M['vo'].get('phan') is not None else 'muctieu' if k in('muc_tieu','noi_dung_bai') else 'noidung',T,int(bool(S.get('con'))))
        if k=='phan':phan(s,S)
        elif k in('muc_tieu','noi_dung_bai'):danh_sach(s,S)
        else:
            t=s.tieude(S.get('tieu_de') or S['ten'],S.get('phu'),S.get('so'),t=s.M.get('tieude_t',30) if not S.get('phu') else 22)
            if B.diem and k in('trac_nghiem',)+bai_tap.DANG:q=s.tb(72,555,250,f'Điểm: %{B.diem["name"]}%',b=True);q.set('name','Diem');s.mot(0,q,False)
            if k in bai_tap.DANG:bai_tap.bai_tap(s,S,t+12,lambda *a:phan_hoi(s,*a))
            else:(trac_nghiem if k=='trac_nghiem' else noi_dung)(s,S,t)
    CT={}
    for i,S in enumerate(K['slide'],1):
        for b in [S]*(S['kieu']=='trac_nghiem')+(S.get('khoi') or [])+(S.get('lop') or []):
            a=b.get('anh');a=a if isinstance(a,list) else [a] if a else [];c=b.get('chu_thich');c=[x for x in(c if isinstance(c,list) else [c]) if x]
            if len(a)>len(c) and len(c)!=1:CT.setdefault(i,[]).extend(a[len(c):])
    pl=[i for i,S in enumerate(K['slide'],1) if phan_cap.phang_lang(S)]
    if pl:print('  (xem lại) các khối đang to bằng nhau, chưa thấy ý nào là chính: slide',', '.join(map(str,pl)),'| ghi "bac", "trong_tam", "ket" theo KE_HOACH.md, mục Phân cấp')
    for x in dam_mau.kiem(K,V):print('  (xem lại)',x)
    if CT:print('  (xem lại) ảnh chưa có chú thích:','; '.join(f'slide {i}: {", ".join(v)}' for i,v in CT.items()))
    B.nap_giong({i:S['loi_thoai'] if isinstance(S['loi_thoai'],str) else '\n'.join(S['loi_thoai']) for i,S in enumerate(K['slide'],1) if S.get('loi_thoai')},{i:[S['giong']] if isinstance(S['giong'],str) else S['giong'] for i,S in enumerate(K['slide'],1) if S.get('giong')},{i for i,S in enumerate(K['slide'],1) if S.get('giong') is False or K.get('giong') is False},vi_tri(K),{i for i,S in enumerate(K['slide'],1) if S.get('giong_du')})
    if B.them:open(ra[:-6]+'_ngoai_ppt.txt','w').write(' '.join(str(i) for i,S in enumerate(K['slide'],1) if S.get('ngoai_ppt')))
    B.ghi(ra,nho);return B
def doc_ke_hoach(p):
    try:t=open(p,encoding='utf-8-sig').read();json.loads(t)
    except ValueError as e:raise SystemExit(f'DỪNG: {p} không phải JSON hợp lệ: {e}')
    return json.loads(re.sub(r'(?<!\w)([a-zα-ω]) – ([a-zα-ω])(?!\w)','\\1\u00a0–\u00a0\\2',t))      # (v – t) không bị ngắt giữa dòng
if __name__=='__main__':dung_bai(doc_ke_hoach(sys.argv[1]),sys.argv[2],sys.argv[3],sys.argv[4] if len(sys.argv)>4 else None)
