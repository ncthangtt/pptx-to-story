"""sua.sh <bai.story> <thư mục kết quả> <viec.json> [ppt.pptx]     sửa theo danh sách việc
sua.sh <bai.story> <thư mục kết quả> --khop [viec.json]         dời chữ, hình cho khớp giọng đọc (viec.json làm trước nếu có)
sua.sh <bai.story> <thư mục kết quả> --bo-sung <thư mục đầu vào>  đưa ảnh, giọng mới vào file .story đang có, giữ chỗ người dùng đã sửa tay
Sửa xong thì soát bằng hai bộ kiểm, xuất lại SCORM từ chính file .story mới và chụp ảnh từng slide.
Bản cũ trong thư mục kết quả được giữ ở _sao_luu. Có bước hỏng thì dừng, không đụng tới bản cũ."""
import os,sys,re,shutil,datetime
from chung import *
def main(A):
    if len(A)<3 or A[2]=='--bo-sung' and len(A)<4:print(__doc__);sys.exit(2)
    GOC=xuoi(os.path.realpath(A[0]));R=xuoi(A[1]);M=os.path.basename(GOC)[:-6]
    if not GOC.endswith('.story') or not os.path.isfile(GOC):raise Dung(f'không có file {GOC}')
    os.makedirs(R,exist_ok=True);them=xuoi(A[3]) if len(A)>3 else '';KHOP=A[2]=='--khop';BS=them if A[2]=='--bo-sung' else ''
    VIEC='' if BS else them if KHOP else xuoi(A[2]);PPT='' if KHOP else BS+'/ppt.pptx' if BS else them
    if BS and not os.path.isfile(PPT):PPT=''
    for f in(VIEC,PPT,BS):
        if f and not os.path.exists(f):raise Dung(f'không có {f}')
    s=Bai(M);T=s.T;MOI=GOC;SUA=BSU=KH_=''
    MOC=os.path.dirname(GOC)+f'/{M}_MOC.json';MOC=MOC if os.path.isfile(MOC) else f'{R}/{M}_MOC.json'
    for d in'abc':os.mkdir(f'{T}/{d}')
    if BS:
        print(f'[1] Đưa ảnh và giọng mới vào {M}.story');ma,BSU=chay('bo_sung.py',GOC,BS,MOC,f'{T}/c/{M}.story',f'{T}/{M}_MOC.json',loi=False)
        if ma==5:return
        if ma:raise Dung('bản cũ còn nguyên')
        MOI=f'{T}/c/{M}.story'
    if VIEC:
        print(f'[1] Sửa theo {os.path.basename(VIEC)}');nut=['--nut'] if re.search(r'"(xoa_slide|nhan_ban)"',doc(VIEC)) else []      # thêm, bớt slide thì phải nối lại nút
        ma,SUA=chay('bo_sua/scripts/sua_story.py',GOC,'--viec',VIEC,'--ra',f'{T}/a/{M}.story','--xem',T+'/xem',*nut,im=True,loi=False)
        if ma:print(SUA,end='');raise Dung('sửa không được, bản cũ còn nguyên')
        SUA=re.split(r'^Ảnh xem trước',SUA,maxsplit=1,flags=re.M)[0];print(SUA,end='')
        if not os.path.isfile(f'{T}/a/{M}.story'):print('Không có gì thay đổi.');return
        MOI=f'{T}/a/{M}.story'
    if KHOP:
        print('[2] So lúc chữ hiện với giọng đọc');KH_=chay('bo_sua/scripts/khop_loi.py',MOI,'--chi-loi','--sua',f'{T}/b/{M}.story',loi=False)[1]
        if re.search('^Traceback',KH_,re.M):raise Dung('khớp giọng không chạy được, bản cũ còn nguyên')
        if os.path.isfile(f'{T}/b/{M}.story'):MOI=f'{T}/b/{M}.story'
        elif MOI==GOC:print('Không dời mốc nào, bản cũ giữ nguyên.');return
    shutil.copyfile(MOI,f'{T}/{M}.story')
    print('[3] Soát .story bằng hai bộ kiểm');s.soat(f'{T}/{M}.story',GOC)
    if PPT:
        MON=mon_cua(M)
        if MON:chay('kiem_noi_dung.py',f'{T}/{M}.story',PPT,MON,ngoai_ppt(os.path.dirname(PPT)+'/ke_hoach.json'))
        else:print('Không so chữ với PPT: tên file không bắt đầu bằng mã môn và lớp đã khai')
    print('[4] Xuất SCORM từ .story mới, chạy thử');s.goi_anh(f'{T}/{M}');s.doi_chieu(f'{T}/{M}')
    CU_=sha(GOC);gio=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)));SL=f'{R}/_sao_luu/{gio:%Y%m%d-%H%M%S}';BC=f'{R}/{M}_BAO_CAO.txt'
    q=re.search('^'+DAU_SUA+'.*',doc(BC),re.M|re.S) if os.path.isfile(BC) else None;CU=q[0].rstrip('\n') if q else ''      # giữ nhật ký các lần sửa trước
    for f in(M+'.story',M+'_SCORM.zip',M+'_BAO_CAO.txt',M+'_MOC.json'):
        if os.path.isfile(R+'/'+f):os.makedirs(SL,exist_ok=True);shutil.copy2(R+'/'+f,SL)
    s.chep(R)
    if os.path.isfile(f'{T}/{M}_MOC.json'):chep(f'{T}/{M}_MOC.json',f'{R}/{M}_MOC.json')
    elif os.path.isfile(MOC) and MOC!=f'{R}/{M}_MOC.json':chep(MOC,f'{R}/{M}_MOC.json')
    b=doc(BC);k=''.join(x+'\n' for x in KH_.splitlines() if re.search('mốc .* -> |^CHƯA DỜI',x))
    ghi(BC,b+'\n'+(CU+'\n\n' if CU else '')+f'{DAU_SUA}: {gio:%d/%m/%Y %H:%M}\nSửa từ {M}.story có SHA-256 {CU_}\n'+SUA+BSU+k)
    if os.path.isdir(SL):print('Bản cũ:',SL)
    q=re.search('^CHƯA CHUYỂN.*?(?=\n\n|\\Z)',b,re.M|re.S)
    if q and '(không có)' not in q[0]:print('SCORM còn thiếu so với .story:',q[0])
    if BS and chay('can_thiet_ke.py',BS,f'{R}/{M}_CAN_THIET_KE.docx',loi=False)[0]==5 and os.path.isfile(R+'/BAN_NHAP.txt'):
        os.remove(R+'/BAN_NHAP.txt');print('Không còn là bản nháp. Trước khi nộp vẫn phải xem lại các chỗ XEM LẠI ở trên.')
    if BS:kiem_phat_am(BS,M,R)
    if os.path.basename(PPT)=='ppt.pptx':import nhan_xet;nhan_xet.bao(os.path.dirname(PPT) or '.',f'{R}/{M}_NHAN_XET.txt')
    print('XONG:',R)
if __name__=='__main__':chinh(main)
