"""Cài những gì công cụ cần trên Windows, tất cả nằm trong thư mục người dùng, không cần quyền quản trị. win.ps1 gọi file này bằng Python riêng của công cụ.
Chạy lại nhiều lần cũng được, thứ gì có rồi thì bỏ qua."""
import sys,os,shutil,tarfile,zipfile,importlib.util,urllib.request
from chung import *
NODE='https://nodejs.org/dist/latest-v22.x/';NGHE='sherpa-onnx-zipformer-vi-int8-2025-04-20'
def tai(url,f=None):
    for lan in range(3):
        try:
            with urllib.request.urlopen(url,timeout=60) as r:
                if not f:return r.read().decode()
                with open(f,'wb') as t:shutil.copyfileobj(r,t)
                return f
        except OSError as e:loi=e
    raise Dung(f'không tải được {url} ({loi}). Kiểm tra mạng, tường lửa của cơ quan có chặn trang này không, rồi chạy lại')
def dat(tu,den):
    """đưa thư mục vừa giải nén vào chỗ dùng"""
    shutil.rmtree(den,ignore_errors=True);os.makedirs(os.path.dirname(den),exist_ok=True);shutil.move(tu,den)
def main(A):
    T=tam();os.makedirs(KHO+'/bin',exist_ok=True)
    print('[1/5] Thư viện Python')
    if chay(sys.executable,'-m','pip','install','-q','--disable-pip-version-check','--no-warn-script-location','-r',C+'/requirements.txt','imageio-ffmpeg','msvc-runtime',loi=False)[0]:raise Dung('chưa cài được thư viện Python, xem lỗi ở trên')
    print('[2/5] ffmpeg');ff=KHO+'/bin/ffmpeg.exe'
    if not os.path.isfile(ff):
        q=importlib.util.find_spec('imageio_ffmpeg').submodule_search_locations[0]+'/binaries';shutil.copyfile(q+'/'+next(x for x in os.listdir(q) if x.endswith('.exe')),ff)
    print('[3/5] Node')
    if not os.path.isfile(KHO+'/node/node.exe'):
        ma,ten=next(x.split() for x in tai(NODE+'SHASUMS256.txt').splitlines() if x.endswith('win-x64.zip'));f=tai(NODE+ten,T+'/node.zip')
        if sha(f)!=ma:raise Dung('file Node tải về bị hỏng, chạy lại')
        with zipfile.ZipFile(f) as z:z.extractall(T)
        dat(T+'/'+ten[:-4],KHO+'/node')
    moi_truong()
    print('[4/5] Trình duyệt để chạy thử SCORM')
    if not os.path.isdir(KHO+'/node_modules/playwright'):chay('node',KHO+'/node/node_modules/npm/bin/npm-cli.js','install','--prefix',KHO,'--no-save','--no-audit','--no-fund','--silent','playwright')
    os.environ['PLAYWRIGHT']=KHO+'/node_modules/playwright'
    if os.environ['CHROME']:print('Dùng',os.environ['CHROME'])
    else:chay('node',KHO+'/node_modules/playwright/cli.js','install','chromium')
    print('[5/5] Mô hình nghe tiếng Việt (60 MB)')
    if not os.path.isfile(KHO+'/nghe-tieng-viet/tokens.txt'):
        f=tai(f'https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{NGHE}.tar.bz2',T+'/a.tar.bz2')
        with tarfile.open(f) as z:z.extractall(T,filter='data')
        dat(T+'/'+NGHE,KHO+'/nghe-tieng-viet')
    for x in(['-c','import lxml,PIL,pptx,docx,openpyxl,fontTools,numpy,sherpa_onnx'],):chay(sys.executable,*x)
    chay('ffmpeg','-version',im=True);chay('node','-e','require(process.env.PLAYWRIGHT).chromium.launch({executablePath:process.env.CHROME||undefined}).then(b=>b.close())')
    print('Cài xong.')
if __name__=='__main__':chinh(main)
