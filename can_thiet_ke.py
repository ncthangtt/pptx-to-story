"""Danh sách ảnh và giọng còn thiếu, lập đúng theo từng slide của PowerPoint, để gửi thiết kế.
Dùng: python3 can_thiet_ke.py <thư mục đầu vào> [file ghi ra .docx]      còn thiếu thì mã thoát 0, đã đủ thì mã thoát 5
Chữ trong danh sách chép nguyên văn từ PPT, kịch bản, Ghi chú. Không có thì ghi là không có, không tự soạn."""
import os,re,io,sys,json,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import hinh_can,giong,nhan_xet
HERE=os.path.dirname(os.path.abspath(__file__));CAU_HOI=('trac_nghiem','dien','chon','keo_tha','phan_loai','dung_sai')
LOAI={'that':'ảnh thật','ve':'sơ đồ, đồ thị, cấu tạo (vẽ được bằng code)','hoi':'chưa rõ cần ảnh thật hay hình vẽ, hỏi người viết nội dung'}
def cho_nao(o):
    x,y=(o[0]+o[2])/2,(o[1]+o[3])/2
    if o[2]-o[0]>.75 and o[3]-o[1]>.75:return 'gần kín slide'
    d='trên' if y<.4 else 'dưới' if y>.64 else '';n='bên trái' if x<.38 else 'bên phải' if x>.62 else 'giữa'
    return (f'phía {d}, {"ở giữa" if n=="giữa" else n}' if d else 'giữa slide' if n=='giữa' else n)+f', rộng khoảng {round((o[2]-o[0])*100)}% và cao khoảng {round((o[3]-o[1])*100)}% slide'
def lay(V):
    """dữ liệu của danh sách. slide: [dict(so, i, tieu_de, anh, tam, giong, vat, ti)] theo thứ tự PPT; ngoai: ảnh của slide thêm ngoài PPT"""
    import ke_hoach,nhap
    from pptx import Presentation
    K=json.load(open(V+'/ke_hoach.json',encoding='utf-8-sig'));S=K['slide'];vt=ke_hoach.vi_tri(K);so={v:k for k,v in enumerate(vt,1)};P=Presentation(V+'/ppt.pptx');PS=list(P.slides);W,H=P.slide_width,P.slide_height
    A={}
    for x in hinh_can.ds_can(V,K):
        if not x['da_ve']:A.setdefault(x['slide'],{}).setdefault(x['ten'],x)
    F,_=giong.tim(V,len(S),None,vt)
    KB=giong.loi_goc(V);LD=os.path.exists(f'{V}/{K["ma"]}_LOI_DOC.docx')
    NX=[a for a in nhan_xet.so(V) if not a['da_xong'] and not a['cach_xu_ly']];MT=hinh_can.doc_mo_ta(V);L=[];ngoai=[]
    for i,s in enumerate(S,1):
        n=so.get(i);a=list(A.get(i,{}).values());g=None
        if K.get('giong') is not False and n and i not in F and not s.get('giong') and s.get('giong') is not False:
            l=s.get('loi_thoai') or '';l='\n'.join(l) if isinstance(l,list) else l
            t0,u0=KB.get(n,('',''));g=next((dict(loi=t,tu=u) for t,u in((t0,'chép nguyên văn từ '+u0),(l,'lời ghi trong kế hoạch, PPT và kịch bản không có: đọc lại trước khi thu')) if t),dict(loi='',tu=''));g['hoi']=s.get('kieu') in CAU_HOI
        if not n:ngoai+=[x for x in a if not x['tam']];continue
        vat=nhap.vat(PS[n-1],W,H);ch=[v for v in vat if v.loai=='chu'];td=next((v for v in ch if v.ph),None) or min(ch,key=lambda v:(v.t,v.l),default=None)
        for x in a:x['vt']=(K.get('vi_tri_anh') or {}).get(x['ten']) or {};x['o']=x['vt'].get('o')
        co=sum(1 for v in vat if v.loai=='anh')
        L.append(dict(nx=[a for a in NX if a['slide']==n],net=not a and net_roi(PS[n-1]),so=n,i=i,tieu_de=re.sub(r'\s*[\n\x0b]\s*',' ',td.tho).strip() if td else '',anh=[x for x in a if not x['tam']],tam=[x for x in a if x['tam']],giong=g,vat=vat,ti=H/W,minh_hoa=MT.get(n,''),khong_cho=bool(MT.get(n)) and not co and not hinh_can.moi_anh(s) and not re.fullmatch(r'\W*(không( có)?|k)?\W*',MT[n],re.I)))
    K['co_loi_doc']=LD;return K,L,ngoai
def so_do(s,rong=1100):
    """vẽ lại vị trí các khối của slide PPT, chỗ cần ảnh viền đỏ kèm tên file. Trả về PNG"""
    from PIL import Image,ImageDraw,ImageFont
    import nhap
    W,H=rong,round(rong*s['ti']);im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im);f=lambda c,k='Mulish-Regular.ttf':ImageFont.truetype(HERE+'/font/'+k,c);o=lambda v:(round(v.l*W),round(v.t*H),round(v.r*W),round(v.b*H))
    def viet(t,b,c,k='Mulish-Regular.ttf',mau='#27323C',giua=False):
        w,h=max(20,b[2]-b[0]-8),max(12,b[3]-b[1]-4)
        while True:
            L=[]
            for doan in t.replace('\x0b','\n').split('\n'):
                x=''
                for tu in doan.split():
                    y=(x+' '+tu).strip()
                    if d.textlength(y,font=f(c,k))>w and x:L.append(x);x=tu
                    else:x=y
                L.append(x)
            if len(L)*c*1.25<=h or c<=9:break
            c-=1
        for j,x in enumerate(L[:max(1,int(h/(c*1.25)))]):
            q=d.textlength(x,font=f(c,k));d.text((b[0]+(4 if not giua else max(4,(b[2]-b[0]-q)/2)),(b[1]+2 if not giua else (b[1]+b[3])/2-len(L)*c*.62)+j*c*1.25),x,font=f(c,k),fill=mau)
    cho={tuple(x['o']):x for x in s['anh']+s['tam'] if x['o']};N={round(sum(k),3) for k in cho}
    for v in s['vat']:
        b=o(v)
        if b[2]<=b[0] or b[3]<=b[1]:continue
        if v.loai in('anh','to') and v.blob:
            q=nhap.hinh_ppt(v.blob)
            if q is not None:q=q.convert('RGBA').resize((max(1,b[2]-b[0]),max(1,b[3]-b[1])));im.paste(q,b[:2],q)
        elif v.loai=='khung':d.rectangle(b,outline='#C9D1D8',width=1)
    for v in s['vat']:
        b=o(v)
        if v.loai=='chu':viet(v.tho,b,22 if not v.ph else 26,'Mulish-Bold.ttf' if v.ph or v.dam else 'Mulish-Regular.ttf')
        elif v.loai=='bang':
            n=len(v.bang);m=max(map(len,v.bang));w,h=(b[2]-b[0])/m,(b[3]-b[1])/n
            for r,R in enumerate(v.bang):
                for c,x in enumerate(R):q=[round(z) for z in(b[0]+c*w,b[1]+r*h,b[0]+(c+1)*w,b[1]+(r+1)*h)];d.rectangle(q,outline='#8A97A3');viet(nhap.bo('\n'.join(x) if isinstance(x,list) else str(x)),q,16)
        elif v.loai in('bieu_do','do_hoa'):d.rectangle(b,outline='#8A97A3');viet('biểu đồ' if v.loai=='bieu_do' else 'đồ hoạ',b,16,giua=True)
    for k,x in cho.items():
        b=[round(z) for z in(k[0]*W,k[1]*H,k[2]*W,k[3]*H)];b=[max(3,b[0]),max(3,b[1]),min(W-3,b[2]),min(H-3,b[3])];mau='#C62828' if not x['tam'] else '#B26A00'
        if b[2]-b[0]<8 or b[3]-b[1]<8:continue
        if not x['tam']:d.rectangle(b,fill='#FFF1F0')
        d.rectangle(b,outline=mau,width=5);t=hinh_can.goc(x['gui']);c=min(34,max(14,int((b[2]-b[0])/8)));w=d.textlength(t,font=f(c,'Mulish-Bold.ttf'))+16;p=((b[0]+b[2]-w)/2,(b[1]+b[3])/2-c*.8);d.rectangle((p[0],p[1],p[0]+w,p[1]+c*1.6),fill=mau);d.text((p[0]+8,p[1]+c*.12),t,font=f(c,'Mulish-Bold.ttf'),fill='white')
    d.rectangle((0,0,W-1,H-1),outline='#8A97A3');q=io.BytesIO();im.save(q,'PNG');return q
def net_roi(p):
    """slide PPT có hình ghép từ nhiều nét vẽ rời hoặc từ hình tô ảnh, máy không nhận ra là một chỗ ảnh"""
    def di(S):
        for x in S:
            if x.shape_type==6:yield from di(x.shapes)
            else:yield x
    L=list(di(p.shapes));return sum(x.shape_type in(5,9) or x._element.tag.endswith('cxnSp') for x in L)>=4 or any(x.shape_type!=13 and x._element.xpath('./p:spPr/a:blipFill') for x in L)
def mot_anh(x):
    """[(nhãn, chữ)] tả một ảnh cần làm"""
    L=[('Loại',LOAI[x['loai']] if x['loai']!='that' or 'phần vẽ hình chỉ dùng' not in x['vi'] else 'ảnh hoặc hình minh hoạ do thiết kế làm'),('Vị trí trên PPT',cho_nao(x['o']) if x.get('o') else 'xem trên PowerPoint, máy không xác định được chỗ')]
    v=x.get('vt') or {}
    if v.get('ghi'):L.append(('PPT ghi',v['ghi']))
    if v.get('chu_thich'):L.append(('Chú thích dưới ảnh trên PPT',v['chu_thich']))
    if x['mo_ta'] and not v.get('ghi') and not v.get('chu_thich'):L.append(('Nội dung',x['mo_ta']))
    if x['sgk']:L.append(('Hình SGK tham khảo',', '.join('hinh_sgk/'+f for f in x['sgk'])))
    return L
def viet_docx(K,L,ngoai,ra):
    import docx
    from docx.shared import Pt,Cm,RGBColor
    from docx.oxml.ns import qn
    D=docx.Document();c=D.sections[0];c.page_width,c.page_height=Cm(21),Cm(29.7);c.left_margin=c.right_margin=Cm(2);c.top_margin=c.bottom_margin=Cm(1.8);XML=lambda t:re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]',lambda m:'\n' if m[0]=='\x0b' else '',t)
    for n,z,m in(('Normal',11,None),('Title',20,'1F2933'),('Heading 1',14,'1F2933'),('Heading 2',11.5,'C62828')):
        s=D.styles[n];s.font.name='Arial';s.font.size=Pt(z);r=s.element.get_or_add_rPr().get_or_add_rFonts();[r.set(qn('w:'+a),'Arial') for a in('ascii','hAnsi','eastAsia','cs')];[r.attrib.pop(qn('w:'+a),None) for a in('asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme')]
        if m:s.font.color.rgb=RGBColor.from_string(m);s.font.bold=True
        s.paragraph_format.space_after=Pt(4)
    D.styles['Heading 1'].paragraph_format.space_before=Pt(20)
    def dong(nh,t):
        p=D.add_paragraph();p.paragraph_format.space_after=Pt(3)
        if nh:p.add_run(nh+': ').bold=True
        p.add_run(XML(t));return p
    na=sum(len(s['anh']) for s in L)+len(ngoai);G=[s for s in L if s['giong']];nt=sum(len(s['tam']) for s in L);D.core_properties.title=f'{K["ma"]}: ảnh và giọng cần làm';D.core_properties.author=''
    D.add_paragraph(f'{K["ma"]}: ảnh và giọng cần làm',style='Title');dong('',f'{K["ten"]}. Còn thiếu {na} ảnh và {len(G)} giọng.'+(' PowerPoint có nhận xét của người duyệt, chép ở từng slide: cái nào nói về hình thì làm theo.' if any(s['nx'] for s in L) else ''))
    dong('Số slide','là số slide trên PowerPoint. Ảnh đánh số từ trái sang phải, từ trên xuống dưới. Chữ sau "PPT ghi", "Kịch bản ghi", "Lời gốc" chép nguyên văn.')
    if G:dong('Tạo giọng',f'đừng chép "Lời gốc" vào AI giọng nói, vì kí hiệu, số, từ tiếng Anh dễ bị đọc sai. '+(f'Dùng lời đã chuẩn hoá trong {K["ma"]}_LOI_DOC.docx.' if K.get('co_loi_doc') else f'Nhờ AI soạn file {K["ma"]}_LOI_DOC.docx trước: gửi link công cụ, nói bạn làm thiết kế và cần lời đọc cho bài này.'))
    dong('Đặt tên file','đúng như dưới đây. Làm thẳng theo PowerPoint cũng được, miễn tên có số slide: slide5_1, slide5_2 cho ảnh, Slide5 cho giọng. Ảnh dùng đuôi .png hoặc .jpg, rộng từ 1200 điểm.')
    dong('Gửi lại','ảnh để trong thư mục hinh_anh, giọng để trong thư mục giong, nén zip hoặc gửi dạng tệp. Đừng gửi dạng ảnh qua Zalo vì ảnh bị nén.')
    for s in L:
        if not(s['anh'] or s['giong'] or s['khong_cho'] or s['nx']):continue
        D.add_heading(XML(f'Slide {s["so"]}'+(f': {s["tieu_de"]}' if s['tieu_de'] else '')),1)
        if s['i']!=s['so']:dong('Lưu ý',f'trong bài Storyline đây là slide {s["i"]}, vì bài có thêm slide ngoài PowerPoint. Tên file vẫn theo số {s["so"]}.')
        for a in s['nx']:dong('Nhận xét của người duyệt trên PowerPoint',(f'(gắn vào {a["gan_vao"]}) ' if a['gan_vao'] else '')+a['nhan_xet']+''.join('\nTrả lời: '+t for t in a['tra_loi']))
        if s['anh']:
            D.add_picture(so_do(s),width=Cm(12.5));p=D.paragraphs[-1];p.paragraph_format.keep_with_next=True;p.paragraph_format.space_after=Pt(2);r=D.add_paragraph().add_run('Sơ đồ vị trí do máy vẽ lại từ PowerPoint, ô đỏ là chỗ cần ảnh. Muốn xem đúng hình thức thì mở PowerPoint.');r.italic=True;r.font.size=Pt(9)
        for x in s['anh']:
            D.add_heading('Ảnh '+hinh_can.goc(x['gui']),2)
            for a,b in mot_anh(x):dong(a,b)
        if s['minh_hoa'] and (s['anh'] or s['khong_cho']):dong('Kịch bản ghi về hình của slide này',s['minh_hoa'])
        elif s['anh'] and not any(x['mo_ta'] for x in s['anh']):dong('Nội dung ảnh','PPT và kịch bản không ghi, hỏi người viết nội dung')
        if s['khong_cho']:dong('Lưu ý',f'kịch bản có tả hình nhưng PowerPoint không chừa chỗ. Hỏi người viết nội dung trước, chưa tính vào số ảnh thiếu. Nếu làm thì đặt tên slide{s["so"]}_1, slide{s["so"]}_2 theo thứ tự kịch bản tả.')
        if s['giong']:
            g=s['giong'];D.add_heading(f'Giọng Slide{s["so"]}.mp3'+(' (slide câu hỏi, không có giọng cũng được)' if g['hoi'] else ''),2)
            if g['loi']:dong('Lời gốc',g['loi']);r=D.add_paragraph().add_run('('+g['tu']+')');r.italic=True;r.font.size=Pt(9)
            else:dong('Lời gốc','CHƯA CÓ. Kịch bản và Ghi chú của PPT đều không ghi, hỏi người viết nội dung')
    if ngoai:
        D.add_heading('Ảnh của slide thêm ngoài PowerPoint',1)
        for x in ngoai:D.add_heading('Ảnh '+hinh_can.goc(x['gui']),2);dong('Slide',x['tieu_de']);dong('Nội dung',x['mo_ta'] or 'chưa ghi')
    if nt:
        D.add_heading('Không bắt buộc: ảnh đang lấy tạm từ PowerPoint',1);dong('','Các ảnh này PowerPoint đã có sẵn nên bài vẫn dùng được. Muốn thay bằng ảnh đẹp hơn thì gửi đúng tên dưới đây.')
        for s in L:
            for x in s['tam']:dong(hinh_can.goc(x['gui']),f'slide {s["so"]}'+(f', {cho_nao(x["o"])}' if x.get('o') else '')+(f'. {x["mo_ta"]}' if x['mo_ta'] else ''))
    D.save(ra);return na,len(G),nt
def main(V,ra=None):
    V=V.rstrip('/')
    if not os.path.exists(V+'/ke_hoach.json'):print('Chưa có ke_hoach.json nên chưa lập được danh sách.');return 5
    K,L,ngoai=lay(V);na=sum(len(s['anh']) for s in L)+len(ngoai);ng=sum(1 for s in L if s['giong'])
    if not na and not ng:
        print('Đã đủ ảnh và giọng, không cần xin thiết kế gì thêm.')
        if ra and os.path.exists(ra):os.remove(ra)
        return 5
    print(f'Còn thiếu {na} ảnh, {ng} giọng.')
    for s in L:
        for x in s['anh']:print(f'  slide {s["so"]}  {hinh_can.goc(x["gui"])}: {LOAI[x["loai"]]}'+(f'. {x["mo_ta"]}'.replace('\n',' ')[:150] if x['mo_ta'] else ''))
    if ng:print('  giọng: '+', '.join(f'Slide{s["so"]}.mp3' for s in L if s['giong']))
    k=[str(s['so']) for s in L if s['net']]
    if k:print(f'  AI MỞ XEM slide {", ".join(k)}: PPT có hình ghép từ nét rời, máy không tính vào danh sách. Là hình cần làm lại thì thêm chỗ "THIEU_slideNN_1.png" vào kế hoạch rồi lập lại danh sách')
    k=[str(s['so']) for s in L if s['khong_cho']]
    if k:print(f'  Kịch bản tả hình nhưng PPT không chừa chỗ: slide {", ".join(k)}. Hỏi người viết nội dung')
    if ra:viet_docx(K,L,ngoai,ra);print(f'Danh sách gửi thiết kế: {ra}')
    return 0
if __name__=='__main__':
    if len(sys.argv)<2:sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:3]))
