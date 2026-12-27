"""Kiểm đầu vào TRƯỚC khi dựng: PPT, template, player, ảnh và giọng của từng slide.
Dùng: python3 kiem_dau_vao.py <thư mục đầu vào> <ke_hoach.json hoặc mã môn>
Thoát 1 nếu thiếu thứ gì. NHAP=1 thì chỉ báo, không chặn (bản nháp: ảnh thiếu thành ô xám, slide thiếu giọng thì không có tiếng)."""
import sys,os,re,glob,json,zipfile
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import giong,ke_hoach,hinh_can
from dung import MON,tim_mon
from pptx import Presentation
def soi_anh(p):
    try:im=Image.open(p);im.load()
    except Exception:return 'không mở được, file hỏng. Xin lại ảnh'
    if 'A' in im.convert('RGBA').getbands() and im.convert('RGBA').getextrema()[3][1]==0:return 'trong suốt hoàn toàn, không có gì để hiện'
    if min(im.size)<40:return f'quá nhỏ ({im.size[0]}x{im.size[1]} điểm ảnh)'
def kiem(V,K=None,mon=None):
    THIEU=[];NHAC=[];p=V+'/ppt.pptx'
    if not os.path.exists(p):return ['ppt.pptx: không thấy file PowerPoint của bài. Chép vào và đặt đúng tên ppt.pptx'],[]
    try:n=len(Presentation(p).slides)
    except Exception as e:return [f'ppt.pptx: không mở được ({e})'],[]
    if K and ke_hoach.soat_kieu(ke_hoach.chuan(K)):return THIEU+ke_hoach.soat_kieu(K),NHAC
    T=sorted(glob.glob(V+'/T_*.story'))
    if K and K.get('template'):T=[V+'/'+K['template']] if os.path.exists(V+'/'+K['template']) else []
    if not T:THIEU.append('template: không thấy file T_*.story. Chép template của môn vào, đặt tên bắt đầu bằng T_, ví dụ T_DL10.story. Chưa có file thì tìm ở sheet tài liệu của đơn vị, mục TEMPLATE')
    elif len(T)>1:NHAC.append(f'có {len(T)} template, đang dùng {os.path.basename(T[0])}. Muốn dùng file khác thì ghi "template" trong ke_hoach.json')
    for t in T[:1]:
        try:
            with zipfile.ZipFile(t) as z:z.read('story/story.xml')
        except Exception:THIEU.append(f'template {os.path.basename(t)}: không mở được, file hỏng hoặc không phải file Storyline 360. Xin lại file')
        k=re.match(r'T_([A-Za-z]{2}\d{1,2})(?=[._ -])',os.path.basename(t));mm=(tim_mon(K['mon'],K.get('ma') or '') if K and K.get('mon') else mon)
        if k and mm and k[1].upper()!=mm:THIEU.append(f'template {os.path.basename(t)} là của {k[1].upper()}, bài này là {mm}. Chép đúng template của môn vào, hoặc đổi tên file nếu đặt nhầm tên')
    m=tim_mon(K['mon'],K.get('ma') or '') if K and K.get('mon') else mon
    if m in MON and MON[m].get('player') and not os.path.exists(V+'/'+MON[m]['player']):NHAC.append(f'không có {MON[m]["player"]}: thanh điều khiển giữ màu của template. File này ở sheet tài liệu của đơn vị, mục SETTING PLAYER')
    if os.path.exists(V+'/kich_ban.docx'):
        try:giong.doc_kich_ban(V)
        except Exception:THIEU.append('kich_ban.docx: không mở được, file hỏng hoặc không phải .docx. Lưu lại bằng Word rồi chép vào')
    if not glob.glob(V+'/kich_ban.*') and not giong.ghi_chu_ppt(V):NHAC.append('không có kich_ban.docx, PPT không có Ghi chú: phụ đề sẽ lấy từ máy nghe, phải đọc lại')
    S=K['slide'] if K else [{}]*n;nn=sum(1 for s in S if s.get('ngoai_ppt'))
    if K and len(S)-nn!=n:THIEU.append(f'số slide: PPT có {n}, kế hoạch có {len(S)-nn}'+(f' (không tính {nn} slide ghi "ngoai_ppt")' if nn else '')+'. Số slide phải theo PPT')
    if K:
        CAN=hinh_can.ds_can(V,K);VE=[x for x in CAN if x['da_ve']]
        if VE:
            import ve_hinh,nhap;cho=[x['ten'] for x in VE if not (ve_hinh.tt(V,hinh_can.goc(hinh_can.tim_anh(V,x['ten']))) or {}).get('duyet')];dung_={f for s in S for f,_,_ in hinh_can.moi_anh(s)}
            NHAC.append(f'{len(VE)} hình vẽ bằng code'+(f', {len(cho)} hình CHƯA CÓ NGƯỜI DUYỆT: {", ".join(cho)}. Mở hinh_ve/_DUYET.html cho người có chuyên môn xem' if cho else ', đều đã có người duyệt'))
            du=nhap.ten_anh(V+'/hinh_anh',len(S))[0] if os.path.isdir(V+'/hinh_anh') else {}
            for x in VE:
                g=[f for f in du.get(x['slide'],[]) if f not in dung_]
                if g:NHAC.append(f'slide {x["slide"]}: thiết kế đã gửi {", ".join(g)} nhưng bài đang dùng hình vẽ {x["ten"]}. Ảnh thiết kế được ưu tiên: đổi tên ảnh trong kế hoạch')
        for i,s in enumerate(S,1):
            A=[s]+(s.get('khoi') or [])+(s.get('lop') or []);thieu=[f for b in A for f in(b.get('anh') if isinstance(b.get('anh'),list) else [b['anh']] if b.get('anh') else []) if not hinh_can.tim_anh(V,f)]
            for f in {f for b in A for f in(b.get('anh') if isinstance(b.get('anh'),list) else [b['anh']] if b.get('anh') else [])}-set(thieu):
                e=soi_anh(hinh_can.tim_anh(V,f))
                if e:THIEU.append(f'slide {i}: ảnh {f} {e}')
            for f in thieu:THIEU.append(f'slide {i}: thiếu ảnh {hinh_can.ten_xin(V,f)}'+(' (PPT có chỗ đặt ảnh nhưng thiết kế chưa gửi)' if f.startswith('THIEU_') else '')+(lambda x:f' | {hinh_can.TEN[x["loai"]]}: {x["vi"]}' if x and m[:2] in hinh_can.MON_VE else '')(next((x for x in CAN if x['slide']==i and x['ten']==f),None)))
        for f,vi in hinh_can.ghep(V)[1]:NHAC.append(f'ảnh {f} chưa đưa vào bài: {vi}')
        for d in ke_hoach.soat_loi(K,V):
            if 'THIẾU ẢNH' not in d and 'chưa có template' not in d:THIEU.append(d)
    if K and K.get('giong') is False:NHAC.append('kế hoạch ghi "giong": false: bài không có giọng đọc')
    else:
        khai={i:[s['giong']] if isinstance(s['giong'],str) else s['giong'] for i,s in enumerate(S,1) if s.get('giong')} if K else {}
        if giong.thu_muc(V) is None:THIEU.append('giọng đọc: chưa có thư mục giong/ (Slide1.mp3, Slide2.mp3,...). Bài cố ý không có giọng thì ghi "giong": false ở đầu ke_hoach.json')
        else:
            F,thua=giong.tim(V,len(S),khai,ke_hoach.vi_tri(K) if K else None);so={v:k for k,v in enumerate(ke_hoach.vi_tri(K),1)} if K else {}
            for i,s in enumerate(S,1):
                if not F.get(i) and s.get('giong') is not False:(NHAC if s.get('kieu') in('trac_nghiem','dien','chon','keo_tha','phan_loai','dung_sai') else THIEU).append(f'slide {i}: chưa có giọng đọc'+('' if s.get('kieu') in('trac_nghiem','dien','chon','keo_tha','phan_loai','dung_sai') else f'. Cần file Slide{so.get(i,i)}.mp3, hoặc ghi "giong": false cho slide này'))
            if thua:NHAC.append('file giọng không thuộc slide nào: '+', '.join(os.path.basename(f) for f in thua[:12])+('...' if len(thua)>12 else ''))
    return THIEU,NHAC
if __name__=='__main__':
    V=sys.argv[1].rstrip('/');a=sys.argv[2];K=ke_hoach.doc_ke_hoach(a) if a.endswith('.json') else None;T,N=kiem(V,K,None if K else a)
    for x in N:print('  LƯU Ý  '+x)
    if T:
        print(f'  THIẾU HOẶC SAI {len(T)} chỗ:');print('\n'.join('    - '+x for x in T))
        if os.environ.get('NHAP')=='1':print('  NHAP=1: vẫn dựng BẢN NHÁP, không dùng để nộp.')
        else:sys.exit('DỪNG: bổ sung các mục trên rồi chạy lại. Thiếu ảnh, giọng mà muốn dựng nháp trước thì thêm NHAP=1 trước lệnh.')
    else:print('  Đủ PPT, template, ảnh và giọng.')
