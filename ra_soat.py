"""Rà file đầu vào TRƯỚC khi làm: cái gì đã rõ, cái gì phải hỏi người dùng. Chỉ đọc, không sửa file nào.
Dùng: python3 ra_soat.py <thư mục người dùng gửi> <hoc_lieu|thiet_ke> [mã bài]
Chưa biết người dùng ở vị trí nào thì bỏ trống, lệnh in câu phải hỏi đầu tiên.
In ba phần: ĐÃ RÕ, CẦN HỎI (kèm đề xuất), AI TỰ XEM THÊM. Ghi cùng nội dung ra _RA_SOAT.txt trong thư mục đó.
Thư mục chưa cần xếp theo tên chuẩn; file để lẫn lộn cũng được."""
import sys,os,re,zipfile,unicodedata,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bai_hoc,hinh_can,nhan_xet
from dung import MON,tim_mon
MON_TEN={'VL':'vật l[íý]','HH':'h[oó][aá](?: học)?','SH':'sinh(?: học)?','DL':'địa l[íý]','LS':'lịch sử','TO':'toán','TA':'tiếng anh'}
DANG=[('trắc nghiệm',r'trắc nghiệm|chọn đáp án|chọn câu trả lời|khoanh','trac_nghiem'),('kéo thả, nối',r'kéo[ -]?thả|kéo .{0,20}vào|nối (?:cột|ý|mỗi|các)|ghép (?:cột|ý|nối)','keo_tha'),('điền vào chỗ trống',r'điền (?:từ|số|vào|chữ|dấu)|chỗ trống','dien'),('đúng hay sai',r'đúng (?:hay|hoặc) sai|đúng ?/ ?sai|\(đ\)|đúng ghi đ','dung_sai'),('phân loại',r'phân loại|xếp .{0,30}(?:vào|thành) .{0,10}nhóm','phan_loai')]
CHUA=[('tìm ô chữ, giải ô chữ',r'ô chữ'),('sắp xếp thứ tự',r'sắp xếp .{0,40}(?:thứ tự|trình tự|từ (?:bé|lớn|nhỏ))'),('nút bấm trên hình',r'hotspot|bấm vào (?:từng |các )?(?:vị trí|vùng|điểm|bộ phận)')]
MUC=[('Mục tiêu',r'mục tiêu|yêu cầu cần đạt'),('Kiến thức cần nhớ',r'kiến thức cần nhớ|ghi nhớ|em cần nhớ'),('Nội dung bài học',r'nội dung bài|nội dung chính'),('Khởi động',r'khởi động|mở đầu'),('Luyện tập',r'luyện tập|bài tập|củng cố'),('Vận dụng',r'vận dụng'),('Tổng kết',r'tổng kết|tóm tắt')]
N=lambda s:unicodedata.normalize('NFC',s or '')
PLAYER={'player_cam.xml':'Cam','player_xanhduong.xml':'Xanh dương','player_xanhla.xml':'Xanh lá'}
def quet(V):
    F=collections.defaultdict(list)
    for g,D,L in os.walk(V):
        D[:]=[d for d in D if d not in('hinh_ve','xem_truoc','can_xem','ket_qua','soat','tim_anh','hinh_anh_goc') and not d.startswith('.')]
        for f in sorted(L):
            if f.startswith(('~$','.','_','ppt_')):continue
            e=os.path.splitext(f)[1].lower();k={'.pptx':'ppt','.ppt':'ppt_cu','.docx':'kb','.doc':'kb_cu','.story':'story','.mp3':'giong','.wav':'giong','.m4a':'giong','.png':'anh','.jpg':'anh','.jpeg':'anh','.webp':'anh','.zip':'nen','.rar':'nen','.7z':'nen','.pdf':'pdf'}.get(e)
            if k:F[k].append(os.path.relpath(os.path.join(g,f),V).replace(os.sep,'/'))
    F['sgk']=[f for f in F['anh'] if re.search(r'hinh_sgk|sgk',f,re.I)];F['anh']=[f for f in F['anh'] if f not in F['sgk']];return F
def doan_ma(V,F,chu):
    """(mã, lấy từ đâu)"""
    for f in F['ppt']+F['kb']+F['story']+[os.path.basename(os.path.abspath(V))]:
        m=re.search(r'(?<![A-Za-z])(HH|VL|LS|SH|DL|TO|TA)\s*[-_]?(\d{1,2})[ _-]*B(?:ÀI|AI)?[ _.-]*(\d{1,2})(?!\d)',N(f).upper())
        if m:return f'{m[1]}{int(m[2])}B{int(m[3]):02d}',f'tên "{os.path.basename(f)}"'
    x=N(' '.join(F['ppt']+F['kb'])+' '+chu[:4000]).lower()
    for k,t in MON_TEN.items():
        m=re.search(rf'\b{t}\s*(?:lớp\s*)?(\d{{1,2}})\b',x);b=re.search(r'\bbài\s*(\d{1,2})\b',x)
        if m and b:return f'{k}{int(m[1])}B{int(b[1]):02d}','chữ trên bìa hoặc tên file'
    return None,''
def doc_ppt(p):
    """[(chữ, có ảnh, có ghi chú)] từng slide"""
    from pptx import Presentation
    o=[]
    def di(S):
        for s in S:
            if s.shape_type==6:yield from di(s.shapes)
            else:yield s
    for s in Presentation(p).slides:
        t=[];a=False
        for x in di(s.shapes):
            if x.has_text_frame:t.append(x.text_frame.text)
            if getattr(x,'has_table',False) and x.has_table:t+=[c.text for r in x.table.rows for c in r.cells]
            a|=x.shape_type==13
        o.append((N('\n'.join(t)),a,N(s.notes_slide.notes_text_frame.text).strip() if s.has_notes_slide and s.notes_slide.notes_text_frame else ''))
    return o
def doc_kb(p):
    """(toàn bộ chữ, số slide ghi trong bảng, có cột lời giảng)"""
    import docx
    d=docx.Document(p);t=[x.text for x in d.paragraphs];so=set();loi=False
    for b in d.tables:
        dau=[N(c.text).strip().lower() for c in b.rows[0].cells];loi|=any(x in c for c in dau for x in('lời giảng','lời thoại','lời đọc'));cs=next((k for k,x in enumerate(dau) if re.match(r'(slide|stt|số)\b',x)),None)
        for r in b.rows:
            c=[x.text for x in r.cells];t+=list(dict.fromkeys(c))
            if cs is not None and re.fullmatch(r'(?:slide\s*)?\d{1,2}',c[cs].strip(),re.I):so.add(int(re.search(r'\d+',c[cs])[0]))
    return N('\n'.join(t)),len(so),loi
def so_slide(f):
    b=os.path.splitext(os.path.basename(f))[0];m=re.search(r'slide\s*0*(\d+)',b,re.I) or re.match(r'\s*0*(\d+)',b);return int(m[1]) if m else None
def ten_slide(p):
    """tên các slide có sẵn trong template"""
    z=zipfile.ZipFile(p);return [N(m[1]) for f in sorted(z.namelist()) if re.match(r'story/slides/[^/]+\.xml$',f) for m in[re.search(r'<sld\b[^>]*?\sname="([^"]*)"',z.read(f).decode('utf-8-sig')[:5000])] if m]
def ra(V,ma=None,tk=False):
    """tk: người dùng ở vị trí thiết kế, chỉ làm ảnh nên không hỏi template, giọng, bài tập"""
    RO=[];HOI=[];TU=[];F=quet(V);hoi=lambda c,d:HOI.append((c,d));nam=lambda L,n=4:', '.join(os.path.basename(x) for x in L[:n])+(f' và {len(L)-n} file nữa' if len(L)>n else '')
    if F['nen']:TU.append(f'có file nén {nam(F["nen"])}: giải nén rồi chạy lại lệnh này')
    for k,t in(('ppt_cu','.ppt'),('kb_cu','.doc')):
        if F[k]:TU.append(f'{nam(F[k])} là định dạng {t} cũ: đổi sang {t}x (LibreOffice hoặc nhờ người dùng lưu lại) rồi chạy lại')
    P=[];kb='';loi=False;nk=0
    if F['ppt']:
        if len(F['ppt'])>1:hoi(f'Có {len(F["ppt"])} file PowerPoint: {nam(F["ppt"])}. Làm theo file nào?','file sửa gần nhất: '+os.path.basename(max(F['ppt'],key=lambda f:os.path.getmtime(os.path.join(V,f)))))
        try:P=doc_ppt(os.path.join(V,max(F['ppt'],key=lambda f:os.path.getmtime(os.path.join(V,f)))));RO.append(f'PPT có {len(P)} slide.'+(' Ảnh đặt tên theo số slide của PPT' if tk else f' Bài sẽ có đúng {len(P)} slide, giữ nguyên chữ như PPT'))
        except Exception as e:hoi(f'Không mở được file PowerPoint ({type(e).__name__}). Gửi lại file được không?','lưu lại bằng PowerPoint dạng .pptx')
        try:NX=nhan_xet.doc(os.path.join(V,max(F['ppt'],key=lambda f:os.path.getmtime(os.path.join(V,f)))))
        except Exception:NX=[];TU.append('không đọc được nhận xét (comment) trong PPT: mở PowerPoint xem có cái nào không')
        if NX:
            RO.append(f'PPT có {len(NX)} nhận xét (comment) của người duyệt, nói lại cho người dùng từng cái và sẽ làm thế nào');TU.append('NHẬN XÉT CỦA NGƯỜI DUYỆT TRÊN PPT. Mở slide xem đã sửa sẵn chưa, chưa thì phải làm theo; chỗ chưa rõ hoặc trái với kịch bản thì hỏi. Xử lý xong ghi vào nhan_xet.json (python3 nhan_xet.py <đầu vào>):'+''.join(f'\n      {k}. {nhan_xet.dong(a)}'+(' (đã đánh dấu xong trên PowerPoint)' if a['da_xong'] else '') for k,a in enumerate(NX,1)))
    if F['kb']:
        q=sorted(F['kb'],key=lambda f:('kich' in f.lower() or 'kịch' in N(f).lower(),os.path.getsize(os.path.join(V,f))))[-1]
        try:kb,nk,loi=doc_kb(os.path.join(V,q));RO.append(f'kịch bản: {os.path.basename(q)}'+(', có cột lời giảng' if loi else ''))
        except Exception as e:hoi(f'Không mở được kịch bản {os.path.basename(q)} ({type(e).__name__}). Gửi lại được không?','lưu lại bằng Word dạng .docx')
        if len(F['kb'])>1:TU.append(f'có {len(F["kb"])} file Word: {nam(F["kb"])}. Mở ra xem file nào là kịch bản, file nào là việc khác')
    if not F['ppt'] and not F['ppt_cu']:
        if tk:hoi('Bài này chưa có PPT. Gửi thêm được không?','gửi PPT, vì vị trí ảnh và số slide lấy theo PPT')
        else:hoi('Bài này chưa có PPT. Gửi thêm PPT, hay dựng thẳng từ kịch bản?','gửi PPT, vì số slide và chữ trên slide đều lấy theo PPT. Dựng từ kịch bản thì AI phải tự soạn một file PPT trước và bạn duyệt file đó' if kb else 'gửi PPT và kịch bản')
    if not F['kb'] and not F['kb_cu']:
        gc=sum(1 for p in P if len(p[2])>40)
        if tk:hoi('Bài này chưa có kịch bản. Có gửi thêm không?','có thì tốt, vì kịch bản hay tả rõ cần hình gì; không có thì dựa vào PPT')
        else:hoi('Bài này chưa có kịch bản. Có gửi thêm không?',f'không có cũng dựng được: PPT có lời giảng trong phần Ghi chú của {gc} slide, công cụ tự lấy làm lời gốc và phụ đề' if gc else 'không có cũng dựng được, nhưng phụ đề lấy từ máy nghe nên phải đọc lại')
    chu='\n'.join(p[0] for p in P)
    if not ma:
        ma,tu=doan_ma(V,F,chu+'\n'+kb)
        if ma:RO.append(f'mã bài {ma}, suy từ {tu}')
        else:m=next((x for f in F['story'] for x in MON if re.search(rf'(?<![A-Z]){x}(?!\d)',os.path.basename(f).upper())),None);hoi('Bài này môn gì, lớp mấy, bài số mấy?',f'theo template thì là {m}, chỉ cần cho biết bài số mấy' if m else 'viết dạng VL10B09')
    mon=tim_mon(ma[:2],ma) if ma else None
    if ma and not mon:hoi(f'Môn và lớp của {ma} chưa có trong công cụ. Có bài mẫu đã duyệt hoặc quy định font của môn này không?','gửi template và một bài đã duyệt, AI khai môn mới theo THEM_MON.md')
    if P and nk and nk!=len(P):hoi(f'PPT có {len(P)} slide, kịch bản có {nk} slide. Theo bên nào?','theo số slide của PPT' if tk else 'theo PPT; phần kịch bản thừa ra thì liệt kê để bạn quyết')
    if tk:
        if F['anh']:RO.append(f'đã có {len(F["anh"])} ảnh')
        if F['sgk']:RO.append(f'có {len(F["sgk"])} ảnh chụp hình SGK để tham khảo')
        TU+=['xếp file: chép PPT thành ppt.pptx, kịch bản thành kich_ban.docx trong một thư mục riêng, rồi chạy thiet_ke.py xem','mở từng slide PPT: hình nào đang có, chỗ nào chờ ảnh, hình nào ghép từ nét rời, chữ và số liệu cạnh hình','tìm đúng trang SGK của bài (tai_sgk.py, VE_HINH.md) và mở ra đọc trước khi vẽ; không lấy được thì nhờ người dùng chụp trang sách','chia từng ảnh vào một trong hai loại: vẽ bằng code, hoặc tìm ảnh thật. Ảnh nào không chắc thì hỏi, kèm đề xuất']
        return ma,RO,HOI,TU
    # ---- template, bài mẫu
    T=[f for f in F['story'] if re.search(r'(^|/)T_|template|mẫu|mau',N(f),re.I)] or F['story'][:1];khac=[f for f in F['story'] if f not in T]
    X=[f'"Template {MON[mon]["ten"]}"' if mon else 'template của môn'] if not T else []
    px=MON[mon].get('player') if mon else None
    if px and not any(os.path.basename(f).lower().endswith('.xml') and 'player' in f.lower() for _,_,F_ in os.walk(V) for f in F_):X.append(f'"Setting Player {PLAYER.get(px,px)}" (lưu tên {px})')
    if X:hoi(f'Còn thiếu {" và ".join(X)}. Bạn tải giúp được không?',f'mở sheet tài liệu của đơn vị, mục TEMPLATE và SETTING PLAYER, lấy bản có ngày cập nhật mới nhất. '+('Template bắt buộc phải có' if not T else 'Không có setting player thì thanh điều khiển giữ màu của template'))
    if not T:pass
    else:
        try:
            S=ten_slide(os.path.join(V,T[0]));RO.append(f'template: {os.path.basename(T[0])}, có {len(S)} slide mẫu');tat=lambda x:[n for n,r in MUC if re.search(r,x.lower())];a,b=tat('\n'.join(S)),tat('\n'.join(p[0][:120] for p in P))
            le=[x for x in a if x not in b]
            if le and P:hoi(f'Template có slide mẫu {", ".join(le)} mà PPT không có. Bỏ hay cần giữ?','bỏ, vì số slide theo PPT. PPT gọi phần đó bằng tên khác thì cho AI biết')
        except Exception:hoi(f'Không mở được template {os.path.basename(T[0])}. Gửi lại được không?','xin lại file gốc từ người giữ template')
    if len(T)>1:hoi(f'Có {len(T)} template: {nam(T)}. Dùng file nào?',os.path.basename(T[0]))
    if khac:hoi(f'{nam(khac)} có phải bài mẫu đã duyệt để làm theo không?','đúng thì AI xem cách bày của bài đó, không chép nội dung')
    else:hoi('Có bài nào cùng môn đã được duyệt để AI đối chiếu cách bày không?','không có cũng được, AI theo nguyên tắc chung của công cụ')
    # ---- ảnh
    ca=[i for i,p in enumerate(P,1) if p[1]]
    if F['anh']:
        s=[so_slide(f) for f in F['anh']];kho=[f for f,x in zip(F['anh'],s) if x is None];RO.append(f'{len(F["anh"])} ảnh thiết kế')
        qua=[f for f,x in zip(F['anh'],s) if x and P and x>len(P)]
        if kho:TU.append(f'{len(kho)} ảnh không có số slide trong tên ({nam(kho)}): mở ra xem rồi tự ghép vào đúng slide, không ghép được mới hỏi')
        if qua:hoi(f'Ảnh {nam(qua)} có số slide lớn hơn số slide của PPT. Bộ ảnh có làm theo bản PPT cũ không?','kiểm lại bộ ảnh với PPT đang gửi')
    elif P:
        hoi('Chưa có ảnh của thiết kế. Dựng nháp trước để thiết kế làm song song nhé?','dựng nháp, chỗ thiếu để ô xám, kèm danh sách ảnh và giọng theo từng slide để gửi thiết kế. Khi có thì đưa lại, công cụ làm nốt'+(f'. PPT có ảnh ở slide {", ".join(map(str,ca))}, tạm dùng ảnh đó' if ca else ''))
    # ---- giọng
    if F['giong']:
        s={so_slide(f) for f in F['giong']};th=[i for i in range(1,len(P)+1) if i not in s];RO.append(f'{len(F["giong"])} file giọng đọc')
        if None in s:TU.append('có file giọng không có số slide trong tên: nghe thử rồi ghép')
        elif th and P:hoi(f'Slide {", ".join(map(str,th))} chưa có file giọng. Cố ý để im hay còn thiếu?','còn thiếu thì cứ dựng nháp, gửi thêm thì gắn vào sau; slide câu hỏi để im được')
    else:hoi('Chưa có giọng đọc. Sẽ gửi sau, hay bài này không có giọng?','gửi sau: dựng nháp trước, có giọng thì gắn thẳng vào bài và khớp lại')
    # ---- bài tập
    tat_ca=(chu+'\n'+kb).lower();co=[t for t,r,_ in DANG if re.search(r,tat_ca)];la=[t for t,r in CHUA if re.search(r,tat_ca)]
    if co:RO.append('có vẻ có bài tập dạng: '+', '.join(co)+'. Công cụ làm được các dạng này')
    if la:hoi(f'Bài có dạng tương tác công cụ chưa làm được: {", ".join(la)}. Đổi sang dạng nào?','kéo thả hoặc trắc nghiệm, hoặc người làm tay trong Storyline')
    if re.search(DANG[0][1],kb.lower()) and P and not re.search(DANG[0][1]+r'|câu \d+',chu.lower()):hoi('Kịch bản có câu trắc nghiệm nhưng PPT không có. Có đưa vào bài không?','không, vì số slide theo PPT. Muốn thêm thì cho biết đáp án đúng')
    if co and not re.search(r'đáp án(?: đúng)?\s*:|đáp án đúng|key',tat_ca):TU.append('chưa thấy ghi đáp án đúng: tìm trong PPT (chữ tô màu, in đậm) và kịch bản. Không thấy thì HỎI, không tự chọn')
    TU+=['mở từng slide PPT ra xem: slide nào có hình, bảng vẽ bằng ô rời, công thức, chữ sai chính tả, số liệu lệch với hình','so chữ trên PPT với kịch bản; chỗ nào lệch thì ghi lại và báo, mặc định theo PPT',*(['tìm đúng bài này trong SGK (tai_sgk.py, xem VE_HINH.md): so kiến thức, thuật ngữ, hình minh hoạ và chú thích'] if mon else []),'xác định ở mỗi slide đâu là ý chính, ý nhánh, công thức chính, kết luận (KE_HOACH.md, mục Phân cấp)']
    return ma,RO,HOI,TU
def main(a):
    if not a or not os.path.isdir(a[0]):sys.exit(__doc__)
    V=a[0].rstrip('/');k={'hoc_lieu':0,'hoclieu':0,'hl':0,'thiet_ke':1,'thietke':1,'tk':1};tk=next((k[x.lower()] for x in a[1:] if x.lower() in k),None);m_=[x for x in a[1:] if x.lower() not in k]
    if tk is None:
        print('CHƯA BIẾT VỊ TRÍ CỦA NGƯỜI DÙNG. Tin nhắn của họ đã nói rõ thì chạy lại lệnh này kèm hoc_lieu hoặc thiet_ke. Chưa rõ thì hỏi đúng một câu này trước, chưa hỏi gì khác:\n\n  Bạn đang làm ở vị trí nào?\n  1. Học liệu: dàn bài thành file .story.\n  2. Thiết kế: vẽ hình minh hoạ, tìm ảnh thật cho bài.\n');return
    ma,RO,HOI,TU=ra(V,m_[0].upper() if m_ else None,bool(tk));L=[f'RÀ SOÁT CHO {"THIẾT KẾ" if tk else "HỌC LIỆU"}: {ma or "chưa rõ mã bài"}','','ĐÃ RÕ, nói lại cho người dùng trong một hai câu, không hỏi lại:']+[f'  - {x}' for x in RO]
    L+=['','CẦN HỎI. Gộp thành MỘT tin nhắn, đánh số, câu nào cũng kèm đề xuất. Người dùng có thể trả lời "theo đề xuất":']+[f'  {i}. {c}\n     Đề xuất: {d}.' for i,(c,d) in enumerate(HOI,1)]
    L+=['','AI TỰ XEM THÊM trước khi hỏi. Chỗ nào chưa rõ thì thêm vào cùng tin nhắn đó:']+[f'  - {x}' for x in TU]
    print('\n'.join(L));print();bai_hoc.in_so(ma or '',V)
    try:open(os.path.join(V,'_RA_SOAT.txt'),'w',encoding='utf-8').write('\n'.join(L)+'\n')
    except OSError:pass
if __name__=='__main__':main(sys.argv[1:])
