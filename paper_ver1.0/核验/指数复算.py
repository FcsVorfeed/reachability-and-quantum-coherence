"""Python >=3.11，标准库。高精度数值，另用切线作凸优化误差的数值交叉检查。"""
from decimal import Decimal as D, getcontext
getcontext().prec = 70
ln2 = D(2).ln()
def log(x):
    return x.ln()/ln2
def calc(a,p,verbose=False):
    q = {j:(1-(1-2*p)**j)/2 for j in (4,2)}
    weights = [(j,D(r),a**j,(1-a)**j) for j,r in ((4,4),(2,1))]
    def factor(j,t):
        x,y=q[j],1-q[j]
        b,c=x**(1+t),y**(1+t)
        return t+log(b+c), 1+(b*log(x)+c*log(y))/(b+c), b/(b+c)
    def K(t,order=0):
        return sum(r*(f*factor(j,t)[order]-h*(t if order==0 else 1)) for j,r,f,h in weights)
    assert K(D(0),1)<0 and K(D(1))>0
    lo,hi=D(0),D(1)
    for _ in range(140):
        z=(lo+hi)/2
        if K(z,1)<0: lo=z
        else: hi=z
    t=(lo+hi)/2
    e=-K(t)
    eu=-K(lo)-K(lo,1)*(hi-lo)
    assert abs(e-eu)<D('1e-55')
    v=kl=D(0)
    for j,r,f,h in weights:
        w,_,z=factor(j,t)
        v+=r*(f*w*w+h*t*t-(f*w-h*t)**2)
        kl+=r*f*(z*log(z/q[j])+(1-z)*log((1-z)/(1-q[j])))
    assert abs(kl-e)<D('1e-39')
    if verbose:
        print("a,p",a,p,"q",q)
        print("K'(0), K(1), K'(1)",K(D(0),1),K(D(1)),K(D(1),1))
        print("驻点区间",lo,hi)
        print("E (bits/d)",e,"\nE (nats/d)",ln2*e,"\nKL 交叉核对",kl)
        print("掩码方差系数",v,"\n标准差系数",v.sqrt())
        print("d=2^21 时仅计算主项和波动尺度，非份数保证",e*2**21,(v*2**21).sqrt())
    def joint(t):
        value=deriv=D(0)
        for j,r,f,h in weights:
            w,z,_=factor(j,t)
            A,B=f*D(2)**w,h*D(2)**(-t)
            total=1-f-h+A+B
            value+=r*log(total)
            deriv+=r*(A*z-B)/total
        return value,deriv
    lo,hi=D(0),D(1)
    for _ in range(140):
        mid=(lo+hi)/2
        if joint(mid)[1]<0: lo=mid
        else: hi=mid
    er=-joint(mid)[0]
    assert 0<er<e and abs(joint(mid)[1])<D('1e-39')
    if verbose: print("每份重抽的驻点与指数",mid,er)
    return t,e,v
if __name__=="__main__":
    calc(D('.63'),D('.1'),True)
    print("p, a（两根中点）, 驻点, E")
    for p in map(D,[".00001",".01",".05",".1",".2",".3",".4",".49"]):
        x=(1-2*p)**2
        C=lambda u:((1+u)*log(1+u)+(1-u)*log(1-u))/2
        b,c=C(x),C(x*x)
        assert c>b*b
        ar=1/(1+c.sqrt().sqrt())
        lo,hi=ar,1/(1+b.sqrt())
        for _ in range(155):
            a=(lo+hi)/2
            if 4*(a**4*c-(1-a)**4)+a*a*b-(1-a)**2>0:hi=a
            else:lo=a
        a=(lo+ar)/2
        z,e,v=calc(a,p)
        print(p,format(a,'.14f'),format(z,'.12g'),format(e,'.12g'))
    print("OK")
