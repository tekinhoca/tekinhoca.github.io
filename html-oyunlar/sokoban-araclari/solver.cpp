// Sokoban itme-optimal çözücü: A* + Macar atama alt sınırı + ölü kare + 2x2 kilitlenme budaması
#include <bits/stdc++.h>
using namespace std;
int R,C,N; vector<string> g; vector<char> wall; vector<int> goals, boxes0; int pl0;
vector<vector<int>> dist; // dist[goal][cell]
vector<char> dead;
const int INF=1000000;
int DR[4]={-1,1,0,0},DC[4]={0,0,-1,1};
inline bool freec(int r,int c){return r>=0&&r<R&&c>=0&&c<C&&!wall[r*C+c];}
int hungarian(const vector<vector<int>>&a){ // n x n, INF -> büyük
  int n=a.size(); vector<long long>u(n+1),v(n+1);vector<int>p(n+1),way(n+1);
  for(int i=1;i<=n;i++){p[0]=i;int j0=0;vector<long long>minv(n+1,LLONG_MAX);vector<char>used(n+1,0);
    do{used[j0]=1;int i0=p[j0],j1=0;long long d=LLONG_MAX;
      for(int j=1;j<=n;j++)if(!used[j]){long long cur=a[i0-1][j-1]-u[i0]-v[j];if(cur<minv[j]){minv[j]=cur;way[j]=j0;}if(minv[j]<d){d=minv[j];j1=j;}}
      for(int j=0;j<=n;j++){if(used[j]){u[p[j]]+=d;v[j]-=d;}else minv[j]-=d;}
      j0=j1;}while(p[j0]!=0);
    do{int j1=way[j0];p[j0]=p[j1];j0=j1;}while(j0);}
  long long cost=0;for(int j=1;j<=n;j++)cost+=a[p[j]-1][j-1];return (int)cost;}
int hval(const vector<int>&bx){int n=bx.size();vector<vector<int>>a(n,vector<int>(n));
  for(int i=0;i<n;i++){bool any=false;for(int j=0;j<n;j++){int d=dist[j][bx[i]];if(d>=INF)d=100000;else any=true;a[i][j]=d;}if(!any)return INF;}
  int h=hungarian(a);return h>=100000?INF:h;}
string key(const vector<int>&bx,int pl){string s;s.reserve(bx.size()+1);for(int b:bx)s.push_back((char)b);s.push_back((char)pl);return s;}
int normPl(const vector<int>&bx,int pl){ // oyuncunun ulaşabildiği en küçük hücre
  vector<char>isb(N,0);for(int b:bx)isb[b]=1;vector<char>seen(N,0);vector<int>st{pl};seen[pl]=1;int mn=pl;
  while(!st.empty()){int q=st.back();st.pop_back();mn=min(mn,q);int r=q/C,c=q%C;
    for(int d=0;d<4;d++){int nr=r+DR[d],nc=c+DC[d];if(!freec(nr,nc))continue;int n=nr*C+nc;if(isb[n]||seen[n])continue;seen[n]=1;st.push_back(n);}}
  return mn;}
bool frozen(const vector<char>&isb,const vector<char>&isg,int b){ // basit 2x2 kilitlenme
  int r=b/C,c=b%C;
  for(int dr=-1;dr<=0;dr++)for(int dc=-1;dc<=0;dc++){
    int cells[4]={(r+dr)*C+(c+dc),(r+dr)*C+(c+dc+1),(r+dr+1)*C+(c+dc),(r+dr+1)*C+(c+dc+1)};
    bool ok=true,anyOff=false;
    for(int k=0;k<4;k++){int rr=cells[k]/C,cc=cells[k]%C;int rowK=(r+dr)+(k/2),colK=(c+dc)+(k%2);
      if(rowK<0||rowK>=R||colK<0||colK>=C){ok=false;break;}
      int q=rowK*C+colK;if(wall[q])continue;if(isb[q]){if(!isg[q])anyOff=true;continue;}ok=false;break;}
    if(ok&&anyOff)return true;}
  return false;}
int main(int argc,char**argv){
  long long maxNodes=argc>1?atoll(argv[1]):3000000; double tl=argc>2?atof(argv[2]):20;
  string line;while(getline(cin,line)){if(line.empty())continue;g.push_back(line);} R=g.size();C=0;for(auto&s:g)C=max<int>(C,s.size());
  N=R*C;wall.assign(N,0);int pl=-1;vector<int>bx;
  for(int r=0;r<R;r++)for(int c=0;c<C;c++){char ch=c<(int)g[r].size()?g[r][c]:' ';int q=r*C+c;
    if(ch=='#')wall[q]=1;if(ch=='.'||ch=='+'||ch=='*')goals.push_back(q);if(ch=='$'||ch=='*')bx.push_back(q);if(ch=='@'||ch=='+')pl=q;}
  if(bx.size()!=goals.size()||pl<0){puts("FAIL bad");return 0;}
  int n=goals.size();dist.assign(n,vector<int>(N,INF));
  for(int gi=0;gi<n;gi++){queue<int>q;dist[gi][goals[gi]]=0;q.push(goals[gi]);
    while(!q.empty()){int b=q.front();q.pop();int r=b/C,c=b%C;
      for(int d=0;d<4;d++){int pr=r+DR[d],pc=c+DC[d],ppr=pr+DR[d],ppc=pc+DC[d];
        if(freec(pr,pc)&&freec(ppr,ppc)&&dist[gi][pr*C+pc]>=INF){dist[gi][pr*C+pc]=dist[gi][b]+1;q.push(pr*C+pc);}}}}
  dead.assign(N,1);for(int q=0;q<N;q++)for(int gi=0;gi<n;gi++)if(dist[gi][q]<INF)dead[q]=0;
  vector<char>isg(N,0);for(int q:goals)isg[q]=1;
  sort(bx.begin(),bx.end());
  int h0=hval(bx);if(h0>=INF){puts("FAIL dead");return 0;}
  unordered_map<string,int>best;
  typedef tuple<int,int,string> Node; // f, -g tie, key
  priority_queue<pair<pair<int,int>,string>,vector<pair<pair<int,int>,string>>,greater<>> pq;
  // durum: kutular+oyuncu; g'yi best'ten al
  int p0=normPl(bx,pl);string k0=key(bx,p0);best[k0]=0;pq.push({{h0,0},k0});
  long long nodes=0;auto t0=chrono::steady_clock::now();
  while(!pq.empty()){
    auto top=pq.top();pq.pop();string k=top.second;int f=top.first.first;
    int pn=(unsigned char)k.back();vector<int>bxs;for(size_t i=0;i+1<k.size();i++)bxs.push_back((unsigned char)k[i]);
    int gcur=best[k];
    if(f-hval(bxs)!=gcur&&0)continue;
    // bayat kayıt: f değeri g+h ile uyuşmalı
    {int hh=hval(bxs);if(f!=gcur+hh)continue;}
    nodes++;
    bool solved=true;for(int b:bxs)if(!isg[b]){solved=false;break;}
    if(solved){printf("OPT %d %lld\n",gcur,nodes);return 0;}
    if(nodes>maxNodes){printf("LIMIT %lld\n",nodes);return 0;}
    if((nodes&1023)==0){double el=chrono::duration<double>(chrono::steady_clock::now()-t0).count();if(el>tl){printf("LIMIT %lld\n",nodes);return 0;}}
    vector<char>isb(N,0);for(int b:bxs)isb[b]=1;
    vector<char>seen(N,0);vector<int>st{pn};seen[pn]=1;
    while(!st.empty()){int q=st.back();st.pop_back();int r=q/C,c=q%C;
      for(int d=0;d<4;d++){int nr=r+DR[d],nc=c+DC[d];if(!freec(nr,nc))continue;int m=nr*C+nc;if(isb[m]||seen[m])continue;seen[m]=1;st.push_back(m);}}
    for(size_t bi=0;bi<bxs.size();bi++){int b=bxs[bi];int r=b/C,c=b%C;
      for(int d=0;d<4;d++){int pr=r-DR[d],pc=c-DC[d],nr=r+DR[d],nc=c+DC[d];
        if(!freec(pr,pc)||!seen[pr*C+pc])continue;if(!freec(nr,nc))continue;int nb=nr*C+nc;if(isb[nb]||dead[nb])continue;
        vector<int>nbx=bxs;nbx[bi]=nb;
        vector<char>isb2=isb;isb2[b]=0;isb2[nb]=1;if(frozen(isb2,isg,nb))continue;
        int h=hval(nbx);if(h>=INF)continue;sort(nbx.begin(),nbx.end());
        int np=normPl(nbx,b);string nk=key(nbx,np);int ng=gcur+1;
        auto it=best.find(nk);if(it!=best.end()&&it->second<=ng)continue;best[nk]=ng;pq.push({{ng+h,-ng},nk});}}
  }
  puts("FAIL unsolvable");return 0;}
