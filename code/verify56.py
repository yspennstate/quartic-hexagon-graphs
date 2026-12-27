"""Run with python3 -B verify56.py. Standard library, exhaustive, no random seed."""
from collections import Counter
from hashlib import sha256
from pathlib import Path

# Each (i,j,d) joins (i,x) to (j,x+d mod 8) for all eight x.
shifts = [(0,1,0), (0,1,7), (0,2,0), (0,3,0), (1,2,4), (1,4,0),
          (2,3,6), (2,5,0), (3,4,3), (3,6,0), (4,5,6), (4,6,3),
          (5,6,1), (5,6,2)]
def edge(a,b):
    return tuple(sorted((a,b)))

def graph():
    candidates = [edge(8*i+x,8*j+(x+d)%8) for i,j,d in shifts for x in range(8)]
    assert len(candidates)==len(set(candidates))==112
    return sorted(candidates)

def count(n, edges):
    adj = [set() for _ in range(n)]
    for a,b in edges:
        assert 0 <= a < b < n and b not in adj[a]
        adj[a].add(b)
        adj[b].add(a)
    cycles = Counter()
    hits = Counter(dict.fromkeys(edges,0))
    per_vertex = Counter(dict.fromkeys(range(n),0))
    def visit(path):
        start = path[0]
        for v in adj[path[-1]]:
            if v == start and len(path)>=3 and path[1]<path[-1]:
                cycles[len(path)] += 1
                if len(path)==6:
                    per_vertex.update(path)
                    hits.update(edge(i,j) for i,j in zip(path,path[1:]+path[:1]))
            if len(path)<6 and v>start and v not in path:
                visit(path+[v])
    for v in range(n):
        visit([v])
    reached = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for u in adj[v]-reached:
            reached.add(u)
            stack.append(u)
    return (Counter(map(len,adj)),len(reached),[cycles[i] for i in range(3,7)],
            Counter(hits.values()),Counter(per_vertex.values()))

if __name__=='__main__':
    print('command: python3 -B verify56.py')
    print('seed: none (deterministic exhaustive enumeration)')
    assert __debug__, 'run without -O'
    for k in range(3,8):
        ring = [edge(i,(i+1)%k) for i in range(k)]
        values = count(k,ring)
        assert values[2]==[int(i==k) for i in range(3,7)]
        assert values[3]=={int(k==6):k}
    assert count(4,[(0,1),(1,2),(2,3)])[2]==[0]*4
    assert count(6,[(i,j) for i in range(3) for j in range(3,6)])[2:4]==([0,9,0,6],{4:9})
    print('controls: C3 to C7, P4 and K3,3 passed')
    edges = graph()
    data = ''.join(f'{a} {b}\n' for a,b in edges).encode('ascii')
    assert Path('graph.txt').read_bytes()==data
    print('graph.txt sha256:',sha256(data).hexdigest())
    print('vertices: 56, distinct undirected nonloop edges:',len(edges))
    degrees,reached,cycles,hits,vertices = count(56,edges)
    print('degree histogram:',dict(degrees))
    print('vertices reached from 0:',reached)
    print('cycles of lengths 3,4,5,6:',cycles)
    print('hexagons per edge, histogram:',dict(hits))
    print('hexagons per vertex, histogram:',dict(vertices))
    assert (degrees,reached,cycles,hits,vertices)==({4:56},56,[0,0,0,56],{3:112},{6:56})
    print('PASS')
