"""So .story vừa dựng với template: nền, bố cục mẫu và bảng màu phải giữ nguyên.
Dùng: python3 kiem_template.py <bai.story> <template.story>. Thoát 1 nếu template bị đổi thiết kế."""
import sys,re,zipfile
def so(a,b):
    A,B=zipfile.ZipFile(a),zipfile.ZipFile(b);co=set(A.namelist());L=[];n={'slideMasters':0,'slideLayouts':0}
    for f in (f for f in B.namelist() if f[-1]!='/'):
        m=re.match(r'story/(slideMasters|slideLayouts)/',f)
        if not m:continue
        if f.endswith('.xml'):n[m[1]]+=1
        if f not in co:L.append(f'thiếu {f}')
        elif A.read(f)!=B.read(f):L.append(f'bị sửa {f}')
    for the in('clrScheme','fontScheme','clrLst','fontLst'):
        q=[sorted(re.findall(rf'<{the}\b.*?</{the}>',z.read('story/theme/theme.xml').decode('utf-8-sig'),re.S)) for z in(A,B)]
        if q[0]!=q[1]:L.append(f'bảng {"màu" if "clr" in the else "font"} của template bị đổi ({the})')
    bo=''.join(B.read(f).decode('utf-8-sig') for f in B.namelist() if re.match(r'story/(slideMasters|slideLayouts|slides)/[^/]+\.xml$',f) or f=='story/story.xml')
    for f in sorted(co):
        if re.match(r'story/slides/[^/]+\.xml$',f):
            g=re.search(r'\blayoutG="([0-9a-f-]{36})"',A.read(f).decode('utf-8-sig')[:4000])
            if g and g[1] not in bo:L.append(f'{f} dùng bố cục không có trong template')
    return L,n
if __name__=='__main__':
    L,n=so(*sys.argv[1:3])
    if L:print('\n'.join('  '+x for x in L[:20]));sys.exit(f'DỪNG: thiết kế của template bị đổi {len(L)} chỗ')
    print(f'TEMPLATE GIỮ NGUYÊN: {n["slideMasters"]} nền, {n["slideLayouts"]} bố cục mẫu, bảng màu và font')
