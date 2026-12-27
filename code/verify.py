"""python3 -B verify.py  (deterministic, no packages, no arguments)"""
from collections import Counter, deque
from itertools import combinations
import sys

if not __debug__:
    sys.exit("Assertions must be enabled")
M = 11
# Vertex number = 11 * letter index + subscript.
def v(a, r):
    return M * (ord(a) - ord('A')) + r % M

rule = [('A','B',0), ('A','D',0), ('A','E',0), ('A','F',0),
        ('B','C',0), ('B','C',1), ('B','F',-3), ('C','D',1),
        ('C','F',4), ('D','E',2), ('D','F',1), ('E','E',5)]
def edge(x, y):
    return (min(x, y), max(x, y))

def build(m, rules):
    def w(a, r):
        return m * (ord(a) - ord('A')) + r % m
    edges = [edge(w(a,i),w(b,i+z)) for a,b,z in rules for i in range(m)]
    assert len(set(edges)) == len(edges)
    adj = [set() for _ in range(6*m)]
    for x,y in edges:
        assert x != y
        adj[x].add(y)
        adj[y].add(x)
    assert all(len(s)==4 for s in adj)
    return adj, sorted(edges)

# For each deleted edge, distance and number of shortest paths between its ends.
def deleted(adj, e):
    s, t = e
    dist = {s:0}
    count = {s:1}
    queue = deque([s])
    while queue:
        u = queue.popleft()
        for w in adj[u]:
            if edge(u,w)==e:
                continue
            if w not in dist:
                queue.append(w)
                dist[w]=dist[u]+1
                count[w]=0
            if dist[w]==dist[u]+1:
                count[w]+=count[u]
    return dist.get(t), count.get(t,0), len(dist)

def bfs_test(adj,edges):
    return Counter(deleted(adj,e) for e in edges)

# Enumerate every simple cycle of length at most 6 once, with its least
# vertex first and the smaller of its two neighbours second.
def cycles(adj):
    def visit(path):
        for w in sorted(adj[path[-1]]):
            if w == path[0]:
                if len(path)>=3 and path[1]<path[-1]:
                    yield tuple(path)
            elif len(path)<6 and w>path[0] and w not in path:
                yield from visit(path+[w])
    for s in range(len(adj)):
        yield from visit([s])

def boundary(c):
    return [edge(x,y) for x,y in zip(c,c[1:]+c[:1])]

def run():
    print("Command: python3 -B verify.py")
    print("Seed: none (deterministic); six classes, modulus 11; all vertices and edges")
    adj,edges = build(M,rule)
    print("Vertices, edges, degree histogram:",len(adj),len(edges),dict(Counter(map(len,adj))))
    hist = bfs_test(adj,edges)
    print("Edge-deletion (distance, shortest paths, reachable vertices):",dict(hist))
    assert hist=={(5,2,66):132}
    c = list(cycles(adj))
    counts = Counter(e for cycle in c for e in boundary(cycle))
    print("All simple cycles through length 6 by length:",dict(Counter(map(len,c))))
    print("Hexagon incidence histograms for edges and vertices:",
          dict(Counter(counts[e] for e in edges)),
          dict(Counter(Counter(x for cycle in c for x in cycle).values())))
    assert len(c)==44 and all(len(cycle)==6 for cycle in c)
    assert counts=={e:2 for e in edges}
    patterns = ['A0 B0 C0 B-1 C-1 D0','A0 B0 F-3 C4 B3 F0',
                'A0 D0 F1 C-3 D-2 E0','A0 E0 E-5 E1 D-1 F0']
    claimed = set()
    for s in patterns:
        for i in range(M):
            cycle = tuple(v(t[0],int(t[1:])+i) for t in s.split())
            assert len(set(cycle))==6
            claimed.add(frozenset(boundary(cycle)))
    assert len(claimed)==44 and claimed=={frozenset(boundary(x)) for x in c}
    print("The four displayed cycles and their translates equal the enumeration.")
    # Nonbacktracking endpoint multiplicities, without assuming any girth.
    print("Pair: omitted residues / residues occurring twice, lengths 0 to 3")
    for a in "ABCDEF":
        paths = [(None,v(a,0))]
        cnt = Counter({v(a,0):1})
        for length in range(1,4):
            paths = [(x,y) for p,x in paths for y in adj[x] if y!=p]
            cnt.update(y for x,y in paths)
        assert Counter(cnt.values())=={1:45,2:4}
        for b in 'ABCDEF':
            if b<a: continue
            def digits(n):
                return ''.join('0123456789t'[i] for i in range(11) if cnt[v(b,i)]==n) or '-'
            print(a+b, digits(0), '/', digits(2))
    # Controls: shorter cyclic groups and both adjacent choices of loop step.
    for m in range(1,12):
        try:
            g,es=build(m,rule)
        except AssertionError:
            print("Modulus",m,"fails simplicity or degree")
            continue
        h=bfs_test(g,es)
        print("Modulus",m,"girth",min(d for d,k,s in h if d is not None)+1,
              "passes all edge tests",h=={(5,2,6*m):12*m})
    for z in (4,6):
        g,es=build(11,rule[:-1]+[('E','E',z)])
        print("Loop step",z,"edge deletion histogram",dict(bfs_test(g,es)))
    print("PASS")

if __name__=='__main__':
    run()
