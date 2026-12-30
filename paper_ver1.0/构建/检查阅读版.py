from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[1]
import pymupdf as pdf
from PIL import Image, ImageDraw
base=root/'构建/tmp'
doc=pdf.open(base/'reading.pdf')
titles=json.loads((base/'titles.json').read_text('utf8'))
print('PDF 总页数',len(doc),'标题数',len(titles))
assert len(doc)==len(titles)
m=doc.metadata
m.update({'title':titles[0]+' 同一观察区域的两种预测与量子判别的样本复杂度','subject':'量子信息理论 · 研究论文 ver 1.0','author':''})
doc.set_metadata(m)
doc.set_toc([[2 if re.match(r'^\d+\.',t) else 1,t,i+1] for i,t in enumerate(titles)])
out=root/'论文.pdf'
doc.save(out,garbage=4,deflate=True)
doc.close()
d=pdf.open(out)
print('书签',len(d.get_toc()),'文件字节',out.stat().st_size)
assert len(d.get_toc())==len(titles)
short=lambda s:''.join(s.split())
links=set()
montage=Image.new('RGB',(4*257,((len(titles)+3)//4)*363),'#d0d8db')
for i,pg in enumerate(d):
    s=pg.get_text()
    if short(titles[i]) not in short(s): print('核标题',i+1,s[:100])
    assert not re.search('EQ[0-9]+QQ|�',s)
    assert f'{i+1:02d}/{len(d):02d}' in short(s),(i+1,s[-130:])
    for link in pg.get_links():
        assert link.get('uri','').startswith('https://'),link
        links.add(link['uri'])
    boxes=[b[:4] for b in pg.get_text('blocks')]
    assert all(0<=x0<x1<=pg.rect.width+1 and 0<=y0<y1<=pg.rect.height+1 for x0,y0,x1,y1 in boxes),i
    pic=pg.get_pixmap(matrix=pdf.Matrix(.42,.42))
    montage.paste(Image.frombytes('RGB',(pic.width,pic.height),pic.samples),((i%4)*257,(i//4)*363))
    if i+1 in (1,2,4,5,7,8,14,16,18,20,22,23,26,27,28,29):
        pg.get_pixmap(matrix=pdf.Matrix(1.18,1.18)).save(base/f'p{i+1}.png')
montage.save(base/'all.png')
print('页标及字框通过。唯一外部文献链接',len(links))
print('\n'.join(sorted(links)))
assert len(links)==14
print('OK')
