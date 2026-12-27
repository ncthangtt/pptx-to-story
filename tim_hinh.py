"""Tìm ảnh thực tế có giấy phép mở cho từng chỗ ảnh của bài, kèm tác giả, giấy phép, trang gốc.
  python3 tim_hinh.py tim <đầu vào> <tên ảnh> "english keywords" ["từ khoá khác"...]   lấy ứng viên về tim_anh/<tên ảnh>/, mở ra xem rồi mới đưa người dùng chọn
  python3 tim_hinh.py chon <đầu vào> <tên ảnh> <số>                                    tải bản gốc vào hinh_anh/, ghi nguồn vào nguon_anh_goc.csv
  python3 tim_hinh.py ghi <đầu vào> <tên ảnh> <file ảnh> "<tác giả>" "<giấy phép>" "<link trang gốc>"   ảnh người dùng tự tải về
Nguồn: Wikimedia Commons trước, NASA khi thêm --nasa (Trái Đất, thiên văn), thiếu thì Openverse. Chỉ nhận Public Domain, CC0, CC BY, CC BY-SA. Giấy phép đọc từ dữ liệu
của trang gốc, không đọc được thì loại. Pexels, Unsplash có giấy phép riêng, không phải giấy phép mở, nên chỉ in link để người dùng tự xem."""
import sys,os,re,io,json,html,shutil,time,datetime,urllib.request,urllib.parse,urllib.error,base64
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import hinh_can,tim_anh
Image.MAX_IMAGE_PIXELS=300_000_000
MAY=dict(commons='https://commons.wikimedia.org/w/api.php',openverse='https://api.openverse.org/v1/images/',nasa='https://images-api.nasa.gov/search',nasa_goc='https://images-api.nasa.gov/asset/')
MAY.update(json.loads(os.environ.get('TIM_HINH_MAY') or '{}'))          # đổi máy chủ khi chạy thử
UA='storyline-lesson-image-finder/1.0 (python-urllib'+('; '+os.environ['TIM_HINH_LIEN_HE'] if os.environ.get('TIM_HINH_LIEN_HE') else '')+')'
class Hong(Exception):pass
TRUOC=[0.0]
def tai(u,to=60_000_000):
    """Commons chỉ cho vài lượt hỏi mỗi phút: hỏi cách nhau, bị từ chối thì chờ rồi thử lại"""
    ten=urllib.parse.urlsplit(u).netloc
    for lan in range(4):
        if 'api.php' in u:time.sleep(max(0,TRUOC[0]+6-time.time()));TRUOC[0]=time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=40) as r:b=r.read(to+1)
            break
        except urllib.error.HTTPError as e:
            cho=e.headers.get('Retry-After') or '';cho=max(int(cho),8*(lan+1)) if cho.isdigit() else 15*(lan+1)
            if e.code not in(429,503) or lan==3 or cho>90:raise Hong(f'{ten} trả lỗi {e.code}'+(' (quá nhiều lượt hỏi, thử lại sau vài phút)' if e.code==429 else ''))
            print(f'  {ten} đang bận, chờ {cho} giây rồi thử lại');time.sleep(cho)
        except OSError as e:raise Hong(f'không vào được {ten}: {getattr(e,"reason",e)}')
    if len(b)>to:raise Hong('file quá lớn')
    return b
def hoi(u,**k):
    try:return json.loads(tai(u+('?'+urllib.parse.urlencode(k) if k else '')))
    except ValueError:raise Hong(f'{urllib.parse.urlsplit(u).netloc} trả về dữ liệu không đọc được')
sach=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',str(x or '')))).strip()
def phep(ten,link):
    """(mã, tên đầy đủ) nếu là giấy phép được dùng; None nếu có NC, ND hoặc không chắc"""
    t=f'{ten} {link}'.lower().replace('_','-')
    if re.search(r'\bnc\b|\bnd\b|noncommercial|non-commercial|noderiv|sampling',t):return None
    m=re.search(r'creativecommons\.org/licenses/(by|by-sa)/(\d(?:\.\d)?)(?:/([a-z]{2,3}))?',link or '',re.I)
    if m:return m[1].lower(),f'CC {m[1].upper()} {m[2]}'+(f' {m[3].upper()}' if m[3] and m[3].lower() not in('deed','leg') else '')
    if re.search(r'creativecommons\.org/publicdomain/zero',link or '',re.I):return 'cc0','CC0 1.0'
    if re.search(r'creativecommons\.org/publicdomain/mark',link or '',re.I):return 'pd','Public Domain'
    x=sach(ten).lower()
    if x in('cc0','cc0 1.0'):return 'cc0','CC0 1.0'
    if re.fullmatch(r'(public domain|pd|pdm|no restrictions)(\b.*)?',x):return 'pd','Public Domain'
    m=re.fullmatch(r'cc[ -](by|by-sa)[ -](\d\.\d)([ -][a-z]{2})?',x);return (m[1],f'CC {m[1].upper()} {m[2]}{(m[3] or "").upper()}') if m else None
def commons(q,n):
    P=hoi(MAY['commons'],action='query',format='json',generator='search',gsrnamespace=6,gsrlimit=min(50,n*4),gsrsearch=q+' filetype:bitmap|drawing',prop='imageinfo',iiprop='url|size|mime|extmetadata',iiurlwidth=960)
    if 'error' in P:raise Hong('Wikimedia Commons: '+str(P['error'].get('info'))[:200])
    o=[];loai=0
    for p in sorted(((P.get('query') or {}).get('pages') or {}).values(),key=lambda p:p.get('index',0)):
        I=(p.get('imageinfo') or [None])[0]
        if not I:continue
        X={k:v.get('value') for k,v in (I.get('extmetadata') or {}).items() if isinstance(v,dict)};g=phep(X.get('LicenseShortName') or X.get('License') or '',X.get('LicenseUrl') or '')
        if not g or I.get('mime') not in('image/jpeg','image/png','image/svg+xml','image/tiff','image/webp'):loai+=1;continue
        o.append(dict(nguon='Wikimedia Commons',ten=re.sub(r'^File:','',p['title']),trang=I['descriptionurl'],goc=I['url'] if I['mime'] in('image/jpeg','image/png','image/webp') else '',nho=I.get('thumburl') or I['url'],w=I['width'],h=I['height'],vector=I['mime']=='image/svg+xml',tac_gia=sach(X.get('Artist')) or 'không ghi tác giả',ma=g[0],phep=g[1],mo_ta=sach(X.get('ImageDescription'))[:400],luu_y='trang gốc ghi có hạn chế khác: '+sach(X['Restrictions']) if sach(X.get('Restrictions')) else ''))
    return o,loai
def openverse(q,n):
    P=hoi(MAY['openverse'],q=q,license='cc0,pdm,by,by-sa',page_size=20);o=[];loai=0
    for x in P.get('results') or []:
        g=phep('CC '+str(x.get('license') or '')+' '+str(x.get('license_version') or '') if x.get('license') in('by','by-sa') else {'cc0':'CC0','pdm':'Public domain'}.get(x.get('license'),''),x.get('license_url') or '')
        if not g or not x.get('url') or not x.get('foreign_landing_url'):loai+=1;continue
        o.append(dict(nguon='Openverse, ảnh ở '+str(x.get('source') or 'trang gốc'),ten=sach(x.get('title')) or 'không tên',trang=x['foreign_landing_url'],goc=x['url'],nho=x.get('thumbnail') or x['url'],w=x.get('width') or 0,h=x.get('height') or 0,vector=False,tac_gia=sach(x.get('creator')) or 'không ghi tác giả',ma=g[0],phep=g[1],mo_ta='',luu_y='Openverse chỉ gom lại: mở trang gốc xem giấy phép còn đúng không'))
    return o,loai
def nasa(q,n):
    P=hoi(MAY['nasa'],q=q,media_type='image');o=[];loai=0
    for x in ((P.get('collection') or {}).get('items') or [])[:n*3]:
        d=(x.get('data') or [{}])[0];nho=next((l['href'] for l in x.get('links') or [] if l.get('href')),None);chu=' '.join(str(d.get(k) or '') for k in('description','title','secondary_creator','photographer'))
        if not nho or not d.get('nasa_id') or re.search(r'©|copyright|\(c\)',chu,re.I):loai+=1;continue
        o.append(dict(nguon='NASA',ten=sach(d.get('title')),trang='https://images.nasa.gov/details/'+urllib.parse.quote(d['nasa_id']),goc='',nasa=d['nasa_id'],nho=nho,w=0,h=0,vector=False,tac_gia=sach(d.get('secondary_creator') or d.get('photographer') or d.get('center')) or 'NASA',ma='nasa',phep='NASA, nhìn chung không giữ bản quyền tại Mỹ',mo_ta=sach(d.get('description'))[:400],luu_y='NASA không ghi giấy phép riêng cho từng ảnh: mở trang gốc xem có ghi bản quyền của bên khác không, và phải ghi nguồn NASA'))
    return o,loai
def mo(b):im=Image.open(io.BytesIO(b));im.load();return im
def ten_chuan(V,t):
    t=hinh_can.goc(t) if re.search(r'\.(png|jpe?g)$',t,re.I) else t
    if not re.fullmatch(r'[\w .-]+',t) or '..' in t:sys.exit(f'DỪNG: tên ảnh "{t}" không hợp lệ. Lấy đúng tên trong danh sách, ví dụ slide5_1')
    return t
def tim(V,ten,Q,co_nasa,n=6):
    D=os.path.join(V,'tim_anh',ten);shutil.rmtree(D,ignore_errors=True);os.makedirs(D);L=[];thay=set();bao=[]
    def lay(f,t):
        for q in Q:
            if len(L)>=n:return
            try:o,loai=f(q,n)
            except Hong as e:bao.append(f'{t}: {e}');return
            if loai:print(f'  {t}, "{q}": loại {loai} ảnh vì giấy phép không dùng được hoặc không rõ')
            for x in o:
                if len(L)>=n:return
                if x['trang'] in thay or x['w'] and max(x['w'],x['h'])<800 and not x['vector']:continue
                thay.add(x['trang'])
                try:im=mo(tai(x['nho'],15_000_000))
                except (Hong,OSError,ValueError):continue
                im=im.convert('RGBA');nen=Image.new('RGBA',im.size,'white');nen.alpha_composite(im);nen.thumbnail((960,960));x['so']=len(L)+1;x['file']=f'{x["so"]}.jpg';nen.convert('RGB').save(os.path.join(D,x['file']),quality=88);L.append(x)
    if co_nasa:lay(nasa,'NASA')
    lay(commons,'Wikimedia Commons')
    if len(L)<n:lay(openverse,'Openverse')
    json.dump(dict(ten=ten,tu_khoa=Q,ung_vien=L),open(os.path.join(D,'_ds.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    for x in dict.fromkeys(bao):print('  KHÔNG TÌM ĐƯỢC  '+x)
    for x in L:
        print(f'  {x["so"]}. {x["ten"][:90]} | {x["phep"]} | {x["tac_gia"][:60]} | '+('hình vector' if x['vector'] else f'{x["w"]}x{x["h"]}' if x['w'] else 'cỡ xem ở trang gốc'));print(f'     {x["trang"]}')
        if x['mo_ta']:print('     mô tả gốc: '+x['mo_ta'][:200])
        if x['ma']=='by-sa':print('     LƯU Ý: CC BY-SA. Phải ghi nguồn; sửa hoặc ghép ảnh thì bản sửa cũng phải để CC BY-SA')
        elif x['ma']=='by':print('     LƯU Ý: CC BY. Phải ghi tác giả, giấy phép, link gốc')
        if x['luu_y']:print('     LƯU Ý: '+x['luu_y'])
    k=urllib.parse.quote(Q[0]);print(f'  {len(L)} ứng viên trong {D}. Mở TỪNG ảnh xem đúng đối tượng, đúng vùng, đúng thời kì, có hình mờ hay chữ lạ không, bỏ ảnh sai rồi mới đưa người dùng chọn.' if L else '  Không có ảnh nào dùng được. Đổi từ khoá: thuật ngữ tiếng Anh, tên khoa học, tên địa danh cụ thể.')
    print(f'  Xem thêm khi vẫn thiếu (giấy phép riêng của từng trang, không phải giấy phép mở; người dùng tự đọc điều khoản và tự tải):\n     https://www.pexels.com/search/{k}/\n     https://unsplash.com/s/photos/{k}');trang_chon(V);return 0 if L else 1
def trang_chon(V):
    """tim_anh/_CHON.html: mọi ứng viên cạnh nhau để người dùng chọn"""
    o=[];e=html.escape
    for t in sorted(os.listdir(os.path.join(V,'tim_anh'))):
        p=os.path.join(V,'tim_anh',t,'_ds.json')
        if not os.path.exists(p):continue
        q=json.load(open(p,encoding='utf-8'));o.append(f'<h2>{e(t)}</h2><div class=l>')
        for x in q['ung_vien']:
            b=base64.b64encode(open(os.path.join(V,'tim_anh',t,x['file']),'rb').read()).decode();l=x['trang'] if x['trang'].startswith('https://') else '#'
            o.append(f'<figure{" class=c" if x["so"]==q.get("chon") else ""}><img src="data:image/jpeg;base64,{b}"><figcaption><b>Ảnh {x["so"]}{" (đã chọn)" if x["so"]==q.get("chon") else ""}</b><br>{e(x["ten"][:120])}<br>{e(x["phep"])}. Tác giả: {e(x["tac_gia"][:120])}<br><a href="{e(l)}" target=_blank rel=noopener>Trang gốc</a>{"<br><i>"+e(x["luu_y"])+"</i>" if x["luu_y"] else ""}</figcaption></figure>')
        o.append('</div>')
    open(os.path.join(V,'tim_anh','_CHON.html'),'w',encoding='utf-8').write('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Chọn ảnh</title><style>body{font:15px/1.45 system-ui,sans-serif;margin:24px;color:#1f2933}.l{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px}figure{margin:0;border:1px solid #d5dae0;border-radius:8px;padding:10px}figure.c{border:3px solid #1b7f4b}img{width:100%;height:220px;object-fit:contain;background:#f4f6f8}figcaption{overflow-wrap:anywhere;margin-top:8px}</style><h1>Chọn ảnh cho từng chỗ</h1><p>Trả lời theo mẫu: slide5_1 lấy ảnh 2. Không ưng ảnh nào thì nói thiếu điều gì.</p>'+''.join(o))
def dat(V,ten,im,nguon,jpg,chu=''):
    """chu: dòng nguồn ghi ở góc ảnh giao đi; bản chưa có chữ cất ở hinh_anh_goc/"""
    D=os.path.join(V,'hinh_anh');os.makedirs(D,exist_ok=True)
    from PIL import ImageOps
    prof=im.info.get('icc_profile');im=ImageOps.exif_transpose(im)
    if prof:
        try:
            from PIL import ImageCms;im=ImageCms.profileToProfile(im,ImageCms.ImageCmsProfile(io.BytesIO(prof)),ImageCms.createProfile('sRGB'),outputMode='RGBA' if im.mode=='RGBA' else 'RGB')
        except Exception:pass
    if max(im.size)>2400:im.thumbnail((2400,2400),Image.LANCZOS)
    for x in os.listdir(D):
        if hinh_can._khoa(x)==hinh_can._khoa(ten) and x.lower().endswith(hinh_can.DUOI):
            C=os.path.join(D,'_cu');os.makedirs(C,exist_ok=True);shutil.move(os.path.join(D,x),os.path.join(C,datetime.datetime.now().strftime('%H%M%S_')+x));print(f'  Ảnh cũ {x} chuyển vào hinh_anh/_cu/')
    f=ten+('.jpg' if jpg else '.png');luu=dict(quality=92) if jpg else {}
    if chu:G=os.path.join(V,'hinh_anh_goc');os.makedirs(G,exist_ok=True);im.convert('RGB' if jpg else 'RGBA').save(os.path.join(G,f),**luu);im=tim_anh.dong_chu(im,chu)
    im=im.convert('RGB' if jpg else 'RGBA');im.save(os.path.join(D,f),**luu);hinh_can.ghi_nguon(V,f,nguon,bool(chu));print(f'  Đã lưu hinh_anh/{f} ({im.width}x{im.height}). Nguồn: {nguon}')
    if max(im.size)<1200:print('  LƯU Ý: ảnh nhỏ, phóng to trên slide có thể mờ')
def chon(V,ten,so):
    p=os.path.join(V,'tim_anh',ten,'_ds.json')
    if not os.path.exists(p):sys.exit(f'DỪNG: chưa tìm ảnh cho {ten}. Chạy lệnh tim trước')
    q=json.load(open(p,encoding='utf-8'));x=next((x for x in q['ung_vien'] if x['so']==so),None)
    if not x:sys.exit(f'DỪNG: {ten} không có ảnh số {so}')
    u=x['goc']
    if x.get('nasa'):
        H=[i['href'] for i in hoi(MAY['nasa_goc']+urllib.parse.quote(x['nasa']))['collection']['items'] if re.search(r'\.(jpe?g|png)$',i.get('href',''),re.I)];u=next((h for t in('~orig','~large','~medium') for h in H if t in h),None) or x['nho'];u=urllib.parse.quote(re.sub('^http:','https:',u),safe=':/%~?=&')
    b=tai(u or x['nho']);im=mo(b);jpg=im.format=='JPEG'
    chu=''
    if x['ma'] in('by','by-sa','nasa'):
        if x['nguon']=='Wikimedia Commons':
            try:chu=tim_anh.doc_trang('File:'+x['ten'])['dong']
            except SystemExit as e:raise Hong(f'chưa đọc được dòng Attribution: {e}')
        else:chu=f'{x["tac_gia"]}, {x["phep"]}, via {urllib.parse.urlsplit(x["trang"]).netloc}' if x['ma']!='nasa' else x['tac_gia'] if 'NASA' in x['tac_gia'] else 'NASA/'+x['tac_gia']
    dat(V,ten,im,f'{x["ten"]}. Tác giả: {x["tac_gia"]}. Giấy phép: {x["phep"]}. {x["trang"]}',jpg,chu);q['chon']=so;json.dump(q,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1);trang_chon(V)
    if chu:print('  Đã ghi ở góc trái dưới: '+chu+'. Khung ảnh trong bài không được cắt mất góc này')
    if 'See page for author' in chu:print('  LƯU Ý: trang gốc không ghi rõ tác giả, mở trang gốc tìm tên rồi dùng lệnh ghi')
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='--nasa']
    try:
        if len(a)>=4 and a[0]=='tim':sys.exit(tim(a[1].rstrip('/'),ten_chuan(a[1],a[2]),a[3:],'--nasa' in sys.argv))
        if len(a)==4 and a[0]=='chon' and a[3].isdigit():chon(a[1].rstrip('/'),ten_chuan(a[1],a[2]),int(a[3]))
        elif len(a)==7 and a[0]=='ghi':
            if re.search(r'\bnc\b|\bnd\b',a[5].lower()):sys.exit('DỪNG: giấy phép có NC hoặc ND thì không dùng cho bài giảng này')
            im=Image.open(a[3]);jpg=im.format=='JPEG';dat(a[1].rstrip('/'),ten_chuan(a[1],a[2]),im,f'Tác giả: {a[4]}. Giấy phép: {a[5]}. {a[6]}',jpg,'' if re.search(r'cc ?0|public domain',a[5],re.I) else f'{a[4]}, {a[5]}'+(', via Wikimedia Commons' if 'commons.wikimedia.org' in a[6] else ''))
        else:sys.exit(__doc__)
    except Hong as e:sys.exit(f'DỪNG: {e}. Máy bị chặn mạng thì nhờ người dùng tự tải rồi dùng lệnh ghi')
