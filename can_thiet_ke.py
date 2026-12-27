"""Danh sách ảnh và giọng còn thiếu, viết sẵn để gửi thiết kế.
Dùng: python3 can_thiet_ke.py <thư mục đầu vào> [file ghi ra]      thiếu thì mã thoát 0, đã đủ thì mã thoát 5"""
import os,re,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import hinh_can,giong
CAU_HOI=('trac_nghiem','dien','chon','keo_tha','phan_loai','dung_sai')
LOAI={'that':'cần ảnh thật','ve':'sơ đồ, đồ thị: vẽ được bằng code nếu bạn đồng ý, không thì thiết kế làm','hoi':'chưa rõ cần ảnh thật hay hình vẽ, hỏi người viết nội dung'}
def main(V,ra=None):
    V=V.rstrip('/');p=V+'/ke_hoach.json'
    if not os.path.exists(p):print('Chưa có ke_hoach.json nên chưa lập được danh sách.');return 5
    import ke_hoach
    K=json.load(open(p,encoding='utf-8-sig'));S=K['slide'];o=[];A={}
    for x in hinh_can.ds_can(V,K):
        if not x['da_ve']:A.setdefault((x['slide'],x['ten']),x)
    if A:
        o+=[f'ẢNH CÒN THIẾU: {len(A)} ảnh','Đặt đúng tên file dưới đây (đuôi .png hay .jpg đều được), rộng từ 1200 điểm trở lên, để vào thư mục hinh_anh.','']
        truoc=''
        for (i,f),x in A.items():
            o.append(f'- {os.path.splitext(hinh_can.ten_xin(f))[0]}  (slide {i}: {x["tieu_de"]})');o.append('    Loại: '+(LOAI[x['loai']] if x['loai']!='that' or 'phần vẽ hình chỉ dùng' not in x['vi'] else 'ảnh hoặc hình minh hoạ do thiết kế làm'))
            if x['mo_ta']:o.append('    Nội dung: '+x['mo_ta'].replace('\n',' ')[:500])
            if x['kich_ban']:o.append('    Kịch bản ghi: '+('như ảnh trên' if x['kich_ban']==truoc else x['kich_ban'].replace('\n',' ')[:700]))
            truoc=x['kich_ban']
            if not x['mo_ta'] and not x['kich_ban']:o.append('    Nội dung: PPT và kịch bản không ghi, xem trang tương ứng trên PPT')
        o.append('')
    if K.get('giong') is not False:
        vt=ke_hoach.vi_tri(K);so={v:k for k,v in enumerate(vt,1)};khai={i:1 for i,s in enumerate(S,1) if s.get('giong')};F,_=giong.tim(V,len(S),None,vt)
        try:KB=giong.doc_kich_ban(V)
        except Exception:KB={}
        T=[(i,s) for i,s in enumerate(S,1) if i not in F and i not in khai and s.get('giong') is not False and i in so]
        if T:
            o+=[f'GIỌNG CÒN THIẾU: {len(T)} slide','Mỗi slide một file MP3, đặt đúng tên dưới đây, để vào thư mục giong. Lời trong kịch bản phải chốt xong rồi mới thu.','']
            for i,s in T:
                l=s.get('loi_thoai') or KB.get(so[i]) or '';l='\n'.join(l) if isinstance(l,list) else l
                o.append(f'- Slide{so[i]}.mp3  (slide {i}: {s.get("tieu_de") or s.get("ten") or K["ten"]})'+(' slide câu hỏi, không có giọng cũng được' if s.get('kieu') in CAU_HOI else ''));o.append('    Lời: '+(re.sub(r'\s*\n\s*',' ',l) if l else 'CHƯA CÓ LỜI trong kịch bản'))
    if not o:
        print('Đã đủ ảnh và giọng, không cần xin thiết kế gì thêm.')
        if ra and os.path.exists(ra):os.remove(ra)
        return 5
    x=f'{K["ma"]} {K["ten"]}: ảnh và giọng cần thiết kế gửi\n\n'+'\n'.join(o).rstrip()+'\n'
    if ra:open(ra,'w',encoding='utf-8').write(x)
    print(x if not ra else f'Còn thiếu {len(A)} ảnh, {sum(1 for l in o if ".mp3  (" in l)} giọng. Danh sách gửi thiết kế: {ra}');return 0
if __name__=='__main__':
    if len(sys.argv)<2:sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:3]))
