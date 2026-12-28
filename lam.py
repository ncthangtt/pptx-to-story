"""lam.sh <mã bài> <thư mục đầu vào> <thư mục kết quả>
Dựng .story từ PPTX + kịch bản + ảnh + giọng đọc + template, xuất SCORM từ chính file .story đó, rồi kiểm tra tất cả.
Nội dung bài lấy theo thứ tự: ke_hoach.json trong thư mục đầu vào; bai/<mã>.py (bài viết tay bằng Python).
Chưa có cả hai thì máy tạo ke_hoach.json nháp từ PPT rồi DỪNG để người xem lại; muốn dựng luôn từ nháp: NHAP=1.
NHAP=1    dựng bản nháp dù thiếu ảnh hoặc giọng (ảnh thiếu thành ô xám). Không dùng để nộp.
Chạy lại khi đã có ảnh, giọng: .story chưa ai sửa thì dựng lại cả bài; đã sửa tay thì chỉ đưa ảnh, giọng mới vào, giữ phần sửa tay.
DE_LEN=1  bỏ bản .story đã sửa tay trong thư mục kết quả."""
import os,sys,re,glob,json,shutil
from chung import *
def main(A):
    if len(A)<3:print(__doc__);sys.exit(2)
    M,V,R=A[0],xuoi(A[1]),xuoi(A[2])
    if not os.path.isdir(V):raise Dung(f'không có thư mục đầu vào {V}')
    os.makedirs(R,exist_ok=True);NHAP=os.environ['NHAP']=='1';ST=f'{R}/{M}.story'
    if os.path.isfile(ST) and os.environ.get('DE_LEN')!='1':
        BC=f'{R}/{M}_BAO_CAO.txt';b=doc(BC) if os.path.isfile(BC) else ''
        if re.search('^'+DAU_SUA,b,re.M) or sha(ST) not in b:
            if os.path.isfile(f'{R}/{M}_MOC.json'):
                print(f'{M}.story đã được sửa sau khi dựng nên không dựng lại, chỉ đưa ảnh và giọng mới vào chính file đó.');import sua;return sua.main([ST,R,'--bo-sung',V])
            raise Dung(f'{ST} đã được sửa sau khi dựng và không còn {M}_MOC.json nên không biết chỗ nào đã sửa. Dựng lại sẽ mất phần sửa đó.\nSửa tiếp thì dùng sua.sh (HUONG_DAN.md). Chắc chắn muốn bỏ phần đã sửa thì thêm DE_LEN=1 trước lệnh.')
    s=Bai(M);T=s.T;KH=V+'/ke_hoach.json';PY=f'{C}/bai/{M}.py';MON=mon_cua(M);THEM='';chay('bai_hoc.py','xem',M,V,loi=False)
    if not os.path.isfile(KH) and not os.path.isfile(PY):
        print('[0/6] Chưa có kế hoạch, tạo bản nháp từ PPT');chay('nhap.py',V,M,*([MON] if MON else []))
        if not NHAP:print(f'\nĐÃ TẠO NHÁP: {KH}\nĐọc phần CẦN XEM LẠI ở trên, sửa file này cho đúng, rồi chạy lại đúng lệnh vừa rồi.');sys.exit(3)
    if os.path.isfile(KH) and any(not os.path.basename(f).startswith('_') for f in glob.glob(glob.escape(V)+'/hinh_ve/*.json')):
        print('[Hình] Vẽ các hình mô tả trong hinh_ve/')
        if chay('ve_hinh.py','ve',V,loi=False)[0]:raise Dung('sửa các hình trên trong hinh_ve/ rồi chạy lại. Cách viết: VE_HINH.md')
    print('[1/6] Kiểm đầu vào');t=None
    if os.path.isfile(KH):
        chay('kiem_dau_vao.py',V,KH);K=json.loads(doc(KH));t=K.get('template');THEM=ngoai_ppt(KH);from dung import tim_mon;MON=tim_mon(K['mon'],K['ma'])
    else:chay('kiem_dau_vao.py',V,MON)
    KHUON=V+'/'+t if t else (sorted(glob.glob(glob.escape(V)+'/T_*.story')) or [''])[0].replace(os.sep,'/')
    if not os.path.isfile(KHUON):raise Dung(f'không có template T_*.story trong {V}')
    def dung(im,*anh):return (chay('ke_hoach.py',KH,f'{T}/{M}.story',V,*anh,im=im) if os.path.isfile(KH) else chay(PY,f'{T}/{M}.story',V,*anh,im=im))[1]+s.goi_anh(f'{T}/{M}',im)
    print('[2/6] Dựng lần 1 để lấy ảnh thu nhỏ');lan1=dung(True)
    print('[3/6] Dựng lần 2, gắn giọng, xuất SCORM từ .story');dung(False,s.anh)
    print('[4/6] Soát .story bằng hai bộ kiểm');s.soat(f'{T}/{M}.story',KHUON)
    print('[5/6] Kiểm font, chính tả, chữ so với PPTX');CHU=chay('kiem_noi_dung.py',f'{T}/{M}.story',V+'/ppt.pptx',MON,THEM)[1]
    print('[6/6] Đối chiếu SCORM với .story và chạy thử');s.doi_chieu(f'{T}/{M}')
    if os.path.isfile(KH):chay('thu_quiz.js',s.goi,KH)
    s.chep(R)
    for x in('_NGUON_ANH.xlsx','_MOC.json'):chep(f'{T}/{M}{x}',f'{R}/{M}{x}')
    for a,b in((V+'/hinh_ve/_DUYET.html','_HINH_VE.html'),(f'{T}/{M}_GIONG.txt','_GIONG.txt')):
        if os.path.isfile(a):chep(a,f'{R}/{M}{b}')
        elif os.path.isfile(f'{R}/{M}{b}'):os.remove(f'{R}/{M}{b}')
    ghi(f'{R}/{M}_KIEM_CHU.txt',CHU+''.join(x+'\n' for x in lan1.splitlines() if 'chưa có chú thích' in x))
    kiem_phat_am(V,M,R)
    if NHAP:x='BẢN NHÁP (NHAP=1): có thể còn thiếu ảnh hoặc giọng, không dùng để nộp.';print(x);ghi(R+'/BAN_NHAP.txt',x+'\n')
    elif os.path.isfile(R+'/BAN_NHAP.txt'):os.remove(R+'/BAN_NHAP.txt')
    if os.path.isfile(KH):chay('can_thiet_ke.py',V,f'{R}/{M}_CAN_THIET_KE.docx',loi=False)
    import nhan_xet;nhan_xet.bao(V,f'{R}/{M}_NHAN_XET.txt')
    print(f'XONG: {R}\nViệc còn lại của người: mở ảnh trong {R}/xem_truoc/ xem từng slide, rồi mở .story bằng Storyline 360 để kiểm và publish.')
if __name__=='__main__':chinh(main)
