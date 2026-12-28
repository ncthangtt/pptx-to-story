"""Phần dùng chung của lam.py, sua.py, cai_dat_win.py: tìm công cụ có trên máy, gọi các script của kho, xuất SCORM, chụp ảnh, soát lỗi.
Chạy thẳng được trên Windows và Linux."""
import os,sys,re,glob,json,shutil,subprocess,zipfile,hashlib,tempfile,atexit
WIN=os.name=='nt'
def xuoi(p):return os.path.abspath(p).replace(os.sep,'/')         # đường dẫn đầy đủ, luôn dùng dấu / để mọi script hiểu như nhau
C=xuoi(os.path.dirname(os.path.abspath(__file__)));KHO=xuoi(os.path.expanduser('~/.cache/pptx-to-story'));DAU_SUA='ĐÃ SỬA SAU KHI DỰNG'
class Dung(Exception):pass
def dung_utf8():
    """Python trên Windows mặc định đọc ghi bằng bảng mã cũ, hỏng chữ tiếng Việt: chạy lại chính lệnh này ở chế độ UTF-8"""
    if WIN and not sys.flags.utf8_mode:sys.exit(subprocess.call([sys.executable,'-X','utf8',*sys.argv]))
def trinh_duyet():
    """Chrome hoặc Edge có sẵn. Không thấy thì để trống: Playwright dùng bản nó tự tải"""
    if WIN:
        goc=[os.environ.get(k) for k in('ProgramFiles(x86)','ProgramFiles','LOCALAPPDATA')]
        L=[os.path.join(g,x) for x in(r'Microsoft\Edge\Application\msedge.exe',r'Google\Chrome\Application\chrome.exe') for g in goc if g]
    else:L=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux64/chrome'))
    return next((x for x in L if os.path.isfile(x)),'')
def moi_truong():
    """đặt PATH và các biến mà script con cần. Gọi nhiều lần cũng được"""
    E=os.environ;E['PYTHONDONTWRITEBYTECODE']='1';E['PYTHONUTF8']='1';E.setdefault('NHAP','0')
    for d in([KHO+'/node',KHO+'/bin'] if WIN else [KHO+'/node/bin']):
        d=os.path.normpath(d)
        if os.path.isdir(d) and d not in E.get('PATH','').split(os.pathsep):E['PATH']=d+os.pathsep+E.get('PATH','')
    if not E.get('PLAYWRIGHT'):E['PLAYWRIGHT']=next((d for d in('/opt/node-tools/node_modules/playwright',KHO+'/node_modules/playwright',C+'/node_modules/playwright') if os.path.isdir(d)),'playwright')
    if not E.get('CHROME'):E['CHROME']=trinh_duyet()
def chay(*L,luu=None,im=False,loi=True):
    """chạy một script của kho (.py, .js), in ra tới đâu thấy tới đó. luu: ghi thêm vào file. im: không in ra màn hình. Hỏng thì ném Dung, loi=False thì trả về mã. Trả về (mã, chữ in ra)"""
    a=str(L[0]);dau=[sys.executable] if a.endswith('.py') else ['node'] if a.endswith('.js') else []
    if dau and not os.path.isabs(a):a=C+'/'+a
    sys.stdout.flush();o=[]
    p=subprocess.Popen(dau+[a]+[str(x) for x in L[1:]],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    for x in p.stdout:
        o.append(x)
        if not im:print(x,end='',flush=True)
    p.wait();chu=''.join(o)
    if luu:ghi(luu,chu)
    if p.returncode and loi:
        if im:print(chu,end='')
        raise Dung(f'{os.path.basename(a)} dừng với mã {p.returncode}')
    return p.returncode,chu
def ghi(f,chu):
    with open(f,'w',encoding='utf-8',newline='\n') as t:t.write(chu)
def doc(f):
    with open(f,encoding='utf-8-sig',errors='replace') as t:return t.read()
def sha(f):
    with open(f,'rb') as t:return hashlib.sha256(t.read()).hexdigest()
def tam():
    d=tempfile.mkdtemp(prefix='pptx_to_story_');atexit.register(shutil.rmtree,d,True);return xuoi(d)
def mon_cua(ma):
    """mã môn đã khai trong mon.json, '' nếu chưa khai"""
    from dung import tim_mon
    return tim_mon(ma[:2],ma) or ''
def ngoai_ppt(KH):
    return ' '.join(str(i) for i,s in enumerate(json.loads(doc(KH))['slide'],1) if s.get('ngoai_ppt')) if os.path.isfile(KH) else ''
def kiem_phat_am(V,M,R):
    """nghe các từ tiếng Anh trong giọng của bài. Chỉ báo, không bao giờ chặn việc dựng"""
    if not any(os.path.isdir(f'{V}/{d}') for d in('giong','voice','audio','Giong','Voice','Audio')):return
    print('[Phát âm] Kiểm từ tiếng Anh trong giọng đọc')
    if chay('phat_am.py',V,M,R,loi=False)[0]:print('  CHƯA KIỂM ĐƯỢC PHÁT ÂM, bài vẫn dựng xong. Đọc lí do ở trên rồi chạy riêng phat_am.py')
def kiem_goi(f):
    """mở file bằng thư viện đóng gói của .NET, thứ Storyline dùng"""
    ps=shutil.which('powershell') if WIN else next((x for x in(os.path.expanduser('~/.pwsh/pwsh'),shutil.which('pwsh')) if x and os.path.exists(x)),None)
    if not ps:print('Bỏ qua bước mở gói bằng .NET: máy không có PowerShell');return
    os.environ['DOTNET_SYSTEM_GLOBALIZATION_INVARIANT']='1'
    ma,chu=chay(ps,'-NoProfile',*(['-ExecutionPolicy','Bypass'] if WIN else []),'-File',C+'/kiem_goi.ps1',f,loi=False)
    if ma and re.search(r'^(LOI:|parts=)',chu,re.M):raise Dung('.NET không mở được gói .story')
    if ma:print('Bỏ qua bước mở gói bằng .NET: PowerShell trên máy không chạy được file kiểm')
class Bai:
    """thư mục tạm của một lần chạy"""
    def __init__(s,M):s.T=tam();s.M=M;s.lan=0;s.goi=s.anh=None
    def goi_anh(s,p,im=True):
        """p: đường dẫn không đuôi. Xuất SCORM rồi chụp từng slide vào s.anh"""
        s.lan+=1;s.goi=f'{s.T}/goi{s.lan}';s.anh=f'{s.T}/anh{s.lan}';ra=chay('xuat_scorm.py',p+'.story',p+'_SCORM.zip',im=im)[1]
        with zipfile.ZipFile(p+'_SCORM.zip') as z:z.extractall(s.goi)
        chay('chup.js',s.goi,s.anh,luu=s.T+'/kq.json',im=True);return ra
    def soat(s,f,goc):
        """goc: template hoặc bản trước khi sửa. Hai bộ kiểm độc lập, bộ nào báo lỗi mới cũng dừng"""
        if 'KHÔNG LỖI' not in chay('kiem_story.py',f,C+'/mau.json',goc,loi=False)[1]:raise Dung('bộ kiểm cấu trúc thấy lỗi')
        kiem_goi(f);chay('kiem_template.py',f,goc)
        ma,chu=chay('bo_sua/scripts/kiem_tra_story.py',f,'--goc',goc,im=True,loi=False)
        if ma:print(chu,end='');raise Dung('bộ soát thứ hai thấy lỗi')
        for x in chu.splitlines():
            if re.search(r'^(CẢNH BÁO|LỖI CŨ)|LỖI, ',x) and 'chưa cài font' not in x:print(x)
    def doi_chieu(s,p):
        if not re.search('^KHỚP',chay('xuat_scorm.py','--doi-chieu',p+'.story',p+'_SCORM.zip')[1],re.M):raise Dung('gói SCORM không khớp file .story')
        q=json.loads(doc(s.T+'/kq.json').strip().splitlines()[-1]);st=q['scorm'].get('cmi.core.lesson_status');print('Đi hết',len(q['di']),'slide, trạng thái SCORM:',st)
        for i,d,t in q['tran']:
            if d>8:print(f'  CẦN XEM slide {i}: chữ tràn {d}px: {t}')
        if q['loi'] or st!='completed':raise Dung(f"lỗi khi chạy thử SCORM: {q['loi']} {st}")
    def chep(s,R):
        """chép kết quả sang thư mục kết quả, thay ảnh xem trước cũ"""
        X=R+'/xem_truoc';os.makedirs(X,exist_ok=True)
        for mau in('[0-9]*.png','lop_*.png'):
            for f in glob.glob(glob.escape(X)+'/'+mau):os.remove(f)
            for f in glob.glob(glob.escape(s.anh)+'/'+mau):shutil.copy(f,X)
        for f in(s.M+'.story',s.M+'_SCORM.zip'):chep(s.T+'/'+f,R+'/'+f)
        chep(s.goi+'/bao_cao_chuyen_doi.txt',f'{R}/{s.M}_BAO_CAO.txt')
def chep(a,b):
    try:shutil.copyfile(a,b)
    except PermissionError:raise Dung(f'không ghi được {b}. File đang mở trong Storyline hoặc chương trình khác, đóng lại rồi chạy lại lệnh này')
def chinh(f):
    """chạy hàm chính, gặp Dung thì in lí do và thoát mã 1"""
    dung_utf8();moi_truong()
    try:f(sys.argv[1:])
    except Dung as e:print(f'DỪNG: {e}',flush=True);sys.exit(1)
