"""python3 -B audit66.py  (in code/)"""
from pathlib import Path
import re
from collections import Counter
import sys
if not __debug__:
    sys.exit('Assertions must be enabled')
paper=Path("../paper.tex").read_text().split("All larger admissible orders")[0]
print("Command: python3 -B audit66.py")
print("Seed: none. Parse paper.tex; 6 by 6 matrices with 11 coefficients.")
names='ABCDEF'
def sub(a):
    return names.index(a)
m=11
N=6*m
letters=range(6)
res=range(m)
rules=[(sub(a),sub(b),int(s)) for a,b,s in re.findall(r'([A-F])([A-F]):(-?\d+)',paper)]
assert len(rules)==12
edge_set=set()
for a,b,s in rules:
    for i in res:
        u,v=m*a+i,m*b+(i+s)%m
        assert u!=v
        edge_set.add(tuple(sorted((u,v))))
assert len(edge_set)==132
def zero():
    return [[[0]*m for _ in letters] for _ in letters]
M=zero()
matrix=paper.split(r'\begin{pmatrix}')[1].split(r'\end{pmatrix}')[0]
for a,row in enumerate(matrix.strip().split(r'\\')):
    cells=row.strip().split('&')
    assert len(cells)==6
    for b,val in enumerate(cells):
        for mon in val.replace('{','').replace('}','').split('+'):
            if mon=='0': continue
            power=0 if mon=='1' else 1 if mon=='t' else int(mon.split('^')[1])
            M[a][b][power%m]+=1
for a in letters:
    assert sum(sum(z) for z in M[a])==4
    for b in letters:
        for i in res:
            for j in res:
                assert M[a][b][(j-i)%m]==int(tuple(sorted((m*a+i,m*b+j))) in edge_set)
print("All 4356 adjacency entries agree with the edge array.")
def mul(P,Q):
    T=zero()
    for a in letters:
        for b in letters:
            for c in letters:
                for i,x in enumerate(P[a][b]):
                    for j,y in enumerate(Q[b][c]):
                        T[a][c][(i+j)%m]+=x*y
    return T
D=mul(M,M)
T=mul(D,M)
table=re.findall(r'\\mathtt\{([0-9x]+|\{-\})/([0-9x]+|\{-\})\}',paper)
assert len(table)==21
def dec(s):
    if s=='{-}':return set()
    return set('0123456789x'.index(c) for c in s)
stored={}
for a in letters:
    for b in range(a,6):
        u,v=map(dec,table.pop(0))
        assert u.isdisjoint(v)
        stored[a,b]=[1-(i in u)+(i in v) for i in res]
for a in letters:
    mult=Counter()
    for b in letters:
        for i in res:
            x=T[a][b][i]+D[a][b][i]-6*M[a][b][i]-3*(a==b and i==0)
            assert x==(stored[a,b][i] if a<=b else stored[b,a][-i%m])
            mult[x]+=1
    assert mult=={0:17,1:45,2:4}
    print(names[a],"multiplicities 0,1,2:",mult[0],mult[1],mult[2])
print("Every printed residue agrees with the polynomial.")
raw=re.findall(r'([A-F])_(\d|\{-?\d+\})',paper.split('Consider the following cyclic lists')[1].split(r'\end{array}')[0])
assert len(raw)==24
cycles=set()
for pos in range(0,24,6):
    for i in res:
        w=[m*sub(a)+(i+int(s.strip('{}')))%m for a,s in raw[pos:pos+6]]
        assert len(set(w))==6
        cyc=frozenset(tuple(sorted((u,v))) for u,v in zip(w,w[1:]+w[:1]))
        assert cyc <= edge_set
        cycles.add(cyc)
assert len(cycles)==44 and Counter(e for c in cycles for e in c)=={e:2 for e in edge_set}
print("The displayed lists yield 44 distinct simple cycles and cover the 132 edges twice.")
# A separate total count from traces. In a 4-regular graph the matrices
# H_0,H_1,H_2 are I,M,M^2-4I; H_j=M*H_(j-1)-3H_(j-2) for j>=3.
H=zero()
for a in letters:
    H[a][a][0]=1
older=H
last=M
tr=[]
for j in range(2,7):
    H=mul(M,last)
    for a in letters:
        for b in letters:
            for i in res:
                H[a][b][i]-=(4 if j==2 else 3)*older[a][b][i]
    tr.append(m*sum(H[a][a][0] for a in letters))
    older,last=last,H
assert tr==[0,0,0,0,528]
print("Nonbacktracking traces for lengths 2 through 6:",tr)
print("PASS")
