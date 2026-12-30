"""§7 的有理数门槛与两项 Bernstein 估计。仅需 Python 标准库。
摘自早期公开稿的 临界值.py 与 同均值.py，来源见 核验说明.md。
"""
from fractions import Fraction as Q
from functools import lru_cache
from math import factorial

if not __debug__:
    raise RuntimeError("请勿使用 -O")

def atanh2(y,n=26):
    """y∈[1,2]，用 2 atanh((y-1)/(y+1)) 的非负级数控制 ln y。"""
    assert 1<=y<=2 and isinstance(y,Q)
    t=(y-1)/(y+1)
    a=sum(2*t**(2*j+1)/(2*j+1) for j in range(n))
    b=a+2*t**(2*n+1)/((2*n+1)*(1-t*t))
    return a,b

ln2=atanh2(Q(2))
@lru_cache(None)
def logs(x):
    """将任意正有理数缩到 [1,2] 后计算 log₂ 的上下界。"""
    assert x>0
    x=Q(x); d=0
    while x<1:x*=2;d-=1
    while x>=2:x/=2;d+=1
    a,b=atanh2(x)
    return (d+a/ln2[1], d+b/ln2[0])

def energy(probs):
    row=[(p,logs(p)) for p in probs if p]
    assert sum(probs)==1
    return (sum(-p*u for p,(l,u) in row),sum(-p*l for p,(l,u) in row))

def mult(a,k):
    assert k>=0
    return tuple(k*v for v in a)

def minus(a,b):
    return (a[0]-b[1],a[1]-b[0])

def plus(a,b):
    return (a[0]+b[0],a[1]+b[1])

def enclose(x,n=16):
    a,b=x; s=10**n
    assert a<=b
    def show(j):
        return ('-' if j<0 else '')+str(abs(j)//s)+'.'+str(abs(j)%s).zfill(n)
    return '['+show((a*s)//1)+', '+show(-((-b*s)//1))+']'

def root_interval(fun):
    l=Q(0);h=Q(1)
    for i in range(54):
        m=(l+h)/2
        a,b=fun(m)
        if a>0:h=m
        elif b<0:l=m
        else:raise ArithmeticError('根没有分开')
    assert fun(l)[1]<0 and fun(h)[0]>0
    return l,h

def mean_var(p,w,a):
    q=(1-(1-2*p)**w)/2
    c=minus((1,1),energy([q,1-q]))
    def drift(a):
        return minus(mult(c,a**w),((1-a)**w,)*2)
    vals=[(s,plus((1,1),logs(s))) for s in (q,1-q)]
    second=(1-a)**w+a**w*sum(s*max(l*l,h*h) for s,(l,h) in vals)
    mean=drift(a)
    dev=max(max(abs(u-mean[0]),abs(u-mean[1])) for _,pair in vals+[(0,(-1,0))] for u in pair)
    if p==Q(1,10) and a==Q(63,100):assert dev<2
    return drift,second
def both(p,a):
    F,v=mean_var(p,4,a)
    G,w=mean_var(p,2,a)
    A=lambda x:mult(F(x),4)
    S=lambda x:plus(A(x),G(x))
    return A,S,4*v,4*v+w

def finite_noisy():
    p=Q(1,10);a=Q(63,100)
    A,S,v,w=both(p,a)
    for tag,fn,c in [('可达',A,v),('静态',S,w)]:
        print(tag,'任意相位门槛',enclose(root_interval(fn)), 'a = 63% 时漂移',enclose(fn(a)),'二阶矩系数上界',enclose((c,c),12))
    assert A(a)[0]>Q(358,10**5) and S(a)[1]<-Q(634,10**5)
    assert v<Q(292,1000) and w<Q(75,100)
    d=2**21;g=160
    assert 1-(1-2*p)**4>=Q(1,d)
    def bern(t,u):
        b=t*t/(2*(u+2*t/3))
        assert t>0
        # 截断 exp 的正项级数，取倒数后即严格上界
        return b,1/sum(b**i/factorial(i) for i in range(145))
    h1,e1=bern(Q(358,10**5)*d-g-21,Q(292,1000)*d)
    h2,e2=bern(Q(634,10**5)*d-g-80,Q(75,100)*d)
    a1=e1+Q(1,2**g);a2=e2+Q(1,2**79)+Q(1,2**(g//2))
    print('两次 Bernstein 指数',enclose((h1,h1),8),enclose((h2,h2),8))
    print('可达下界的平均亏量与静态平均迹距离的上界',enclose((a1,a1),27),enclose((a2,a2),27))
    assert a1<Q(2,10**19) and a2<Q(1,10**23)
    prog=a2*10**14
    fail=(a1+Q(1,10**14))*10**6/2
    assert prog<Q(1,10**9) and fail<Q(1,10**8)
    print('内线',18*d,'程序族例外与区域例外的上界',enclose((prog,prog),14),enclose((fail,fail),14))
    for j in (2,4,6,8):
        p=Q(1,10**j)
        A,S,_,_=both(p,Q(1,2))
        gap=mult(minus(root_interval(S),root_interval(A)),1/p)
        print('p =',p,'两根之差 / p',enclose(gap,8))

if __name__ == "__main__":
    finite_noisy()
    print("OK")
