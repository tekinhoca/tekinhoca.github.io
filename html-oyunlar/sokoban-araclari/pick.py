import json,re,math,itertools
h=open('/mnt/user-data/uploads/sokoban.html',encoding='utf-8').read()
js=re.search(r'<script>(.*)</script>',h,re.S).group(1)
raw=re.search(r'const LEVELS_RAW=\[(.*?)\n\];',js,re.S).group(1)
old=[re.findall(r'"([^"]*)"',m.group(1)) for m in re.finditer(r'\[((?:"[^"]*",?\s*)+)\]',raw)]
old_res={int(a):int(b.split()[1]) for a,b,_ in json.load(open('old_res.json'))}
drop={3,12,17}
old[21]=['##########','#   @    #','# $$$    #','#        #','# $$$$   #','# .......#','##########']
base=[]
for i,L in enumerate(old,1):
    if i in drop:continue
    t=''.join(L);base.append((i,L,t.count('$')+t.count('*'),old_res[i]))
base.sort(key=lambda x:(x[2],x[3],x[0]))
def grid(L):
    C=max(map(len,L));return [[(r[c] if c<len(r) else ' ') for c in range(C)] for r in L]
def nrm(ch):return {'@':' ','+':'.'}.get(ch,ch)
def syms(g):
    g=[[nrm(c) for c in r] for r in g];out=[]
    for _ in range(2):
        for _ in range(4):
            g=[list(r) for r in zip(*g[::-1])];out.append(g)
        g=[r[::-1] for r in g]
    return out
def sim(a,b):
    best=0
    for s in syms(b):
        if len(s)!=len(a) or len(s[0])!=len(a[0]):continue
        inter=uni=0
        for i in range(1,len(a)-1):
            for j in range(1,len(a[0])-1):
                x=nrm(a[i][j]);y=s[i][j]
                if x!=' ' or y!=' ':
                    uni+=1
                    if x==y:inter+=1
        best=max(best,inter/uni if uni else 0)
    return best
pool=json.load(open('pool_big.json'))+json.load(open('pool2.json'))+json.load(open('pool_climb.json'))
seen=set();uniq=[]
for x in pool:
    k='|'.join(x['map'])
    if k in seen:continue
    seen.add(k);uniq.append(x)
for x in uniq:x['score']=x['opt']+4*math.log10(max(10,x['nodes']))
def good(x):
    m=x['map'];t=''.join(m)
    floor=len(t)-t.count('#')
    return floor<=38 and len(m[0])<=9 and len(m)<=8
tiers=[('Orta',lambda x:x['boxes'] in(3,4) and 13<=x['opt']<=20 and x['nodes']>=60,12),
       ('Zor',lambda x:x['boxes'] in(4,5,6) and 20<=x['opt']<=34 and x['nodes']>=1500,12),
       ('Usta',lambda x:x['boxes']>=4 and x['opt']>=32 and x['nodes']>=2500,9)]
chosen=[];G=[grid(L) for _,L,_,_ in base]
packs=[]
for name,f,n in tiers:
    c=[x for x in uniq if f(x) and good(x)]
    c.sort(key=lambda x:-x['score'] if name=='Usta' else x['score'])
    # çeşitlilik için: skorları eşit aralıklarla örnekle, benzerlik kontrolü yap
    pick=[]
    cand=sorted(c,key=lambda x:x['score'])
    step=max(1,len(cand)//(n*3))
    order=cand[::step]+cand
    for x in order:
        g=grid(x['map'])
        if any(sim(g,gg)>=0.62 for gg in G):continue
        pick.append(x);G.append(g)
        if len(pick)>=n:break
    pick.sort(key=lambda x:x['score'])
    print(name,'adaylar',len(c),'seçilen',len(pick),[ (x['opt'],x['nodes']) for x in pick])
    packs.append((name,pick))
out=[{'n':'Başlangıç','l':[['|'.join(L),op] for _,L,_,op in base]}]
for name,pick in packs:out.append({'n':name,'l':[['|'.join(x['map']),x['opt']] for x in pick]})
json.dump(out,open('packs.json','w'),ensure_ascii=False)
print('toplam',sum(len(p['l']) for p in out))
for name,pick in []:
    for x in pick[:1]+pick[-1:]:
        print(name,x['opt'],x['nodes'],x['boxes']);print('\n'.join(x['map']));print()
