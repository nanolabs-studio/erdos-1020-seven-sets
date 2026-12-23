#!/usr/bin/env python3
"""Check the 29-point certificate. Python 3.9+ with lzma, no third-party imports.

The accompanying paper proves the row rules and the reductions before and
after this calculation. All indices start at zero except the leaf numbers.
Run: python3 -I -B verify.py
"""
from itertools import accumulate, combinations, product
from math import comb as C, prod
from pathlib import Path
import hashlib
import lzma

if not __debug__:
    raise SystemExit("Assertions are required. Run Python without -O.")
TABLE = Path(__file__).with_name("rows.xz")
DIGEST = "43f32a5bdf9e3362de3ab0df9aeb828afb75f108d940e6ea69f043a35aadf2b1"
SIZE = (1, 1, 1) + (3,)*8 + (2,)
END = tuple(accumulate(SIZE))
START = (0,) + END[:-1]
GROUND = range(29)
V = [v for v in product(*(range(b+1) for b in SIZE)) if sum(v)==7]
W = [prod(C(b,u) for b,u in zip(SIZE,v)) for v in V]
M = 2 * 3**7
assert len(V)==16050 and sum(W)==C(29,7) and all(M%w==0 for w in W)
PREFIX = [tuple(accumulate(v)) for v in V]
EARLY = [tuple(s+i for s,u in zip(START,v) for i in range(u)) for v in V]
OUT = (3,4,5,7,9,11,13)
TAIL = (0,1,3,6,10,15,27)
BAL = (3,7,11,15,19,23,27)
PIVOTS = {
    'P':(5,6,13,14,19,20,25), 'A':(6,9,12,15,18,21,24),
    'L':(1,4,8,11,16,20,27), 'Q':(5,6,11,12,17,18,26),
    'U':(5,6,7,8,9,10,11), 'V':(4,7,10,14,18,20,24),
    'B':(3,9,12,16,19,22,24), 'C':(4,7,9,12,16,20,25),
    'D':(3,6,9,15,18,22,26), 'E':(3,6,10,14,17,21,25),
    'F':(5,7,10,12,15,19,23)
}
TREE = ('P', ('A', ('L',1,2),3),
        ('Q',4,('U',('V',('B',5,6),('C',('D',7,8),('E',9,('F',10,11)))),12)))

def leaves(node, path=()):
    if isinstance(node,int):
        yield node,path
    else:
        letter,yes,no = node
        assert letter in PIVOTS and all(a!=letter for a,_ in path)
        yield from leaves(yes, path+((letter,True),))
        yield from leaves(no, path+((letter,False),))

def forced_by(A):
    """If A is present, m copies of B and 4-m of A cannot fit every prefix."""
    for m in (1,2,3):
        capacity = [t-(4-m)*sum(a<t for a in A) for t in range(30)]
        if min(capacity)>=0:
            yield tuple(max(t for t,x in enumerate(capacity) if x<m*j)
                        for j in range(1,8))

def boxes(paths):
    """A bit corresponds to a principal down-set or up-set, shared by leaves."""
    corners = {}
    masks = []
    def mask(sign, items):
        out = 0
        for A in items:
            key = sign,A
            if key not in corners:
                corners[key] = 1 << len(corners)
            out |= corners[key]
        return out
    for _,path in paths:
        yes = [OUT,TAIL]+[PIVOTS[a] for a,take in path if take]
        no = [BAL]+[PIVOTS[a] for a,take in path if not take]
        no.extend(B for A in yes for B in forced_by(A))
        masks.append((mask(True,yes),mask(False,no)))
    tests = [[sum(bit for (down,A),bit in corners.items()
                  if (x<=A[j] if down else x>=A[j])) for x in GROUND] for j in range(7)]
    levels = [[0]*len(V) for _ in paths]
    ceilings = [W.copy() for _ in paths]
    jobs = [(lo,hi,p,n) for lo,hi,(p,n) in zip(levels,ceilings,masks)]
    # An occurrence in block j increments base-four digit j. No carries.
    code = [4**j for j,b in enumerate(SIZE) for _ in range(b)]
    index = {sum(u*4**j for j,u in enumerate(v)):i for i,v in enumerate(V)}
    assert len(index)==len(V)
    totals = [0]*len(V)
    bad_out = bad_tail = 0
    for A in combinations(GROUND,7):
        a,b,c,d,e,f,g = A
        i = index[code[a]+code[b]+code[c]+code[d]+code[e]+code[f]+code[g]]
        totals[i] += 1
        if a>=3 and any(x<y for x,y in zip(A,OUT)):
            bad_out += 1
        if g>=27 and any(x<y for x,y in zip(A,TAIL)):
            bad_tail += 1
        bits = tests[0][a]&tests[1][b]&tests[2][c]&tests[3][d]&tests[4][e]&tests[5][f]&tests[6][g]
        if bits:
            for lo,hi,p,n in jobs:
                if bits&p: hi[i] -= 1
                if bits&n: lo[i] += 1
                assert not (bits&p and bits&n)
    assert totals==W and (bad_out,bad_tail)==(2600,22897)
    return list(zip(levels,ceilings))

def earlier(i,j):
    return all(x>=y for x,y in zip(PREFIX[i],PREFIX[j]))

def forest(vertices, edges):
    """Test endpoint assignments for the uniform coupling in the paper."""
    n = len(vertices)
    assert 2<=n<=4 and len(edges)<n
    # Residual slack after paying for repetitions of vertex zero.
    slack = 0
    cap = []
    for j,b in enumerate(SIZE):
        room = slack-(4-n)*V[vertices[0]][j]
        assert room>=0
        cap.append(room)
        slack = room+b-sum(V[i][j] for i in vertices)
        assert slack>=0
    if not edges:
        return True
    choices = []
    for h in edges:
        pairs = []
        for u,v in combinations([i for i,a in enumerate(vertices) if earlier(h,a)],2):
            a,c = vertices[u],vertices[v]
            costs = []
            for j,w in enumerate(V[h]):
                old = PREFIX[h][j]-w
                p = max(0,PREFIX[a][j]-old)
                q = max(0,PREFIX[c][j]-old)
                need = max(0,p+q-w)
                assert need<=min(p,q) and p<=V[a][j] and q<=V[c][j]
                if need>cap[j]: break
                costs.append(need)
            else:
                pairs.append((u,v,costs))
        choices.append(pairs)
    for proposal in product(*choices):
        components = list(range(n))
        for u,v,_ in proposal:
            if components[u]==components[v]: break
            components = [components[u] if x==components[v] else x for x in components]
        else:
            if all(sum(load)<=limit for load,limit in zip(zip(*(e[2] for e in proposal)),cap)):
                return True
    return False

def decode(line):
    """Return h,b,I,J for h(b - sum_I z + sum_J z) <= 0."""
    op,*args = line.split()
    data = list(map(int,args))
    if op=='O':
        h,u,v = data
        assert 0<=u<len(V) and 0<=v<len(V) and earlier(v,u)
        return h,0,[u],[v]
    k,h,*idx = data
    assert all(0<=i<len(V) for i in idx)
    if op=='D':
        u,v,w = idx
        assert 1<=k<=3 and earlier(w,u) and earlier(w,v)
        ordered = sorted(EARLY[u]*k + EARLY[v]*(4-k))
        assert all(j<=x for j,x in enumerate(ordered))
        return h,1,[u,v],[w]
    assert op=='F' and 2<=k<=4 and k<=len(idx)<2*k
    assert forest(idx[:k],idx[k:])
    return h,1,idx[:k],idx[k:]

def evaluate(rows,lo,hi,d):
    coeff = [d*w for w in W]
    constant = -d*C(26,7)
    count = 0
    for line in rows:
        h,b,I,J = decode(line)
        assert h>0
        constant += b*h
        for i in I: coeff[i] -= h
        for j in J: coeff[j] += h
        count += 1
    # Exact minimization of the resulting linear form on the profile box.
    numerator = M*constant
    for w,l,r,c in zip(W,lo,hi,coeff):
        assert 0<=l<=r<=w
        numerator += c*(l if c>=0 else r)*(M//w)
    return count,numerator

def main():
    assert hashlib.sha256(TABLE.read_bytes()).hexdigest()==DIGEST
    assert C(29,7)-C(26,7)==902980 and C(27,7)==888030
    assert min(2*C(18,6),C(18,6)+2*C(18,5))-27131==8569
    assert C(21,7)//3+14950-27131==26579
    assert C(19,6)-1==27131 and 2*12181<C(19,6)
    assert C(29,2)*27*C(26,7)==7210803600
    assert C(24,7)>12181 and C(26,7)<875849 and C(27,7)-12181==875849
    assert all(len(A)==7 and tuple(sorted(set(A)))==A and 0<=A[0] and A[-1]<29
               for A in [OUT,TAIL,BAL,*PIVOTS.values()])
    assert all(j<=x for j,x in enumerate(sorted(BAL*4)))
    paths = list(leaves(TREE))
    assert [i for i,_ in paths]==list(range(1,13))
    assert sum(2**(len(PIVOTS)-len(path)) for _,path in paths)==2**11
    bounds = boxes(paths)
    raw = lzma.decompress(TABLE.read_bytes()).decode('ascii').split('leaf ')
    assert raw[0]=='' and len(raw)==13
    total=0
    for (i,path),(lo,hi),block in zip(paths,bounds,raw[1:]):
        lines = iter(block.splitlines())
        num,d = map(int,next(lines).split())
        assert i==num and d in (1,2)
        count,numerator = evaluate(lines,lo,hi,d)
        denominator = M*d
        q = -(-numerator//denominator)
        assert q>27131
        print(i, ' '.join(a+('+' if s else '-') for a,s in path),count,
              f'{numerator}/{denominator}',q,flush=True)
        total += count
    assert total==237039
    print(f'PASS | {total} rows | 12 leaves | shifted multi-exterior case on 29 points')

if __name__=='__main__':
    main()
