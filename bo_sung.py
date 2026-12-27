"""Đưa ảnh và giọng mới vào thẳng file .story đang có, giữ nguyên mọi chỗ người dùng đã sửa tay trong Storyline.
Gọi qua: bash sua.sh <bai.story> <thư mục kết quả> --bo-sung <thư mục đầu vào>
Ô xám "THIẾU ẢNH" nào nay đã có ảnh thì thay. Slide nào nay có giọng, hoặc file giọng đã đổi, thì gắn giọng và phụ đề rồi dời lúc hiện theo lời đọc.
Khối nào người dùng đã tự đổi lúc hiện thì không dời. So với <mã>_MOC.json ghi lúc dựng; không có file này thì chỉ thay ảnh và gắn giọng, không dời gì.
Dùng trực tiếp: python3 bo_sung.py <bai.story> <đầu vào> <moc.json> <ra.story> <moc_moi.json>"""
import sys,os,io,json,hashlib,re,tempfile,unicodedata
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/bo_sua/scripts']
from PIL import Image,ImageOps
from lxml import etree
import copy,types
import hinh_can,giong,ke_hoach,can_thiet_ke,dung
from story_io import Goi,ds_slide,ten_the
from story_vat import ds_vat,lop,moc,dat_moc,dat_do_dai,do_dai,doi_anh,tep_media,hop_cua,chu_cua,loi_giang
gan=lambda a,b,t:all(abs(x-y)<=t for x,y in zip(a,b))
def o_xam(b):
    """ảnh này có phải ô xám do công cụ tạo cho ảnh còn thiếu không"""
    try:im=Image.open(io.BytesIO(b)).convert('RGB')
    except Exception:return False
    w,h=im.size;p=lambda x,y:im.getpixel((min(w-1,int(w*x)),min(h-1,int(h*y))))
    return all(gan(p(x,y),(213,218,224),10) for x,y in((.1,.12),(.9,.12),(.1,.88),(.9,.88))) and all(gan(p(x,y),(122,135,148),16) for x,y in((.0112,.5),(.5,.0175),(.988,.5)))
def anh_moi(p,W):
    """ảnh thiết kế -> file PNG hoặc JPG đã xoay đúng chiều, bỏ lề trong suốt, không quá 1800 điểm"""
    im=Image.open(p);jpg=im.format=='JPEG';im=ImageOps.exif_transpose(im);im=im.convert('RGB') if jpg else im.convert('RGBA')
    if im.mode=='RGBA':z=im.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox();im=im.crop(z) if z else im
    if im.width>1800:im=im.resize((1800,round(im.height*1800/im.width)),Image.LANCZOS)
    f=os.path.join(W,hinh_can.goc(p)+('.jpg' if jpg else '.png'));im.save(f,**(dict(quality=92) if jpg else {}));return f,im.size
def ghep_slide(SL,S,goi):
    """{thứ tự lúc dựng: slide đang có}. Theo mã slide, rồi theo tên, cuối cùng theo thứ tự nếu số slide không đổi"""
    o={};con=list(SL)
    for i,q in enumerate(S,1):
        s=next((s for s in con if (s.g or '').lower()==q['g']),None)
        if s:o[i]=s;con.remove(s)
    for i,q in enumerate(S,1):
        if i in o:continue
        t=[s for s in con if goi.cay(s.part).get('name')==q['ten']]
        if len(t)==1:o[i]=t[0];con.remove(t[0])
        elif len(SL)==len(S) and SL[i-1] in con:o[i]=SL[i-1];con.remove(SL[i-1])
    return o
gon=lambda x:re.sub(r'\W+','',unicodedata.normalize('NFC',x or '')).lower()
def ma_cu(goc,q):
    """{mã đang có: mã lúc dựng}. Vật nào bị đổi mã thì tìm theo tên và chữ, đúng thứ tự"""
    ds=[e for _,ch in lop(goc) for e in ds_vat(ch) if e.get('g')];co={e.get('g').lower() for e in ds};cu={v[0] for v in q.get('vat') or []};o={g:g for g in co};mat={}
    for g,ten,chu in q.get('vat') or []:
        if g not in co:mat.setdefault((ten,'' if ten=='Table' else gon(chu)),[]).append(g)
    for e in ds:
        g=e.get('g').lower();L=mat.get((e.get('name') or '',gon(chu_cua(e)) if ten_the(e)!='group' and e.get('name')!='Table' else ''))
        if g not in cu and L:o[g]=L.pop(0)
    return o
def doi_chu(goc,anh,cu,nh,vt):
    """bỏ chữ của hình cũ, đặt chữ của hình mới đè lên ảnh, cùng nhóm và cùng lúc hiện với ảnh. Trả về các hộp chữ mới"""
    L=anh.getparent();cha=next((e for e in L if (e.get('g') or '').lower()==(anh.get('parentG') or '-').lower()),None);ds=cha.find('childLst') if cha is not None else None
    for e in cu:
        for x in list(ds) if ds is not None else []:
            if (x.text or '').lower()==e.get('g').lower():ds.remove(x)
        L.remove(e)
    if not nh:return []
    o=dung.Slide._chu_hinh(types.SimpleNamespace(KH=dung.KH),nh,*vt);z=int(anh.get('zOrder') or 0);moi={x.tag for e in L if e.tag=='textBox' for x in e};mau=next((e for e in L if ten_the(e)=='pic' and e.find('langText') is not None),None) is not None or 'langText' in moi
    for e in L:                                         # nhường chỗ ngay trên ảnh
        if e is not anh and (e.get('parentG') or '')==(anh.get('parentG') or '') and int(e.get('zOrder') or 0)>z:e.set('zOrder',str(int(e.get('zOrder'))+len(o)))
    sau=anh
    for k,e in enumerate(o,1):
        dung.anim(e,False);e.set('zOrder',str(z+k))
        if anh.get('parentG'):e.set('parentG',anh.get('parentG'))
        else:
            e.attrib.pop('parentG',None);a,b=e.find('animEffect'),anh.find('animEffect')
            if a is not None and b is not None:a.getparent().replace(a,copy.deepcopy(b))
        for t,q in(('langText','dialData'),('langAltText','langText'),('localizedPlainText','plain')):
            c=e.find(t);v=e.find(q)
            if mau and c is None and v is not None:v.addnext(etree.Element(t))
            elif not mau and c is not None:e.remove(c)
        if mau:[c.getparent().remove(c) for c in list(e.iter('fmtText'))]
        dat_moc(e,*moc(anh));sau.addnext(e);sau=e
    if ds is not None:
        c=next((x for x in ds if (x.text or '').lower()==anh.get('g').lower()),None)
        for e in reversed(o):
            y=etree.Element('g');y.text=e.get('g')
            c.addnext(y) if c is not None else ds.append(y)
    return o
def main(story,V,pm,ra,pm2):
    V=V.rstrip('/');KH=os.path.join(V,'ke_hoach.json');K=ke_hoach.doc_ke_hoach(KH) if os.path.exists(KH) else {};M=json.load(open(pm,encoding='utf-8')) if os.path.exists(pm) else None
    goi=Goi(story);SL=ds_slide(goi);S=M['slide'] if M else [dict(g=(s.g or '').lower(),ten=goi.cay(s.part).get('name'),bia=k==0,moc={},khoi=[],anh={},giong=[]) for k,s in enumerate(SL)];O=ghep_slide(SL,S,goi)
    NK=[];BAO=[];W=tempfile.mkdtemp(prefix='pptx_to_story_');da_dung=set()
    if not M:BAO.append('không có file _MOC.json của lần dựng: gắn giọng nhưng không dời lúc hiện, sau đó chạy thêm: sua.sh <bai.story> <kết quả> --khop')
    for i,q in enumerate(S,1):
        if i not in O:BAO.append(f'slide "{q["ten"]}" lúc dựng có, nay không thấy (đã xoá hoặc đổi tên): bỏ qua')
    for s in SL:
        if s not in O.values():BAO.append(f'slide {s.so} do người dùng thêm: để nguyên')
    # ---- ảnh
    for i,s in O.items():
        q=S[i-1];mc=ma_cu(goi.cay(s.part),q)
        for _,chua in lop(goi.cay(s.part)):
            for e in ds_vat(chua):
                if ten_the(e)!='pic':continue
                x=q['anh'].get(mc.get((e.get('g') or '').lower()));ten=x['ten'] if x else e.get('name') or '';t=tep_media(goi,e.get('assetG'))
                p=hinh_can.tim_anh(V,ten) if re.search(r'\.\w{3,4}$',ten) else None;xam=bool(t) and o_xam(goi.doc(t));ma=hashlib.md5(open(p,'rb').read()).hexdigest() if p else None
                if not xam:
                    if x:da_dung.add(hinh_can._khoa(p or ten))
                    if not x or not p or not x.get('ma') or x['ma']==ma:continue
                    if (e.get('assetG') or '').lower()!=x['as_'].lower():BAO.append(f'slide {s.so}: {os.path.basename(p)} có bản mới nhưng chưa thay, vì ảnh trên slide đã được đổi bằng tay');continue
                if not p:BAO.append(f'slide {s.so}: vẫn thiếu ảnh {hinh_can.goc(hinh_can.ten_xin(V,ten))}');continue
                r=dung.ve_tach_chu(p)
                if r:f=os.path.join(W,hinh_can.goc(p)+'.png');r[0].save(f);w,h=r[0].size
                else:f,(w,h)=anh_moi(p,W)
                o=hop_cua(e)
                if x and gan(o,x['h'],1.5):o=x['o']          # chưa ai dời thì dùng trọn khung dành cho ảnh, dời rồi thì nằm gọn trong khung hiện có
                k=min((o[2]-o[0])/w,(o[3]-o[1])/h);cx,cy=(o[0]+o[2])/2,(o[1]+o[3])/2;goi.sua(s.part);doi_anh(goi,s.part,e,f,(cx-w*k/2,cy-h*k/2,cx+w*k/2,cy+h*k/2));e.set('name',os.path.basename(p))
                them_=doi_chu(goi.sua(s.part),e,[theo_ for theo_ in ds_vat(chua) if x and mc.get((theo_.get('g') or '').lower()) in (x.get('chu') or [])],r and r[1],(cx-w*k/2,cy-h*k/2,w*k))
                if them_ is not None and x:
                    for y in them_:g=y.get('g').lower();q['vat'].append([g,'Chu hinh',chu_cua(y) or '']);q['moc'][g]=q['moc'].get(mc[e.get('g').lower()],moc(e)[0]);[b['vat'].append(g) for b in q['khoi'] if mc[e.get('g').lower()] in b['vat']]
                    x['chu']=[y.get('g').lower() for y in them_]
                if x:x.update(ten=os.path.basename(p),h=[cx-w*k/2,cy-h*k/2,cx+w*k/2,cy+h*k/2],as_=e.get('assetG'),ma=ma)
                da_dung.add(hinh_can._khoa(p));NK.append(f'slide {s.so}: {"thay ô xám bằng" if xam else "đổi sang bản mới của"} ảnh {os.path.basename(p)}'+(f' (hình vẽ bằng code, {len(r[1]["chu"])} dòng chữ sửa được)' if r else ''))
                if w<1.2*w*k:BAO.append(f'slide {s.so}: ảnh {os.path.basename(p)} nhỏ ({w}x{h}), phóng lên sẽ mờ')
    D=V+'/hinh_anh'
    if M and os.path.isdir(D):
        vi=dict(hinh_can.ghep(V)[1]);T=json.dumps(K,ensure_ascii=False);du=[f for f in sorted(os.listdir(D)) if f.lower().endswith(hinh_can.DUOI) and not f.startswith('ppt_') and hinh_can._khoa(f) not in da_dung and f not in T]
        for f in [f for f in du if f in vi]:BAO.append(f'ảnh {f} chưa đưa vào bài: {vi[f]}');du.remove(f)
        if du:BAO.append(f'{len(du)} ảnh trong hinh_anh/ chưa dùng ở đâu: {", ".join(du)}. Cần dùng ảnh nào thì ghi danh sách việc (HUONG_DAN.md, việc "anh")')
    # ---- giọng nào mới
    moi=[];n=len(S);PL=K.get('slide') or [];khai={i:[x['giong']] if isinstance(x['giong'],str) else x['giong'] for i,x in enumerate(PL,1) if x.get('giong')};tat={i for i,x in enumerate(PL,1) if x.get('giong') is False or K.get('giong') is False};vt=ke_hoach.vi_tri(K) if PL else None
    F,_=giong.tim(V,n,khai,vt);G={}
    for i,fs in F.items():
        if i not in O or i in tat:continue
        ma=[hashlib.md5(open(f,'rb').read()).hexdigest() for f in fs];co=loi_giang(goi,O[i].part)
        if co and sorted(ma)==sorted(S[i-1]['giong']):continue
        if co and not S[i-1]['giong']:BAO.append(f'slide {O[i].so}: đã có giọng gắn sẵn trong Storyline nên chưa thay bằng {os.path.basename(fs[0])}. Muốn thay thì dùng việc "audio" (HUONG_DAN.md)');continue
        moi.append(i);S[i-1]['giong']=ma
    if moi:
        loi={i:x['loi_thoai'] if isinstance(x['loi_thoai'],str) else '\n'.join(x['loi_thoai']) for i,x in enumerate(PL,1) if x.get('loi_thoai')}
        G,_,sai=giong.nap(V,n,loi,khai,set(range(1,n+1))-set(moi),vt,{i for i,x in enumerate(PL,1) if x.get('giong_du')})
        if sai and os.environ.get('NHAP')!='1':raise SystemExit('DỪNG: giọng đọc không khớp lời giảng\n  '+'\n  '.join(sai)+'\nĐã nghe lại và chấp nhận thì ghi "giong_du": true vào slide ấy trong ke_hoach.json. Chưa sửa gì trong file .story.')
        BAO+=sai+[f'slide {O[i].so}: {c}' for i,g in G.items() for c in g.cb]
    if not NK and not G:
        print('Không có ảnh hay giọng nào mới, file .story giữ nguyên.');print('\n'.join('  XEM LẠI  '+x for x in dict.fromkeys(BAO)));sys.exit(5)
    t1=os.path.join(W,'a.story');goi.luu(t1)
    if G:
        t2=os.path.join(W,'b.story');giong.gan(t1,{O[i].so:g for i,g in G.items()},t2);goi=Goi(t2)
        for i,g in sorted(G.items()):
            s=O[i];goc=goi.sua(s.part);q=S[i-1];ds=ds_vat(goc);mc=ma_cu(goc,q);M_=lambda e:mc.get((e.get('g') or '').lower());theo={M_(e):e for e in ds};NHOM={};giu=[]
            for k in q['khoi']:
                E=[theo.get(v) for v in k['vat']]
                E=[e for e in E if e is not None]
                if not E:continue
                cu=[q['moc'].get(M_(e)) for e in E];nay=[moc(e)[0] for e in E];goc_=next((c for c in cu if c is not None),None)
                if goc_ is None or any(abs(a-goc_)>60 for a in nay):giu.append(k);continue
                NHOM.setdefault(goc_,[]).append((k,E))
            for k in giu:NK.append(f'slide {s.so}: giữ lúc hiện người dùng đã chỉnh của "{k["chu"][:50] or ", ".join(k["ten"][:2])}"')
            thu=sorted(NHOM);kq=g.moc([(' '.join(k['chu'] for k,_ in NHOM[m]),next((k['moc'] for k,_ in NHOM[m] if k['moc']),None),next((k['nhan'] for k,_ in NHOM[m] if k.get('nhan')),None)) for m in thu]) if thu else [];cuoi=0
            for m,(t,kieu) in zip(thu,kq):
                for k,E in NHOM[m]:
                    for e in E:dat_moc(e,t,den_het=True);q['moc'][M_(e)]=t
                    cuoi=max(cuoi,t)
                    if kieu!='nghe':BAO.append(f'slide {s.so}: lúc hiện {t/1000:.1f} giây của "{k["chu"][:60] or "hình"}" chỉ là {"đoán" if kieu=="đoán" else "ước"}, nghe lại')
            if q.get('bia'):                               # nút Bắt đầu hiện khi đọc xong lời chào
                for e in ds:
                    if any(x.get('action')=='jumpToSlide' for x in e.iter('data')) and abs(moc(e)[0]-q['moc'].get(M_(e),-999))<=60:dat_moc(e,g.ms);q['moc'][M_(e)]=g.ms;cuoi=max(cuoi,g.ms)
            dat_do_dai(goc,max(do_dai(goc),g.ms+800,cuoi+1000));(PL[i-1].get('kieu') if i<=len(PL) else '') in can_thiet_ke.CAU_HOI and BAO.append(f'slide {s.so}: học sinh bấm được câu hỏi ngay khi giọng còn đang đọc (dựng lại từ đầu mới có khoá)');NK.append(f'slide {s.so}: gắn giọng {" + ".join(g.thu_tu)}, {g.ms/1000:.1f} giây, dời {sum(len(v) for v in NHOM.values())} khối theo lời đọc')
        goi.luu(ra)
    else:os.replace(t1,ra)
    json.dump(dict(slide=S),open(pm2,'w',encoding='utf-8'),ensure_ascii=False)
    print('\n'.join('  '+x for x in NK));print('\n'.join('  XEM LẠI  '+x for x in dict.fromkeys(BAO)))
if __name__=='__main__':
    if len(sys.argv)!=6:sys.exit(__doc__)
    main(*sys.argv[1:])
