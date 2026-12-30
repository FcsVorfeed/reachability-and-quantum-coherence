"""按物理线直接构造密度矩阵。独立于原始复算脚本，依赖 numpy。"""
import itertools as it
from math import log2, sqrt, comb, exp, ceil, log
import numpy as np

def words(n):
    return list(it.product((0,1),repeat=n))
def design(rows):
    m=len(rows[0])
    out=[]
    for seed in words(2*m-3):
        out.append([(-1)**sum(seed[i+j-1]*r[i]*r[j] for i in range(m)
                              for j in range(i+1,m)) for r in rows])
    return np.array(out)
def measure(ro,sig):
    D=np.abs(np.linalg.eigvalsh(ro-np.diag(sig))).sum()/2
    a=np.sqrt(sig)
    ev=np.linalg.eigvalsh(a[:,None]*ro*a[None,:])
    assert ev.min()>-1e-11
    F=np.sqrt(np.maximum(0,ev)).sum()
    assert F<=1.0000004 and 1-F<=D+1e-7 and D**2+F**2<=1.000001
    return D,1-F
def compare(phys,w,phases,S,record,uniform=False):
    vis=[tuple(x[i] for i in S) for x in phys]
    hid=[tuple(x[i] for i in range(len(x)) if i not in S) for x in phys]
    vs=sorted(set(vis))
    u=np.array([vs.index(x) for x in vis])
    P=np.bincount(u,weights=w)
    W=np.sqrt(w[:,None]*w[None,:])*record
    mask=np.array([[x==y for y in hid] for x in hid])
    A=W*mask
    assert np.allclose(np.diag(A),w)
    law=[]
    for h in set(hid):
        ids=[i for i,x in enumerate(hid) if h==x]
        eig,U=np.linalg.eigh(W[np.ix_(ids,ids)])
        for i,v in enumerate(u[ids]):
            for j,a in enumerate(eig):
                if a>1e-12: law.append((log2(a/P[v]),a*abs(U[i,j])**2))
    assert abs(sum(t[1] for t in law)-1)<1e-9
    ds,ls=[],[]
    for chi in phases:
        rho=np.zeros((len(P),len(P)),complex)
        np.add.at(rho,(u[:,None],u[None,:]),A*chi[:,None]*chi.conj()[None,:])
        assert np.allclose(rho.diagonal(),P) and np.allclose(rho,rho.T.conj())
        D,l=measure(rho,P)
        ds.append(D); ls.append(l)
    if uniform:
        assert np.allclose(P,1/len(P))
        assert min(ls)+5e-7>=sum(t for x,t in law if x>=2-1e-11)/8
    for gamma in (.37,1.15,2.42,4.16):
        lower=sum(t for x,t in law if x>=gamma)-2**(-gamma)
        upper=sum(t for x,t in law if x>-gamma)+sqrt(sum(t*(2**x) for x,t in law if x<=-gamma))
        assert min(ds)>=lower-1e-7 and np.mean(ds)<=upper+1e-7
    assert np.mean(ls)<=2*sum(t*min(1,2**x) for x,t in law)+1e-7
    return law,np.array(ds),np.array(ls)
def network():
    count=cases=0
    maxerr=0.
    for mode in ('S','R'):
        rows=[x for x in words(4) if (sum(x[1:])%2 if mode=='S' else sum(x[1:])==1)]
        raw=[((0,0,1,1) if x[0] else (1,1,0,0))+sum(((v,v) for v in x[1:]),()) for x in rows]
        w=np.full(len(rows),1/len(rows))
        C=design(rows)
        for flags in it.product(range(3),repeat=4):
            # 0 全藏，1 部分，2 全见
            S=[i for f,group in zip(flags,[range(4),range(4,6),range(6,8),range(8,10)])
               for i in list(group)[:(0,1,len(group))[f]]]
            dist=np.array([[sum(x[i]!=y[i] for i in S) for y in raw] for x in raw])
            for p in (0.,.1,.32):
                law,ds,ls=compare(raw,w,C,S,(1-2*p)**dist,mode=='S')
                count+=len(ds); cases+=1
                if mode=='S':
                    # 直接检查平移谱的条件 Jensen 结论，用原物理矩阵而非生成平移码字
                    assert np.mean(ls)<=sum(mass*min(1,2.**(x-1)) for x,mass in law)+1e-7
                    # 另一条路：直接合并互补对得到条件谱的特征矩
                    k=flags[1:].count(2); h=flags[1:].count(0)
                    q=(1-(1-2*p)**2)/2; g=(1-(1-2*p)**4)/2
                    s=[q**sum(z)*(1-q)**(k-sum(z))+q**(k-sum(z))*(1-q)**sum(z)
                       for z in words(k) if z[0]==0] if k else [1.]
                    s=[x*y for x in s for y in ([g,1-g] if flags[0]==2 else [1.]) if x*y>0]
                    shift=(flags[0]-1)+max(0,k-1)-max(0,h-1)
                    for t in (.05,.4,1.):
                        lhs=sum(v*2**(t*x) for x,v in law)
                        rhs=2**(shift*t)*sum(z**(1+t) for z in s)
                        maxerr=max(maxerr,abs(lhs-rhs))
                        assert abs(lhs-rhs)<1e-8
                    if p==0:
                        assert max(min(abs(x-(1-2.**(-b))) for b in range(5)) for x in ds)<1e-8
    print("r=1,d=3，2 支撑 × 81 类区域 × 3 噪声率",cases,"组，含全部 Hankel 种子",count,"个矩阵")
    print("合并互补对与实际偏迹前分块谱的三个矩最大绝对偏差",maxerr)
def irregular():
    rng=np.random.default_rng(20261230)
    count=0
    for rows in [words(3)[:-2],words(4)[1::2]+words(4)[4:7:2],words(5)[3:23:2]]:
        C=design(rows)
        for repeat in range(2):
            w=rng.random(len(rows)); w/=sum(w)
            e=rng.normal(size=(len(rows),3))+1j*rng.normal(size=(len(rows),3))
            e/=np.linalg.norm(e,axis=1)[:,None]
            for b in words(len(rows[0])):
                compare(rows,w,C,[i for i,x in enumerate(b) if x],e@e.T.conj())
                count+=len(C)
    print("缺格、非均匀权重、复记录，全部种子与掩码组合",count)
def phase_design():
    # 合并独立三次根的期望按指数模 3 精确判断，CZ 矩用整数求和
    R=words(4)
    C=design(R)
    total=extra=0
    for a,b,c,d in it.product(range(16),repeat=4):
        nonzero=all((x+y-z-w)%3==0 for x,y,z,w in zip(R[a],R[b],R[c],R[d]))
        got=int((C[:,a]*C[:,b]*C[:,c]*C[:,d]).sum()) if nonzero else 0
        want=len(C) if sorted((a,b))==sorted((c,d)) else 0
        assert got==want
        total+=1
        extra+=int(nonzero and not want)
    print("四位程序加辅助三次根，共轭二阶矩",total,"项；非配对矩形",extra)
def sample():
    # 一个全见菱形相干源与对角源，计算真实最小份数
    for p in (.10,.20,.25):
        q=(1-(1-2*p)**4)/2
        l=1-(sqrt(q)+sqrt(1-q))/sqrt(2)
        for n in range(1,1000):
            dn=sum(comb(n,i)*abs(q**i*(1-q)**(n-i)-2.**(-n)) for i in range(n+1))/2
            if dn>=1/3: break
        assert dn>=1/3 and 1/(18*l)<=n<=ceil(log(1.5)/l)
        print("单菱形 p =",p,"n* =",n,"式(6)界",ceil(1/(18*l)),ceil(log(1.5)/l))
    # 仅单线相位无法平均隐藏全相干的均匀 2x2 表
    rows=words(2)
    for b in words(2):
        chi=np.array([(-1)**sum(i*j for i,j in zip(b,x)) for x in rows]).reshape(2,2)
        assert abs(measure(chi@chi.T/4,np.array([.5,.5]))[0]-.5)<1e-8
    # 不可把式 (8) 的均匀假设删去。
    P=np.array([.1,.9])
    R=np.array([.5,.5])
    A=np.sqrt(P[:,None]*R[None,:])*np.array([[1,1],[1,-1]])
    assert abs(measure(A@A.T,P)[1])<1e-12
    tail=(A**2)[R[None,:]>=4*P[:,None]].sum()
    assert abs(tail-.1)<1e-12
    print("非均匀反例，根保真度亏量为零，阈值尾概率",tail)
    print("单线相位负对照通过")
if __name__=="__main__":
    assert __debug__
    network(); irregular(); phase_design(); sample()
    print('OK')
