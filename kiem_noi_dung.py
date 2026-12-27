"""Kiểm nội dung .story và so với PPTX. Dùng: kiem_noi_dung.py bai.story bai.pptx <môn, ví dụ HH10> [slide không có trên PPT, ví dụ "14 15"]"""
import sys,re,os,json,collections,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from xuat_scorm import Story
from pptx import Presentation
from lxml import etree
K=0.8881578947
SAI={r'\bvật lý\b':'vật lí',r'\bđịa lý\b':'địa lí',r'\bquản lý\b':'quản lí',r'\bxử lý\b':'xử lí',r'\bhóa\b':'hoá',r'\bhòa\b':'hoà',r'\bkhỏe\b':'khoẻ',r'\bhủy\b':'huỷ',r'\bthủy\b':'thuỷ',r'\bkỹ\b':'kĩ',r'\bmỹ\b':'mĩ',r'\blý thuyết\b':'lí thuyết',r'\bem có biết\b':'Mở rộng',r'\bhình \d+\.\d+':'bỏ số hình SGK',r'\bsgk\b':'bỏ',r'\d{4,}(?=\s*(?:đồng|m|km|kg|g|người))':'tách nhóm 3 chữ số',r'(?<![\w–-])-\d':'dùng dấu trừ −',r'\b(?:ĐBBB|BTB|ĐBNB|ĐBSCL|VN|TN|PTN|HS|GV)\b':'viết đủ',r'  +':'thừa dấu cách',r' [,.;:!?](?!\.)':'dấu cách trước dấu câu','→':'viết bằng chữ'}
# ---- nhắc về cách viết: máy không chắc nên chỉ ghi (xem lại)
NT='(?:H|He|Li|Be|B|C|N|O|F|Ne|Na|Mg|Al|Si|P|S|Cl|Ar|K|Ca|Cr|Mn|Fe|Co|Ni|Cu|Zn|Br|Ag|I|Ba|Au|Hg|Pb)'
def nhac_cach_viet(t,la_than,mon):
    """[lời nhắc] cho một đoạn chữ. la_than: đoạn thuộc nội dung chính (không phải tiêu đề, bảng, chú thích ảnh, nút, đáp án)"""
    o=[];t=t.replace('\u00a0',' ').strip()
    if la_than and len(t.split())>=6 and re.search(r'[\w)%”"]$',t) and not re.search(r'[.?!…]\s*(\([^()]*)?\)$|[?]',t):o.append('câu chưa có dấu chấm cuối')
    if la_than:
        for m in re.finditer(r':\s+([^\W\d_]+)(?:\s+([^\W\d_]))?',t):
            w=m[1]
            if re.match(r'Đáp án đúng: [A-F]\b',t):break
            if w[0].isupper() and not(m[2] and m[2].isupper()) and not(len(w)>1 and w.isupper()) and not re.fullmatch(NT+'{1,3}',w) and not re.match(r'^(bài|chương|phần|chủ đề|câu)\s',t,re.I):o.append(f'viết hoa sau dấu hai chấm: "{w}" (đúng nếu là tên riêng)');break
    m=re.search(r'(?<!\w)(VD|Vd|TCN|SCN|TG|TK|ĐKTC|NXB|TP\.?\s?HCM|TPHCM|KHTN|THPT|THCS|BCE|vs|v\.v)(?!\w)|\s&\s',t)
    if m:o.append(f'viết tắt "{m[0].strip()}": viết đủ chữ')
    for m in re.finditer(r'(?<![\d.,/])(\d{4,})(?![\d/])',t):
        n=int(m[1]);tr=t[:m.start()].lower()
        if 1000<=n<=2100 and not re.match(r'\s*(đồng|người|m|km|kg|g|cm|mm|lít|l|J|N|W|V|Pa|Hz|kJ|kcal|K|°C|m²|km²|ha|tấn)\b',t[m.end():]):continue    # có thể là năm
        if re.search(r'(mã|số hiệu|điện thoại|iso)\s*$',tr):continue
        o.append(f'số "{m[1]}": tách nhóm ba chữ số bằng dấu cách')
    m=re.search(r'(?<![\d.])\d{1,3}(?:\.\d{3})+(?![\d.])',t)
    if m:o.append(f'số "{m[0]}": tách nhóm bằng dấu cách, không dùng dấu chấm')
    m=re.search(r'\d\s*(?:độ C|oC|0C|ºC)\b',t)
    if m:o.append(f'"{m[0]}": viết °C')
    m=re.search(r'\d\s*[xX*]\s*\d',t)
    if m:o.append(f'"{m[0]}": dấu nhân là ×')
    m=re.search(r'\d\s-\s\d|\d-\d',t)
    if m:o.append(f'"{m[0]}": phép trừ dùng dấu −, khoảng số dùng dấu –')
    m=re.search(r'[\w)²³][=×÷][\w(−]|[\w)²³]\s[=×÷][\w(−]|[\w)²³][=×÷]\s[\w(−]',t)
    if m:o.append(f'"{m[0]}": thêm một dấu cách ở mỗi bên dấu toán học')
    m=re.search(r'(?<![\s(–-])–\s|\s–(?![\s\d]|$)',t)
    if m:o.append('dấu – chỉ có dấu cách ở một bên')
    return o
def quen_chi_so(q):
    """công thức hoá học gõ số thường, ví dụ H2O"""
    m=re.search(r'(?<![A-Za-z])(?=[A-Za-z]*\d)(?:'+NT+r'\d*){2,}(?![A-Za-z\d])|(?<![A-Za-z])(?:O2|H2|N2|Cl2|O3|F2|Br2|I2)(?![A-Za-z\d])',q);return m and m[0]
s=Story(sys.argv[1]);p=Presentation(sys.argv[2]);M_=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mon','mon.json'),encoding='utf-8'))[sys.argv[3]];Q={k:tuple(M_[k]) for k in('dau','than','chu')};Q['cthuc']=M_.get('cong_thuc');L=[];THEM={int(x) for x in(sys.argv[4].split() if len(sys.argv)>4 else [])};C=collections.Counter()
n=len(p.slides);
if len(s.slides)-len(THEM)!=n:L.append(f'SỐ SLIDE: .story có {len(s.slides)-len(THEM)} slide theo PPT, PPTX có {n}')
if THEM:L.append(f'(xem lại) {len(THEM)} slide không có trên PPT, thêm theo kế hoạch: {", ".join(map(str,sorted(THEM)))}')
def chu_pptx(sh):
    for x in sh:
        if x.shape_type==6:yield from chu_pptx(x.shapes);continue
        if x.has_text_frame and x.text_frame.text.strip():yield x.text_frame.text
        if getattr(x,'has_table',False) and x.has_table:
            for r in x.table.rows:
                for c in r.cells:
                    if c.text.strip():yield c.text
def tu(t):
    t=unicodedata.normalize('NFC',t).lower()
    for a,b in(('vật lý','vật lí'),('hóa','hoá'),('hòa','hoà'),('khỏe','khoẻ'),('hủy','huỷ'),('thủy','thuỷ'),('kỹ','kĩ')):t=t.replace(a,b)
    return re.findall(r'[\w]+',t)
ten=[]
PS=iter(p.slides)
for i,(r,ps) in enumerate([(r,None if k in THEM else next(PS,None)) for k,r in enumerate(s.slides,1)],1):
    D=[]
    for x in r.iter():
        if not isinstance(x.tag,str) or x.find('loc') is None:continue
        if x.tag=='table':D+=[(x,c.get('text')) for c in x.find('table').iter() if c.get('text')]
        elif x.get('name')=='Chu hinh':                     # chữ trong hình vẽ bằng code
            for q in etree.fromstring(x.findtext('text').replace('\r','')).iter('Span'):
                y=q.find('Style');pt=round(float(y.get('FontSize'))/K,1);f=y.get('FontFamily')
                if f not in(Q['chu'][0],Q['cthuc'],'Arial') or pt<.8*Q['chu'][1]:L.append(f'slide {i}: chữ trong hình {f} {pt} không đúng quy định: "{q.get("Text")[:40]}"')
        elif x.findtext('text'):D.append((x,x.findtext('text')))
    o_trong=any(x.tag=='textEntry' or re.fullmatch(r'O \d+',x.get('name') or '') for x in r.iter() if isinstance(x.tag,str))      # bài điền, kéo thả: câu bị tách quanh ô trống
    NH=[];CT_={x.get('parentG') for x in r.iter() if isinstance(x.tag,str) and x.get('parentG') and x.get('name')!='Chu hinh' and (x.get('name')=='Net' or 'FontFamily="Cambria Math"' in (x.findtext('text') or ''))}   # nhóm có công thức: câu bị tách thành nhiều mảnh
    chu=[]
    for x,d in D:
        for b in etree.fromstring(d.replace('\r','')).iter('Block'):
            t=re.sub(r'%\w+%','',''.join(q.get('Text') for q in b.iter('Span'))).rstrip('\n');chu+=[t]*(x.get('name')!='So bai')      # BÀI <số> ở sơ đồ tổng kết do công cụ thêm, không so với PPTX
            for q in b.iter('Span'):
                y=q.find('Style');pt=round(float(y.get('FontSize'))/K,1);f=y.get('FontFamily');it=y.get('FontIsItalic')=='True'
                if not q.get('Text').strip():continue
                C[f,pt,'B' if y.get('FontIsBold')=='True' else '','I' if it else '']+=1
                ok=(f,pt) in(Q['dau'],Q['than']) or(f,pt)==Q['chu'] and it or f==Q['cthuc'] and (pt==Q['than'][1] or x.get('parentG') in CT_ and pt<Q['than'][1]) or it and pt==8 and f==Q['chu'][0] or f==Q['dau'][0] and pt>=Q['dau'][1]
                if not ok:L.append(f'slide {i}: font {f} {pt}{" nghiêng" if it else ""} không đúng quy định: "{q.get("Text")[:40]}"')
            Y=[q.find('Style') for q in b.iter('Span') if q.get('Text').strip()]
            if Y and i>1:
                than=x.tag!='table' and x.get('parentG') not in CT_ and not(x.tag=='textBox' and o_trong) and not re.match(r'Dap an|Nut',x.get('name') or '') and not all(y.get('FontFamily')==Q['dau'][0] and round(float(y.get('FontSize'))/K,1)>=Q['dau'][1] or y.get('FontIsItalic')=='True' or y.get('FontIsBold')=='True' for y in Y)
                for m in nhac_cach_viet(t,than,sys.argv[3]):NH.append(f'(xem lại) slide {i}: {m} | {t.strip()[:70]}')
                if sys.argv[3][:2] in('HH','SH','LS','DL','VL'):
                    for q in b.iter('Span'):
                        if q.find('Style').get('Elevation') in(None,'Normal') and quen_chi_so(q.get('Text')):NH.append(f'(xem lại) slide {i}: "{quen_chi_so(q.get("Text"))}": số phải là chỉ số dưới, gõ dạng H_2_O')
            if x.get('parentG') in CT_:t=re.sub(r' \. ',' · ',t)          # dấu nhân trong công thức
            for a,b_ in SAI.items():
                m=re.search(a,t.replace('\u00a0',' '),re.I if a.islower() or '\\b' in a and not a.startswith('\\b(?:Đ') else 0)
                if m:L.append(f'slide {i}: "{m.group(0)}" nên là: {b_} | {t[:60]}')
    L+=list(dict.fromkeys(NH))
    if i>1 and ps is not None:
        A=collections.Counter(tu(' '.join(chu)));B=collections.Counter(tu(' '.join(chu_pptx(ps.shapes))));th=[w for w in (B-A) if not w.isdigit()];tr=[w for w in (A-B)]
        if th:L.append(f'(xem lại) slide {i}: chữ có trong PPTX, chưa thấy trên slide: '+' '.join(th[:25]))
        if tr:L.append(f'(xem lại) slide {i}: chữ trên slide, không có trong phần chữ của PPTX: '+' '.join(tr[:25]))
    for x in r.find('shapeLst'):
        a=x.find('animEffect/entr')
        if a is not None and len(a) and (a[0].tag!='fade' or a[0].get('dur')!='PT0.5S'):L.append(f'slide {i}: hiệu ứng {a[0].tag} {a[0].get("dur")}')
        if s.tg(x)[2] is False and x.tag!='sound' and x.get('name')!='Khoa dap an':L.append(f'slide {i}: {x.get("name")} không hiện đến hết slide')
    if r.get('advMode')!='user':L.append(f'slide {i}: tự chuyển slide')
    ten.append(r.get('name'))
for t,c in collections.Counter(ten).items():
    if c>1:L.append(f'tên slide trùng: {t}')
P=s.player()
if P['ten']!=ten[0]:L.append(f'tiêu đề player "{P["ten"]}" khác tên bài "{ten[0]}"')
if (P['lui'],P['tiep'])!=('Quay lại','Tiếp tục'):L.append(f'tên nút player: {P["lui"]}, {P["tiep"]}')
MUC=s.toc(s.st.find('toc'))
if len(MUC)==0:L.append('mục lục trống')
elif len(MUC)>=8 and not any(e['k'] for e in MUC):L.append(f'(xem lại) mục lục có {len(MUC)} mục ngang hàng, chưa chia mục lớn và mục con. Thêm "con": true cho slide thuộc một phần')
print('Số slide .story / PPTX:',len(s.slides),'/',n);print('Font:',', '.join(f'{f} {q:g}{b}{i} x{c}' for (f,q,b,i),c in sorted(C.items())));print('\n'.join(L) or 'Không có gì phải sửa')
