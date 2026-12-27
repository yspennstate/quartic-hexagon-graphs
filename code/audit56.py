"""Run with python3 -B audit56.py in code/. No search-code or verify.py imports."""
import re
from collections import Counter
from itertools import combinations
from pathlib import Path

def edge_list(shifts):
    E = []
    for i,j,d in shifts:
        assert 0<=i<j<7 and 0<=d<8
        for x in range(8):
            E.append((8*i+x,8*j+((x+d)%8)))
    return sorted(E)

def matrix(n,edges):
    A = [[0]*n for _ in range(n)]
    for a,b in edges:
        assert 0<=a<b<n and not A[a][b]
        A[a][b]=A[b][a]=1
    return A

def powers(A,depth):
    n=len(A)
    nbr=[[j for j,x in enumerate(r) if x] for r in A]
    P=[[[int(i==j) for j in range(n)] for i in range(n)],A]
    for length in range(2,depth+1):
        P.append([[sum(row[y] for y in nbr[j]) for j in range(n)]
                  for row in P[-1]])
    return P

def classify(edges):
    if len(edges)!=len(set(edges)):
        return 'parallel edges'
    A=matrix(56,edges)
    assert all(sum(row)==4 for row in A)
    I,A,B,C,D,F=powers(A,5)
    if any(C[i][i] for i in range(56)):
        return 'triangle'
    if any(D[i][i]!=28 for i in range(56)):
        return '4-cycle'
    if any(F[i][i] for i in range(56)):
        return '5-cycle'
    return 'passes' if all(F[i][j]==61 for i,j in edges) else 'hexagon counts'

def name(z):
    return '%d%d'%divmod(z,8)

def string(row,j):
    return ''.join(str(x)*row[8*j+x] for x in range(8))

def test_rings():
    # Nonbacktracking counts through length 5 for degree 2.
    for k in range(3,8):
        E=[(i,i+1) for i in range(k-1)]+[(0,k-1)]
        I,A,B,C,D,F=powers(matrix(k,E),5)
        for u,v in E:
            assert F[u][v]-5*C[u][v]+5*A[u][v]==int(6%k==0)+int(4%k==0)
    # A cubic example at the boundary of the even-girth estimate.
    E=[(x,7+(x+d)%7) for x in range(7) for d in (0,1,3)]
    I,A,B,C,D,F=powers(matrix(14,E),5)
    assert all(sum(row)==3 for row in A)
    assert all(C[i][i]==F[i][i]==0 and D[i][i]==15 for i in range(14))
    assert all(F[i][j]-9*C[i][j]+16*A[i][j]==8 for i,j in E)

def audit():
    assert __debug__
    print('command: python3 -B audit56.py')
    print('seed: none (exhaustive, deterministic)')
    test_rings()
    print('controls: C3 to C7 and the 14-vertex cubic incidence graph passed')
    tex=Path('../paper.tex').read_text().split(r'\section{Three hexagons per edge}')[1]
    table1,table2=re.findall(r'\\hline\s*(.*?)\\end\{array\}',tex,re.S)
    triples={}
    for line in table1.strip().splitlines():
        cells=[x.strip() for x in line.strip().rstrip('\\').split('&')]
        assert len(cells)==12
        for h in [0,6]:
            key=tuple(map(int,cells[h:h+3]))
            assert key not in triples
            triples[key]=cells[h+3:h+6]
    edges=[tuple(map(int,r.split())) for r in Path('graph.txt').read_text().splitlines()]
    assert len(triples)==14 and edge_list(triples)==edges and len(edges)==112
    print('paper.tex generates all 112 graph.txt edges exactly once')
    assert classify(edges)=='passes'
    I,A,B,C,D,F=powers(matrix(56,edges),5)
    print('diagonal entries of powers A^1,...,A^5:',[sorted(set(M[i][i] for i in range(56))) for M in (A,B,C,D,F)])
    print('edge entries of A^3 and A^5:',[dict(Counter(M[i][j] for i,j in edges)) for M in (C,F)])
    assert all(C[i][j]==7 and F[i][j]-13*C[i][j]+33==3 for i,j in edges)
    S=[[B[i][j]+A[i][j]-3*I[i][j] for j in range(56)] for i in range(56)]
    T=[[C[i][j]-7*A[i][j] for j in range(56)] for i in range(56)]
    for i in range(56):
        assert sum(S[i])==17 and sum(T[i])==36 and T[i].count(2)==6
        for j in range(56):
            assert S[i][j] in [0,1] and T[i][j] in [0,1,2] and S[i][j]*T[i][j]==0
            assert T[i][j]==sum(S[i][y]*A[y][j] for y in range(56))-S[i][j]-3*A[i][j]-3*I[i][j]
            x=8*(i//8)
            y=8*(j//8)+(j-i)%8
            assert S[i][j]==S[x][y] and T[i][j]==T[x][y]
    lines=table2.strip().splitlines()
    assert len(lines)==7
    for i,line in enumerate(lines):
        cells=[x.strip() for x in line.strip().rstrip('\\').split('&')]
        assert len(cells)==8 and cells[0]==str(i)
        for j in range(7):
            expected=string(S[8*i],j)+'/'+string(T[8*i],j) if j>=i else ''
            assert cells[j+1]==expected
    for (i,j,d),opposites in triples.items():
        assert [name(z) for z in range(56) if T[8*i][z]==2 and S[8*j+d][z]]==opposites
    print('all 28 walk cells and 14 opposite triples agree with the adjacency powers')
    for u in range(56):
        N=[v for v in range(56) if A[u][v]]
        pairs=[sum(T[u][z]==2 and S[v][z] and S[w][z] for z in range(56))
               for v,w in combinations(N,2)]
        assert sorted(pairs)==([0,0,1,1,2,2] if u//8==5 else [1]*6)
        if u==40:
            assert pairs==[0,2,1,1,2,0]
            print('hexagons per pair at 50 with neighbours 20,42,61,62:',pairs)
    colour=[3 if u//8==5 else sum(A[u][40:48]) for u in range(56)]
    assert colour[::8]==[0,0,1,0,1,3,2]
    signatures=[(colour[u],tuple(sorted(colour[v] for v in range(56) if A[u][v])))
                for u in range(56)]
    assert len(set(signatures))==len(set(signatures[::8]))==7
    print('distinct invariant signatures on seven fibres:',len(set(signatures)))
    for x in range(8):
        u=16+x
        for j in (3,4,1,2):
            v,=[v for v in range(8*j,8*j+8) if A[u][v]]
            u=v
        assert u==16+(x+5)%8
    print('shift around 2,3,4,1,2: +5 mod 8')
    outcomes=Counter()
    for key in triples:
        i,j,d=key
        for x in range(8):
            if x!=d:
                changed=[t if t!=key else (i,j,x) for t in triples]
                outcomes[classify(edge_list(changed))]+=1
    print('98 single-shift changes:',dict(outcomes))
    assert sum(outcomes.values())==98
    print('PASS')
if __name__=='__main__':
    audit()
