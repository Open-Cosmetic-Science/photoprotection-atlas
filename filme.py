"""ECC-01. Distribuições discretas sintéticas, sem dados clínicos. Python 3.9+."""
from fractions import Fraction as F
from math import exp,log,isclose,fsum
import csv
from pathlib import Path

X=[F(3*i,16) for i in [1,3,5,7,9]]
A=[F(i,12) for i in [0,5,0,7,0]]
B=[F(i,12) for i in [1,0,9,0,2]]
def mom(p,k):return sum(w*x**k for w,x in zip(p,X))
def trans(p,t):
    return fsum(float(w)*exp(-float(x)*t) for x,w in zip(X,p))
def delta(t):
    z=exp(-3*t/8)
    return exp(-3*t/16)*(1-z)**3*(2*z-1)/12
def mix(p,t):return .5*trans(p,.8*t)+.5*trans(p,1.2*t)
def diff(t):return mix(A,t)-mix(B,t)
def root(fn,lo,hi):
    assert fn(lo)*fn(hi)<0
    for _ in range(65):
        mid=(lo+hi)/2
        if fn(mid)==0:return mid
        if fn(lo)*fn(mid)>0:lo=mid
        else:hi=mid
    return (lo+hi)/2
def robust(t):
    # Erro relativo simétrico e independente, em sentidos opostos.
    # Um dos piores casos quando a decisão nominal favorece A é
    # aplicar menos em A e mais em B. A transmitância cai com a carga.
    s=1 if delta(t)>0 else -1
    return root(lambda e:trans(A,t*(1+s*e))-trans(B,t*(1-s*e)),0,.5)
def run():
    for k in (0,1,2):
        assert mom(A,k)==mom(B,k)
    assert mom(A,1)==1 and mom(A,0)==1 and min(X)>0
    print('Variância comum:',mom(A,2)-1,'3os momentos:',mom(A,3),mom(B,3))
    t0=8*log(2)/3
    print('Cruzamento monocromático',t0,'Duas bandas, uma raiz:',root(diff,1,4))
    print('Carga | transmissão A | transmissão B | diferença em pp | erro crítico independente (%)')
    for t in [1,1.5,t0,2,3,4,6]:
        print(t,trans(A,t),trans(B,t),100*delta(t),100*robust(t) if t!=t0 else 0)
    for t in [1,4]:
        print('Duas bandas',t,mix(A,t),mix(B,t),diff(t))
    assert delta(1)>0>delta(4) and diff(1)>0>diff(4)
    with Path(__file__).with_name('transmissao.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['t','TA','TB','TA_menos_TB_pp','uniforme','gama_mesmos_momentos','duas_bandas_A','duas_bandas_B'])
        var=float(mom(A,2)-1)
        for i in range(801):
            t=i/100
            a,b=trans(A,t),trans(B,t)
            assert isclose(a-b,delta(t),abs_tol=5e-16)
            assert min(a,b)>=exp(-t)-1e-14
            out.writerow([t,a,b,100*(a-b),exp(-t),(1+t*var)**(-1/var),mix(A,t),mix(B,t)])
    print('Verificações concluídas em 801 pontos. Resultados sintéticos.')
if __name__=='__main__':run()
