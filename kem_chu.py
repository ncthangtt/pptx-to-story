"""Hình vẽ bằng code khi giao đi vẫn là một file PNG bình thường, mở đâu cũng thấy đủ chữ. Trong file có cất thêm bản chỉ có nét và danh sách chữ,
nhờ đó khi gắn vào .story chữ vẫn là chữ thật, sửa được trong Storyline. Ảnh đã bị sửa hoặc nén lại (gửi dạng ảnh qua Zalo) thì phần cất thêm bị bỏ qua, dùng như ảnh thường."""
import io,json,zlib,struct,base64,hashlib
from PIL import Image
DAU=b'\x89PNG\r\n\x1a\n';KHOI=b'stSC'           # khối phụ, riêng, không chép theo khi phần mềm khác sửa ảnh
_ma=lambda im:hashlib.sha256(repr(im.size).encode()+im.convert('RGBA').tobytes()).hexdigest()[:24]
def _khoi(b):
    i=8
    while i+12<=len(b):
        n=struct.unpack('>I',b[i:i+4])[0];yield b[i+4:i+8],b[i+8:i+8+n],i,i+12+n
        i+=12+n
def ghi(png,net,q,ra):
    """png: ảnh đủ chữ, net: ảnh chỉ có nét (cùng cỡ), q: dict có rong, chu, nhan, can_cu, duyet"""
    b=open(png,'rb').read();d=zlib.compress(json.dumps(dict(q,phien=1,ma=_ma(Image.open(png)),net=base64.b64encode(open(net,'rb').read()).decode()),ensure_ascii=False).encode(),9);cuoi=next(a for t,_,a,_ in _khoi(b) if t==b'IEND')
    open(ra,'wb').write(b[:cuoi]+struct.pack('>I',len(d))+KHOI+d+struct.pack('>I',zlib.crc32(KHOI+d))+b[cuoi:])
def doc(p):
    """(ảnh chỉ có nét, dict) hoặc None"""
    try:
        with open(p,'rb') as f:
            if f.read(8)!=DAU:return None
        b=open(p,'rb').read();d=next((d for t,d,_,_ in _khoi(b) if t==KHOI),None)
        if d is None:return None
        q=json.loads(zlib.decompress(d))
        if q.get('phien')!=1 or q['ma']!=_ma(Image.open(p)):return None
        im=Image.open(io.BytesIO(base64.b64decode(q.pop('net'))));im.load();return im.convert('RGBA'),q
    except (OSError,ValueError,KeyError,struct.error,zlib.error):return None
