"""Vẽ hình minh hoạ bằng code cho Vật lí, Hoá học, Sinh học, Địa lí. Không dùng AI tạo ảnh.
  python3 ve_hinh.py ve <thư mục đầu vào> [tên hình...]         vẽ các file hinh_ve/<tên ảnh>.json thành hinh_ve/ra/<tên ảnh>.png
  python3 ve_hinh.py duyet <thư mục đầu vào> <tên hình|tat_ca> "<người duyệt>"   ghi nhận NGƯỜI đã duyệt hình
Cách viết file mô tả: xem VE_HINH.md. Hình đổi sau khi duyệt thì phải duyệt lại."""
import chung,sys,os,json,re,glob,hashlib,subprocess,tempfile,base64,html,datetime
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ve_co_ban import *
import ve_tu_do
from ve_mon import KIEU
import hinh_can
HERE_=os.path.dirname(os.path.abspath(__file__));PHONG=3
CHUNG=('kieu','can_cu','kiem','sgk','phai_co','cho_phep','them','ghi_chu')
class Theo(dict):
    """nhớ trường nào đã được dùng, để báo trường gõ sai"""
    def __init__(s,*a):super().__init__(*a);s.dung=set()
    def get(s,k,d=None):s.dung.add(k);return super().get(k,d)
    def __getitem__(s,k):s.dung.add(k);return super().__getitem__(k)
CHUAN=lambda s:re.sub(r'\s+','',tron(s)).lower()
def soat_chu(h,k):
    """các lỗi chữ trong hình hay bị trả bài"""
    L=[]
    for _,s,_ in h.hop_chu():
        if re.search(r'\bhình\s*\d+([.,]\d+)?\b|\bsgk\b|sách giáo khoa',s,re.I):L.append(f'chữ "{s}": không ghi số hình hay tên SGK trong hình')
        if re.fullmatch(r'\(?[a-hA-H]\)',s.strip()):L.append(f'chữ "{s}": không đánh (a), (b), (c), ghi thẳng tên từng phần')
    co=''.join(CHUAN(s.replace('\\','')) if 0 else re.sub(r'\s+','',s).lower() for _,s,_ in h.hop_chu())
    for x in k.get('phai_co') or []:
        if CHUAN(x) not in co:L.append(f'thiếu "{tron(x)}" (ghi trong "phai_co")')
    return L
def mot(p,M,K,V):
    """vẽ một file mô tả. Trả về (Hinh, chuỗi svg, mô tả)"""
    ten=hinh_can.goc(p)
    try:k=json.load(open(p,encoding='utf-8-sig'))
    except ValueError as e:raise LoiVe(f'JSON hỏng: {e}')
    if not isinstance(k,dict) or k.get('kieu') not in KIEU:raise LoiVe(f'"kieu" phải là một trong {", ".join(KIEU)}')
    k=Theo(k);h=Hinh(M)
    if not str(k.get('can_cu') or '').strip():h.loi.append('thiếu "can_cu": ghi nội dung khoa học lấy từ đâu (SGK trang nào, kịch bản, nguồn số liệu)')
    if any(not isinstance(q,dict) or not str(q.get('y') or '').strip() or not str(q.get('nguon') or '').strip() for q in(k.get('kiem') or [])):h.loi.append('mỗi mục trong "kiem" phải có "y" (chi tiết khoa học trong hình) và "nguon" (đọc ở đâu mà biết đúng)')
    if not k.get('kiem'):h.nhac.append('chưa có "kiem": ghi từng chi tiết khoa học đã đối chiếu, chưa có thì không duyệt được')
    f=k.get('sgk')
    if f and not os.path.isfile(os.path.join(V,'hinh_sgk',f)):h.loi.append(f'không có file hinh_sgk/{f}')
    x=next((x for x in K if ten in(hinh_can.goc(x['ten']),hinh_can.goc(x['gui']))),None)
    if x and (x['loai']=='that' or x['loai']!='ve' and k['kieu']=='tu_do') and not k.get('cho_phep'):h.loi.append(f'ảnh này đang xếp loại "{hinh_can.TEN[x["loai"]]}" vì {x["vi"]}. Người dùng đồng ý cho vẽ thì ghi "cho_phep": "ai đồng ý, vì sao"')
    try:
        KIEU[k['kieu']](h,k)
        if k.get('them'):ve_tu_do.them(h,k['them'])
    except (KeyError,IndexError,TypeError,ValueError,ZeroDivisionError) as e:raise LoiVe(f'dữ liệu sai hoặc thiếu trường ({type(e).__name__}: {e})')
    thua=[t for t in k if t not in k.dung and t not in CHUNG]
    if thua:h.loi.append(f'trường không dùng được trong kiểu {k["kieu"]}: {", ".join(thua)}')
    return h,h.svg(),k
def soat_mau(h,png):
    """chữ phải tương phản với nền ngay dưới nó. Nền trong suốt coi là trắng"""
    from PIL import Image
    im=Image.open(png).convert('RGBA');n=Image.new('RGBA',im.size,'white');n.alpha_composite(im);n=n.convert('RGB');L=[]
    for b,s,mau in h.hop_chu():
        q=[round((v-h.goc[i%2])*PHONG) for i,v in enumerate(b)];c=n.crop((max(0,q[0]-3),max(0,q[1]),min(n.width,q[2]+3),min(n.height,q[3]))).quantize(6).convert('RGB').getcolors(1<<20) or []
        if not c:continue
        t=sum(v for v,_ in c)
        for v,m in c:
            if v>.22*t and tuong_phan('#%02X%02X%02X'%m,mau)<3 and max(abs(a-int(mau[1+2*i:3+2*i],16)) for i,a in enumerate(m))>12:L.append(f'chữ "{s[:30]}" khó đọc trên nền #%02X%02X%02X'%m);break
    return L
def duyet_cua(V):
    try:return json.load(open(os.path.join(V,'hinh_ve','_DUYET.json'),encoding='utf-8'))
    except (OSError,ValueError):return {}
def tt(V,ten):
    """thông tin hình đã vẽ: rộng, cao, cỡ chữ nhỏ nhất, căn cứ, người duyệt"""
    try:q=json.load(open(os.path.join(V,'hinh_ve','ra',ten+'.json'),encoding='utf-8'))
    except (OSError,ValueError):return None
    d=duyet_cua(V).get(ten);q['duyet']=d if d and d.get('ma')==q['ma'] else None;return q
def ghi_chu(V,p):
    """câu ghi vào file Excel nguồn ảnh cho hình vẽ bằng code"""
    import kem_chu
    q=(tt(V,hinh_can.goc(p)) if hinh_can.la_ve(p) else (kem_chu.doc(p) or (0,{}))[1]) or {};d=q.get('duyet')
    return 'Vẽ bằng code'+(f', tham khảo: {q["can_cu"]}' if q.get('can_cu') else '')+('. Đã duyệt: '+d['nguoi']+' '+d['ngay'] if d else '. CHƯA CÓ NGƯỜI DUYỆT')
def bang_duyet(V):
    """hinh_ve/_DUYET.html: từng hình cạnh hình SGK tham khảo, để người có chuyên môn so"""
    o=[];b=lambda p:f'data:image/{"png" if p.lower().endswith("png") else "jpeg"};base64,'+base64.b64encode(open(p,'rb').read()).decode();e=html.escape
    for f in sorted(glob.glob(os.path.join(V,'hinh_ve','ra','*.json'))):
        t=hinh_can.goc(f);q=tt(V,t)
        if not q or not os.path.exists(f[:-5]+'.png') or not os.path.exists(os.path.join(V,'hinh_ve',t+'.json')):continue
        s=os.path.join(V,'hinh_sgk',q['sgk']) if q.get('sgk') else '';d=q['duyet']
        o.append(f'<section><h2>{e(t)} <small class="{"ok" if d else "cho"}">{"đã duyệt: "+e(d["nguoi"]) if d else "chưa duyệt"}</small></h2><div class="hai"><figure><img src="{b(f[:-5]+".png")}" style="max-width:{q["rong"]}px"><figcaption>Hình vẽ bằng code</figcaption></figure>'+(f'<figure><img src="{b(s)}"><figcaption>Hình SGK để đối chiếu</figcaption></figure>' if s and os.path.isfile(s) else '')+f'</div><p><b>Căn cứ:</b> {e(q["can_cu"])}</p>'+('<p><b>Đã đối chiếu:</b></p><ul>'+''.join(f'<li>{e(str(c["y"]))} <i>({e(str(c["nguon"]))})</i></li>' for c in q['kiem'])+'</ul>' if q.get('kiem') and not q.get('loi') else '')+(f'<p><b>Phải có:</b> {e(", ".join(q["phai_co"]))}</p>' if q['phai_co'] else '')+(f'<p><b>Lưu ý:</b> {e("; ".join(q["nhac"]))}</p>' if q['nhac'] else '')+'</section>')
    x='<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Duyệt hình vẽ</title><style>body{font:16px/1.5 system-ui,sans-serif;margin:24px auto;max-width:1200px;padding:0 16px;color:#1f2933}section{border:1px solid #d5dae0;border-radius:10px;padding:16px;margin:16px 0}h2{margin:0 0 12px;font-size:19px}small{font-size:14px;font-weight:400;padding:2px 8px;border-radius:8px}.ok{background:#dff3e4}.cho{background:#ffe9c7}.hai{display:flex;gap:20px;flex-wrap:wrap}figure{margin:0;flex:1 1 380px}img{width:100%;height:auto}figcaption{color:#52606d;font-size:14px}</style><h1>Duyệt hình vẽ</h1><p>Máy chỉ kiểm được số liệu, vị trí và chữ. Đúng sai về kiến thức phải do người có chuyên môn xem.</p>'+''.join(o)
    open(os.path.join(V,'hinh_ve','_DUYET.html'),'w',encoding='utf-8').write(x);return len(o)
def ve(V,chi=()):
    from dung import MON,tim_mon
    F=[f for f in sorted(glob.glob(os.path.join(V,'hinh_ve','*.json'))) if not os.path.basename(f).startswith('_') and (not chi or hinh_can.goc(f) in {hinh_can.goc(c) for c in chi})]
    if not F:print('Không có file mô tả hình nào trong hinh_ve/.');return 0
    kp=os.path.join(V,'ke_hoach.json');KJ=json.load(open(kp,encoding='utf-8-sig')) if os.path.exists(kp) else {};K=[];mon=tim_mon(KJ.get('mon'),KJ.get('ma') or '') if KJ.get('mon') else os.environ.get('MON','')
    if mon not in MON:sys.exit('DỪNG: chưa biết môn. Cần ke_hoach.json có "mon" và "ma", hoặc đặt MON=HH10 trước lệnh')
    if mon[:2] not in hinh_can.MON_VE:sys.exit(f'DỪNG: phần vẽ hình chỉ dùng cho {", ".join(hinh_can.MON_VE.values())}')
    if KJ.get('slide'):K=hinh_can.ds_can(V,KJ)
    R=os.path.join(V,'hinh_ve','ra');os.makedirs(R,exist_ok=True);loi=0;X=[];ke=[]
    with tempfile.TemporaryDirectory() as T:
        for f in F:
            t=hinh_can.goc(f)
            try:h,svg,k=mot(f,MON[mon],K,V)
            except LoiVe as e:print(f'  HỎNG  {t}: {e}');loi+=1;[os.remove(os.path.join(R,t+d)) for d in('.png','.net.png','.json') if os.path.exists(os.path.join(R,t+d))];continue
            ma=hashlib.sha256(re.sub(r'<style>.*?</style>','',svg).encode()).hexdigest()[:16];cu=tt(V,t);X.append((t,h,k,ma))
            if not cu or cu['ma']!=ma or not all(os.path.exists(os.path.join(R,t+d)) for d in('.png','.net.png')):
                for d,x in(('',svg),('.net',h.svg(co_chu=False))):open(f'{T}/{t}{d}.svg','w',encoding='utf-8').write(x);ke.append(dict(svg=f'{T}/{t}{d}.svg',png=os.path.join(T,t+d+'.png'),rong=h.rong,cao=h.cao))
        if ke:
            json.dump(ke,open(T+'/ds.json','w'));chung.moi_truong();q=subprocess.run(['node',HERE_+'/ve_hinh.js',T+'/ds.json',str(PHONG)],capture_output=True,text=True)
            if q.returncode:sys.exit('DỪNG: không chụp được hình. '+q.stderr[-600:])
            for x in ke:open(os.path.join(R,os.path.basename(x['png'])),'wb').write(open(x['png'],'rb').read())
        for t,h,k,ma in X:
            L=h.soat()+soat_chu(h,k)+soat_mau(h,os.path.join(R,t+'.png'));json.dump(dict(ma=ma,rong=h.rong,cao=h.cao,chu=h.co,can_cu=str(k.get('can_cu') or ''),sgk=k.get('sgk'),kiem=k.get('kiem') or [],phai_co=[tron(x) for x in k.get('phai_co') or []],nhac=h.nhac,loi=L,nhan=h.chu_that()),open(os.path.join(R,t+'.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
            print(f'  {"SỬA  " if L else "ĐƯỢC "} {t}: {h.rong} x {h.cao}');loi+=bool(L)
            for x in L:print('      LỖI: '+x)
            for x in h.nhac:print('      lưu ý: '+x)
    n=bang_duyet(V);d=sum(1 for t,*_ in X if tt(V,t)['duyet']);print(f'  {len(X)} hình trong hinh_ve/ra/, {d} hình đã có người duyệt. Bảng duyệt: hinh_ve/_DUYET.html')
    if loi:
        print(f'  CÒN {loi} HÌNH PHẢI SỬA.')
        if os.environ.get('NHAP')!='1':return 1
    return 0
def duyet(V,ten,nguoi):
    D=duyet_cua(V);T=[hinh_can.goc(f) for f in glob.glob(os.path.join(V,'hinh_ve','ra','*.json'))] if ten=='tat_ca' else [hinh_can.goc(ten)]
    for t in T:
        q=tt(V,t)
        if not q:sys.exit(f'DỪNG: chưa vẽ hình {t}')
        if q['loi']:sys.exit(f'DỪNG: hình {t} còn lỗi: {"; ".join(q["loi"])}')
        if not q.get('kiem'):sys.exit(f'DỪNG: hình {t} chưa có "kiem". Ghi từng chi tiết khoa học kèm nguồn đã đối chiếu, vẽ lại, đưa người duyệt xem rồi mới ghi nhận')
        D[t]=dict(nguoi=nguoi,ngay=datetime.date.today().strftime('%d/%m/%Y'),ma=q['ma']);print('Đã ghi:',t,'duyệt bởi',nguoi)
    json.dump(D,open(os.path.join(V,'hinh_ve','_DUYET.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1);bang_duyet(V)
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)>=2 and a[0]=='ve':sys.exit(ve(a[1].rstrip('/'),a[2:]))
    if len(a)==4 and a[0]=='duyet':duyet(a[1].rstrip('/'),a[2],a[3])
    else:sys.exit(__doc__)
