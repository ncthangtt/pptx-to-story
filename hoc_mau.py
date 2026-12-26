"""Học 'ngữ pháp' XML từ các file .story do Storyline thật ghi ra. Dùng: hoc_mau.py ra.json thu_muc_story_da_giai_nen..."""
import sys,glob,json,re
from lxml import etree
def loai(f):
    b=f.split('/')[-1]
    for k in('slideLayout','slideMaster','slide'):
        if b.startswith(k):return k
    return b
def files(R):
    return glob.glob(R+'/story/slides/*.xml')+[R+'/story/story.xml',R+'/story/theme/theme.xml',R+'/docProps/summary.xml']+glob.glob(R+'/story/slideLayouts/*.xml')+glob.glob(R+'/story/slideMasters/*.xml')
def di(r):
    for e in r.iter():
        if not isinstance(e.tag,str):continue
        p=e.getparent();yield (p.tag if p is not None else '')+'>'+e.tag,e
TU_DO={'name','typeName','fontNm','displayName','originalText','thumbnail','text','note','val','strVal1','varVal1','js','email','open','path','title','desc','label','url','propPath'}
def gon(a,s):
    """chỉ giữ giá trị kiểu liệt kê. Chữ tự do, tên, đường dẫn, mã GUID, ngày giờ của file mẫu không được ghi vào mau.json"""
    if s is None or a in TU_DO:return None
    s=[v for v in s if not re.search(r'[0-9a-f]{8}-[0-9a-f]{4}-|^\d{4}-\d\d-\d\dT',v)]
    return None if any(re.search(r'[^\x00-\x7f]|https?:|\\|\s',v) or len(v)>40 for v in s) else s
if __name__=='__main__':
    G={}
    for R in sys.argv[2:]:
        for f in files(R):
            for k,e in di(etree.parse(f).getroot()):
                g=G.setdefault(k,dict(n=0,at={},must=None,ch={},before=set(),val={}))
                g['n']+=1;a=set(e.attrib);g['must']=a if g['must'] is None else g['must']&a
                for x,v in e.attrib.items():
                    s=g['val'].setdefault(x,set())
                    if len(s)<=40:s.add(v)
                c=[x.tag for x in e if isinstance(x.tag,str)]
                cs=set(c);g['chm']=cs if 'chm' not in g else g['chm']&cs
                for i,x in enumerate(c):
                    for y in c[i+1:]:
                        g['before'].add((x,y))
                for x in c:g['ch'][x]=1
    O={}
    for k,g in G.items():
        O[k]=dict(n=g['n'],must=sorted(g['must']),at={x:gon(x,sorted(v) if len(v)<=40 else None) for x,v in g['val'].items()},ch=sorted(g['ch']),chm=sorted(g['chm']),before=sorted(map(list,g['before'])))
    json.dump(O,open(sys.argv[1],'w'));print(len(O),'loại thẻ')
