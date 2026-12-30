"""有限规模份数下界。所有用于判定的比较只用整数和 Fraction。"""
from fractions import Fraction as F
from math import factorial
a,p,d=F(63,100),F(1,10),2**21
one=F(1)
def root80_hi(x):
    """二分得到分母 2^96 的 80 次方根上界，比较不用浮点。"""
    assert 0<x<2
    m=2**96
    l,r=0,2*m
    target=x.numerator*m**80
    while r-l>1:
        t=(l+r)//2
        if t**80*x.denominator>=target:r=t
        else:l=t
    assert l**80*x.denominator<target<=r**80*x.denominator
    return F(r,m)
def factor(j):
    q=(1-(1-2*p)**j)/2
    full=q*root80_hi(2*q)+(1-q)*root80_hi(2-2*q)
    return 1+a**j*(full-1)+(1-a)**j*(root80_hi(F(1,2))-1)
def upperlog2(x):
    assert sum(x**i/factorial(i) for i in range(13))>2
    return x
U=factor(4)**4*factor(2)
l2=upperlog2(F(693148,10**6))
assert 0<U<1 and d*(1-U)>F(56319,1000)>81*l2
print("矩因子的有理上界 U =",U)
print("d(1-U) =",float(d*(1-U)),"> 81 × 0.693148 =",float(81*l2))
print("程序例外上界",float(F(1,2**20)))
# 复用 §7 由原同均值.py 以有理数验证的极小平均亏量。
maskfail=F(1,2**20)+F(2,10**19)*500000
# 无噪声秩检验所需 U4+U2 >= 2。增量在 [-1,1]。
t=d*(4*(a**4-(1-a)**4)+a**2-(1-a)**2)-2
assert t>0 and t*t/(10*d)>100*l2
maskfail+=F(1,2**100)
assert maskfail<F(1,10**6)
print("区域例外上界",float(maskfail),"无噪声计数 Hoeffding 指数下界",int(t*t/(10*d)))
n=(2**41+17)//18
assert n==122167958642
print("目标 2/3，份数至少",n,"固定规模 d =",d)
print("OK")
