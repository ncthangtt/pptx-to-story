"""Phần việc của thiết kế: biết cần ảnh nào, vẽ hình bằng code, gom ảnh giao cho học liệu. Không cần template, không dựng .story.
  python3 thiet_ke.py xem <đầu vào> [mã bài]      đọc PPT, kịch bản rồi in từng ảnh cần làm; ghi <mã>_CAN_THIET_KE.docx vào thư mục đầu vào
  python3 thiet_ke.py giao <đầu vào> <thư mục ra>   gom ảnh đã xong, đặt tên theo số slide, kèm bảng nguồn ảnh
Vẽ và duyệt hình: ve_hinh.py (VE_HINH.md). Hình chưa có NGƯỜI duyệt thì không giao."""
import sys,os,glob,json,shutil,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import hinh_can,kem_chu,ve_hinh
HERE=os.path.dirname(os.path.abspath(__file__));doc=lambda V:json.load(open(os.path.join(V,'ke_hoach.json'),encoding='utf-8-sig'))
def xem(V,ma=None):
    if not os.path.exists(V+'/ppt.pptx'):sys.exit(f'DỪNG: không có {V}/ppt.pptx. Chép file PowerPoint vào đó, đặt tên ppt.pptx')
    if not os.path.exists(V+'/ke_hoach.json'):
        if not ma:sys.exit('DỪNG: lần đầu phải ghi mã bài, ví dụ VL10B09')
        r=subprocess.run([sys.executable,HERE+'/nhap.py',V,ma.upper()],capture_output=True,text=True)
        if r.returncode:sys.exit(r.stdout+r.stderr)
    import can_thiet_ke,nhan_xet
    nhan_xet.bao(V);K=doc(V);L=hinh_can.ds_can(V,K);print(hinh_can.in_ds(L) if L else 'PPT không còn chỗ nào thiếu ảnh.');os.makedirs(V+'/hinh_ve',exist_ok=True);print();can_thiet_ke.main(V,f'{V}/{K["ma"]}_CAN_THIET_KE.docx');return 0
def giao(V,R):
    if os.path.realpath(R)==os.path.realpath(V):sys.exit('DỪNG: thư mục ra phải khác thư mục đầu vào')
    K=doc(V) if os.path.exists(V+'/ke_hoach.json') else None;D=os.path.join(R,'hinh_anh');A=os.path.join(V,'hinh_anh');os.makedirs(D,exist_ok=True);giu=[];cho=[]
    co=[f for f in sorted(os.listdir(A)) if f.lower().endswith(hinh_can.DUOI) and not f.startswith('ppt_')] if os.path.isdir(A) else []
    for f in co:shutil.copy2(os.path.join(A,f),os.path.join(D,f));giu.append(f)
    if os.path.exists(V+'/nguon_anh_goc.csv'):shutil.copy2(V+'/nguon_anh_goc.csv',R)
    khoa={hinh_can._khoa(f) for f in co};T={hinh_can.goc(k):hinh_can.goc(v) for k,v in hinh_can.ten_gui(K).items()} if K else {}
    for p in sorted(glob.glob(os.path.join(V,'hinh_ve','ra','*.json'))):
        t=hinh_can.goc(p);png=p[:-5]+'.png';net=p[:-5]+'.net.png';q=ve_hinh.tt(V,t);ten=T.get(t,t)
        if not os.path.exists(os.path.join(V,'hinh_ve',t+'.json')) or not q:continue
        if hinh_can._khoa(ten+'.x') in khoa:print(f'  {ten}: đã có ảnh trong hinh_anh/, không lấy hình vẽ');continue
        if q.get('loi') or not q['duyet'] or not os.path.exists(png) or not os.path.exists(net):cho.append((ten,'còn lỗi: '+q['loi'][0] if q.get('loi') else 'chưa có người duyệt'));[os.remove(x) for x in[os.path.join(D,ten+'.png')] if os.path.exists(x)];continue
        kem_chu.ghi(png,net,dict(rong=q['rong'],chu=q['chu'],nhan=q['nhan'],can_cu=q['can_cu'],duyet=q['duyet']),os.path.join(D,ten+'.png'));hinh_can.ghi_nguon(R,ten+'.png',ve_hinh.ghi_chu(V,png));giu.append(ten+'.png')
    print(f'Đã gom {len(giu)} ảnh vào {D}'+(': '+', '.join(giu) if giu else ''))
    if cho:print(f'CHƯA GIAO {len(cho)} hình vẽ:');[print(f'  {t}: {v}') for t,v in cho]
    if K:
        X={}
        for x in hinh_can.ds_can(V,K):
            if not x['tam'] and not x['da_ve']:X[x['gui']]=x
        if X:print(f'PPT còn {len(X)} chỗ chưa có ảnh: '+', '.join(hinh_can.goc(t) for t in X))
        le=[f for f in giu if hinh_can._khoa(f) not in {hinh_can._khoa(t+'.x') for t in T.values()}]
        if le:print('PPT không có sẵn chỗ mang tên này: '+', '.join(le)+'. Ảnh đúng số slide mà slide đó còn chỗ trống thì học liệu vẫn nhận được; không thì báo học liệu ảnh nằm ở đâu trên slide')
    la=[f for f in os.listdir(D) if f.lower().endswith(hinh_can.DUOI) and f not in giu]
    if la:print('  Trong thư mục ra còn ảnh của lần giao trước: '+', '.join(sorted(la))+'. Xem lại, không dùng nữa thì xoá')
    print('Nén cả thư mục thành zip hoặc gửi dạng tệp, đừng gửi dạng ảnh qua Zalo: ảnh bị nén và chữ trong hình không sửa được nữa.');return 1 if cho else 0
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a) in(2,3) and a[0]=='xem':sys.exit(xem(a[1].rstrip('/'),*a[2:]))
    if len(a)==3 and a[0]=='giao':sys.exit(giao(a[1].rstrip('/'),a[2].rstrip('/')))
    sys.exit(__doc__)
