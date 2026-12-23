"""Triagem de transmitância para escala fixa. Intervalos absolutos, 0 a 1."""
from math import log
def teste(t,intervalos):
    # Cada conjunto deve representar a mesma fórmula, comprimento de onda
    # e protocolo. Intervalos não são construídos por este programa.
    if len(t)!=len(intervalos) or len(t)<3 or min(t)<=0 or any(x>=y for x,y in zip(t,t[1:])):
        raise ValueError('Forneça pelo menos três cargas positivas crescentes.')
    if any(not (0<l<=u<=1) for l,u in intervalos):raise ValueError('Exige 0 < limite inferior <= superior <= 1.')
    falhas=[]
    for j,(l,u) in enumerate(intervalos):
        for i in range(j):
            if l>intervalos[i][1]+1e-12:falhas.append(('crescimento',i,j))
            for k in range(j+1,len(t)):
                a=(t[k]-t[j])/(t[k]-t[i])
                if log(l)>a*log(intervalos[i][1])+(1-a)*log(intervalos[k][1])+1e-12:
                    falhas.append(('log-convexidade',i,j,k))
    return falhas
def ordem(a,b):
    if a[1]<b[0]:return 'A'
    if b[1]<a[0]:return 'B'
    return '?'
if __name__=='__main__':
    from filme import A,B,trans
    t=[1,2,3,4]
    for p in (A,B):
        assert not teste(t,[(trans(p,u),)*2 for u in t])
    assert teste([1,2,3],[(.59,.61),(.49,.51),(.29,.31)])==[('log-convexidade',0,1,2)]
    assert not teste([1,2,3],[(.58,.62),(.40,.54),(.27,.34)])
    assert ('crescimento',0,1) in teste([1,2,3],[(.2,.3),(.4,.5),(.1,.2)])
    for e in [0,.001,.002,.04,.05]:
        def par(p,u):return (trans(p,u*(1+e)),trans(p,u*(1-e)))
        print('Erro relativo até',100*e,'% | menor T em t=1 e t=4',*[ordem(par(A,u),par(B,u)) for u in (1,4)])
    print('Testes concluídos. Ausência de violação não comprova o modelo.')
