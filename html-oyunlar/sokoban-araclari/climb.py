import json,random,math,time,sys
from gen import *
def parse(lines):
    R=len(lines);C=max(map(len,lines));wall=[[True]*C for _ in range(R)];goals=set();boxes=set();p=None
    for r in range(R):
        for c in range(C):
            ch=lines[r][c] if c<len(lines[r]) else '#'
            wall[r][c]=(ch=='#')
            if ch in '.+*':goals.add((r,c))
            if ch in '$*':boxes.add((r,c))
            if ch in '@+':p=(r,c)
    return wall,R,C,goals,boxes,p
def pull_more(wall,R,C,goals,boxes,p,K,rng):
    boxes=set(boxes);last=None;glist=list(goals)
    def md(b):return min(abs(b[0]-g[0])+abs(b[1]-g[1]) for g in glist)
    for _ in range(K):
        rg=reach(wall,boxes,p);cands=[]
        for b in boxes:
            for d in D:
                q=(b[0]+d[0],b[1]+d[1]);qq=(q[0]+d[0],q[1]+d[1])
                if q in rg and not wall[qq[0]][qq[1]] and qq not in boxes:
                    if last and last==(q,b):continue
                    w=1+3*max(0,md(q)-md(b))+(2 if last and last[0]!=b else 0);cands.append((w,b,q,qq))
        if not cands:break
        tot=sum(c[0] for c in cands);x=rng.random()*tot
        for w,b,nb,qq in cands:
            x-=w
            if x<=0:break
        boxes.remove(b);boxes.add(nb);p=qq;last=(b,nb)
    return boxes,p
rng=random.Random(int(sys.argv[1]));dur=float(sys.argv[2]);t0=time.time()
pool=json.load(open('pool_big.json'))+json.load(open('pool2.json'))
for x in pool:x['score']=x['opt']+4*math.log10(max(10,x['nodes']))
pop=sorted([x for x in pool if x['boxes']>=4 and x['opt']>=18],key=lambda x:-x['score'])[:60]
seen={'|'.join(x['map']) for x in pop};added=0;tried=0
while time.time()-t0<dur:
    par=rng.choice(pop[:40]);wall,R,C,goals,boxes,p=parse(par['map'])
    nb,np_=pull_more(wall,R,C,goals,boxes,p,rng.randint(4,40),rng)
    if nb&goals and len(nb&goals)>0:continue
    lines=to_text(wall,R,C,goals,nb,np_);k='|'.join(lines)
    if k in seen:continue
    seen.add(k);tried+=1;s=solve(lines,900000,4)
    if not s:continue
    c=dict(map=lines,opt=s[0],nodes=s[1],boxes=par['boxes'],score=s[0]+4*math.log10(max(10,s[1])))
    if c['score']>=par['score']*0.97:
        pop.append(c);added+=1
        pop=sorted(pop,key=lambda x:-x['score'])[:90]
json.dump(pop,open('pool_climb.json','w'))
print('denenen',tried,'eklenen',added,'en iyi',[(x['opt'],x['nodes']) for x in pop[:8]])
