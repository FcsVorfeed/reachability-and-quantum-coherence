"""由论文式 (12)、(18) 直接计算。只绘固定参数的局部曲线。"""
from math import log2
from pathlib import Path
a,p=.63,.1
def value(t,joint):
    s=0
    for r,j in ((4,4),(1,2)):
        q=(1-(1-2*p)**j)/2
        w=t+log2(q**(1+t)+(1-q)**(1+t))
        x,y=a**j,(1-a)**j
        s+=r*(log2(1+x*(2**w-1)+y*(2**(-t)-1)) if joint else x*w-y*t)
    return -1e5*s
X=lambda t:72+704*t/.030
Y=lambda v:188-23*v
out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 365"><rect width="1120" height="365" rx="10" fill="#f6f9f9"/>',
'<g font-family="Microsoft YaHei,sans-serif" font-size="20" fill="#264559">']
for v in [-6,-4,-2,0,2,4,6]:
    out.append(f'<path d="M72 {Y(v)} H776" stroke="#aac2c4" stroke-width="{1 if v else 2}"/><text x="57" y="{Y(v)+6}" text-anchor="end">{v}</text>')
for i in range(7):
    t=i*.005
    out.append(f'<text x="{X(t)}" y="353" text-anchor="middle">{t:.3f}</text>')
out.append('<text x="72" y="28">目标函数 × 10⁵</text><text x="825" y="354" font-style="italic">t</text>')
for joint,t,col,label,y in [(False,.01891084627383,'#006756','固定区域',101),(True,.01223392746388,'#b74c19','每份重抽',233)]:
    path='M'+' L'.join(f'{X(i/10000):.3f} {Y(value(i/10000,joint)):.3f}' for i in range(301))
    v=value(t,joint)
    assert abs(v-(3.87629132 if joint else 5.98218601))<1e-7
    dash='stroke-dasharray="10 7"' if joint else ''
    out.append(f'<path d="{path}" stroke="{col}" stroke-width="4" {dash} fill="none"/>')
    out.append(f'<circle cx="{X(t)}" cy="{Y(v)}" r="7" stroke="white" stroke-width="2" fill="{col}"/>')
    out.append(f'<path d="M826 {y-8}h52" stroke="{col}" stroke-width="4" {dash}/><text x="895" y="{y}" fill="{col}" font-weight="bold">{label}</text>')
    out.append(f'<text x="825" y="{y+36}">峰值　{v:.5f}</text><text x="825" y="{y+68}">位置　{t:.6f}</text>')
out.append('</g></svg>')
Path(__file__).with_name('指数图.svg').write_text('\n'.join(out),'utf8')
