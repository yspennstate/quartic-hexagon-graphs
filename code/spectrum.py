"""python3 -B spectrum.py. Only the Python standard library is used."""
import sys
from collections import Counter,deque
from itertools import combinations
if not __debug__:sys.exit("Assertions must be enabled")
default = (11,5,2,1)
exceptions={24:(4,7,9,1),26:(5,11,2,1),27:(11,6,2,1),33:(12,5,2,1)}
def shifts(b,c,p,q):
    return [('A','B',0),('A','B',b),('A','C',0),('A','C',c),('B','B',p),('C','C',q)]
def walk_table(params):
    adj={z:[] for z in 'ABC'}
    for x,y,s in shifts(*params):
        adj[x].append((y,s))
        adj[y].append((x,-s))
    table={}
    for x in 'ABC':
        paths=[(None,(x,0))]
        reach=Counter({(x,0):1})
        for j in (1,2,3):
            paths=[((a,r),(b,r+s)) for u,(a,r) in paths for b,s in adj[a] if u!=(b,r+s)]
            reach.update(v for u,v in paths)
        for y in 'ABC':
            if x<=y:
                table[x+y]=Counter({k:z for (a,k),z in reach.items() if a==y})
    return table
def formula(b,c,p,q):
    def D(j):
        return [j,-j]
    def add(A,B):
        return [i+j for i in A for j in B]
    def loop(s,r):
        return [0]+D(s)+D(r)+D(2*r)+D(3*r)+2*add(D(s),D(r))
    f={'AA':[0]+D(b)+D(c)+add([0,0]+D(b),D(p))+add([0,0]+D(c),D(q)),
       'AB':add([0,b],D(b)+D(c)+D(p)+D(2*p)),
       'AC':add([0,c],D(b)+D(c)+D(q)+D(2*q)),
       'BB':loop(b,p),'CC':loop(c,q),
       'BC':add(add([0,-b],[0,c]),[0]+D(p)+D(q))}
    return {k:Counter(v) for k,v in f.items()}
def distinct(table,m):
    return [len({i%m for i in r}) for r in table.values()]
def test(m,params):
    edges=set()
    adj={(x,i):set() for x in 'ABC' for i in range(m)}
    for x,y,s in shifts(*params):
        for i in range(m):
            u,v=(x,i),(y,(i+s)%m)
            edge=tuple(sorted((u,v)))
            assert u!=v and edge not in edges
            edges.add(edge)
            adj[u].add(v)
            adj[v].add(u)
    assert len(edges)==6*m and all(len(t)==4 for t in adj.values())
    for u,v in edges:
        levels=deque([u])
        dist={u:0}
        paths=Counter({u:1})
        while levels:
            a=levels.popleft()
            if dist[a]==5:break
            for b in adj[a]:
                if (a,b)==(u,v) or (b,a)==(u,v):continue
                if b not in dist:
                    dist[b]=dist[a]+1
                    levels.append(b)
                if dist[b]==dist[a]+1:paths[b]+=paths[a]
        assert dist.get(v)==5 and paths[v]==2
    # Translate the two proposed closed walks, independently of path counts.
    H=set()
    for L,s,r in [('B',params[0],params[2]),('C',params[1],params[3])]:
        for i in range(m):
            w=[('A',i),(L,i),(L,(i+r)%m),('A',(i+r)%m),(L,(i+r+s)%m),(L,(i+s)%m)]
            assert len(set(w))==6
            H.add(frozenset(tuple(sorted(pair)) for pair in zip(w,w[1:]+w[:1])))
    assert len(H)==2*m and Counter(e for c in H for e in c)=={e:2 for e in edges}
    return len(edges)
print("Command: python3 -B spectrum.py")
print("Seed: none; classes A,B,C; all integer displacements through length 3")
for parameters in [default]+list(exceptions.values()):
    assert formula(*parameters)==walk_table(parameters)
print("Expanded polynomial agrees with path enumeration over the integers for all 5 choices.")
T=walk_table(default)
print("Default (b,c,p,q) =",default)
for k,v in T.items():
    diff=sorted(set(abs(i-j) for i,j in combinations(v,2) if abs(i-j)>=23))
    print(k, "support",sorted(v),"doubled",sorted(i for i in v if v[i]==2),"differences >= 23",diff)
print("Columns:",*T)
for m,params in exceptions.items():
    table=walk_table(params)
    print(m,params,"distinct modulo m",distinct(table,m))
    assert distinct(table,m)==[17,16,16,13,20,13]
bad=[m for m in range(23,35) if distinct(T,m)!=[17,16,16,13,20,13]]
assert bad==sorted(exceptions)
print("Default moduli with collisions among 23 through 34:",bad)
for m in range(23,35):
    print("m =",m,"edge deletions passed",test(m,exceptions.get(m,default)),"hexagons",2*m)
print("PASS")
