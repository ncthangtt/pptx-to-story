"""Kiểm nội dung .story và so với PPTX. Dùng: kiem_noi_dung.py bai.story bai.pptx <môn, ví dụ HH10> [slide không có trên PPT, ví dụ "14 15"]"""
import sys,re,os,json,collections,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from xuat_scorm import Story
from pptx import Presentation
from lxml import etree
K=0.8881578947
SAI={r'\bvật lý\b':'vật lí',r'\bđịa lý\b':'địa lí',r'\bquản lý\b':'quản lí',r'\bxử lý\b':'xử lí',r'\bhóa\b':'hoá',r'\bhòa\b':'hoà',r'\bkhỏe\b':'khoẻ',r'\bhủy\b':'huỷ',r'\bthủy\b':'thuỷ',r'\bkỹ\b':'kĩ',r'\bmỹ\b':'mĩ',r'\blý thuyết\b':'lí thuyết',r'\bem có biết\b':'Mở rộng',r'\bhình \d+\.\d+':'bỏ số hình SGK',r'\bsgk\b':'bỏ',r'\d{4,}(?=\s*(?:đồng|m|km|kg|g|người))':'tách nhóm 3 chữ số',r'(?<![\w–-])-\d':'dùng dấu trừ −',r'\b(?:ĐBBB|BTB|ĐBNB|ĐBSCL|VN|TN|PTN|HS|GV)\b':'viết đủ',r'  +':'thừa dấu cách',r' [,.;:!?](?!\.)':'dấu cách trước dấu câu','→':'viết bằng chữ'}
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
        elif x.findtext('text'):D.append((x,x.findtext('text')))
    chu=[]
    for x,d in D:
        for b in etree.fromstring(d.replace('\r','')).iter('Block'):
            t=''.join(q.get('Text') for q in b.iter('Span'));chu.append(t)
            for q in b.iter('Span'):
                y=q.find('Style');pt=round(float(y.get('FontSize'))/K,1);f=y.get('FontFamily');it=y.get('FontIsItalic')=='True'
                if not q.get('Text').strip():continue
                C[f,pt,'B' if y.get('FontIsBold')=='True' else '','I' if it else '']+=1
                ok=(f,pt) in(Q['dau'],Q['than']) or(f,pt)==Q['chu'] and it or f==Q['cthuc'] and pt==Q['than'][1] or it and pt==8 and f==Q['chu'][0] or f==Q['dau'][0] and pt>=Q['dau'][1]
                if not ok:L.append(f'slide {i}: font {f} {pt}{" nghiêng" if it else ""} không đúng quy định: "{q.get("Text")[:40]}"')
            for a,b_ in SAI.items():
                m=re.search(a,t.replace('\u00a0',' '),re.I if a.islower() or '\\b' in a and not a.startswith('\\b(?:Đ') else 0)
                if m:L.append(f'slide {i}: "{m.group(0)}" nên là: {b_} | {t[:60]}')
    if i>1 and ps is not None:
        A=collections.Counter(tu(' '.join(chu)));B=collections.Counter(tu(' '.join(chu_pptx(ps.shapes))));th=[w for w in (B-A) if not w.isdigit()];tr=[w for w in (A-B)]
        if th:L.append(f'(xem lại) slide {i}: chữ có trong PPTX, chưa thấy trên slide: '+' '.join(th[:25]))
        if tr:L.append(f'(xem lại) slide {i}: chữ trên slide, không có trong phần chữ của PPTX: '+' '.join(tr[:25]))
    for x in r.find('shapeLst'):
        a=x.find('animEffect/entr')
        if a is not None and len(a) and (a[0].tag!='fade' or a[0].get('dur')!='PT0.5S'):L.append(f'slide {i}: hiệu ứng {a[0].tag} {a[0].get("dur")}')
        if s.tg(x)[2] is False and x.tag!='sound':L.append(f'slide {i}: {x.get("name")} không hiện đến hết slide')
    if r.get('advMode')!='user':L.append(f'slide {i}: tự chuyển slide')
    ten.append(r.get('name'))
for t,c in collections.Counter(ten).items():
    if c>1:L.append(f'tên slide trùng: {t}')
P=s.player()
if P['ten']!=ten[0]:L.append(f'tiêu đề player "{P["ten"]}" khác tên bài "{ten[0]}"')
if (P['lui'],P['tiep'])!=('Quay lại','Tiếp tục'):L.append(f'tên nút player: {P["lui"]}, {P["tiep"]}')
if len(s.toc(s.st.find('toc')))==0:L.append('mục lục trống')
print('Số slide .story / PPTX:',len(s.slides),'/',n);print('Font:',', '.join(f'{f} {q:g}{b}{i} x{c}' for (f,q,b,i),c in sorted(C.items())));print('\n'.join(L) or 'Không có gì phải sửa')
