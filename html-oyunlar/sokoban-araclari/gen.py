import random,subprocess,sys,json,time
D=[(-1,0),(1,0),(0,-1),(0,1)]
def make_room(ri,ci,rng,nobs):
    R,C=ri+2,ci+2
    wall=[[r in(0,R-1) or c in(0,C-1) for c in range(C)] for r in range(R)]
    shapes=[(1,1),(1,2),(2,1),(2,2),(1,3),(3,1),(2,3),(3,2)]
    for _ in range(nobs):
        h,w=rng.choice(shapes);r0=rng.randint(1,R-1-h);c0=rng.randint(1,C-1-w)
        saved=[row[:] for row in wall]
        for r in range(r0,r0+h):
            for c in range(c0,c0+w):wall[r][c]=True
        if not connected(wall,R,C):wall=saved
    return wall,R,C
def floors(wall,R,C):return [(r,c) for r in range(R) for c in range(C) if not wall[r][c]]
def connected(wall,R,C):
    fl=floors(wall,R,C)
    if not fl:return False
    seen={fl[0]};st=[fl[0]]
    while st:
        r,c=st.pop()
        for dr,dc in D:
            n=(r+dr,c+dc)
            if not wall[n[0]][n[1]] and n not in seen:seen.add(n);st.append(n)
    return len(seen)==len(fl)
def grow_goals(wall,R,C,n,rng):
    fl=floors(wall,R,C);s=rng.choice(fl);G={s}
    while len(G)<n:
        fr=[(r+dr,c+dc) for r,c in G for dr,dc in D if not wall[r+dr][c+dc] and (r+dr,c+dc) not in G]
        if not fr:return None
        G.add(rng.choice(fr))
    return G
def reach(wall,boxes,p):
    seen={p};st=[p]
    while st:
        r,c=st.pop()
        for dr,dc in D:
            n=(r+dr,c+dc)
            if not wall[n[0]][n[1]] and n not in boxes and n not in seen:seen.add(n);st.append(n)
    return seen
def pull_scramble(wall,R,C,goals,K,rng):
    boxes=set(goals);fl=[f for f in floors(wall,R,C) if f not in boxes]
    if not fl:return None
    p=rng.choice(fl);last=None;glist=list(goals)
    def md(b):return min(abs(b[0]-g[0])+abs(b[1]-g[1]) for g in glist)
    for _ in range(K):
        rg=reach(wall,boxes,p);cands=[]
        for b in boxes:
            for d in D:
                q=(b[0]+d[0],b[1]+d[1]);qq=(q[0]+d[0],q[1]+d[1])
                if q in rg and not wall[qq[0]][qq[1]] and qq not in boxes:
                    nb=q  # kutu q'ya çekilir
                    if last and last==(nb,b):continue   # hemen geri alma
                    w=1+3*max(0,md(nb)-md(b))+(2 if last and last[0]!=b else 0)
                    cands.append((w,b,nb,qq))
        if not cands:break
        tot=sum(c[0] for c in cands);x=rng.random()*tot
        for w,b,nb,qq in cands:
            x-=w
            if x<=0:break
        boxes.remove(b);boxes.add(nb);p=qq;last=(b,nb)
    return boxes,p
def to_text(wall,R,C,goals,boxes,p):
    out=[]
    for r in range(R):
        s=''
        for c in range(C):
            q=(r,c)
            if wall[r][c]:s+='#'
            elif q in boxes and q in goals:s+='*'
            elif q in boxes:s+='$'
            elif q==p and q in goals:s+='+'
            elif q==p:s+='@'
            elif q in goals:s+='.'
            else:s+=' '
        out.append(s)
    return out
def solve(lines,maxn=400000,tl=4):
    o=subprocess.run(['./solver',str(maxn),str(tl)],input='\n'.join(lines),capture_output=True,text=True).stdout.split()
    if o and o[0]=='OPT':return int(o[1]),int(o[2])
    return None
if __name__=='__main__':
    seed=int(sys.argv[1]);dur=float(sys.argv[2]);out=sys.argv[3]
    rng=random.Random(seed);t0=time.time();pool=[];tried=0
    while time.time()-t0<dur:
        n=rng.choice([3,4,4,5,5,6,6,7]);ri=rng.randint(4,6);ci=rng.randint(5,7)
        wall,R,C=make_room(ri,ci,rng,rng.randint(3,7))
        fl=floors(wall,R,C)
        if len(fl)<n*3+4 or len(fl)>40:continue
        G=grow_goals(wall,R,C,n,rng)
        if not G:continue
        res=pull_scramble(wall,R,C,G,rng.randint(80,500),rng)
        if not res:continue
        boxes,p=res
        if len(boxes&G)>0:continue
        lines=to_text(wall,R,C,G,boxes,p)
        tried+=1;s=solve(lines,800000,4)
        if s and s[0]>=12 and s[1]/s[0]>=3:pool.append(dict(map=lines,opt=s[0],nodes=s[1],boxes=n))
        if tried%400==0:
            json.dump(pool,open(out,'w'));print(tried,len(pool),round(time.time()-t0),flush=True)
    json.dump(pool,open(out,'w'));print('bitti',tried,len(pool))
