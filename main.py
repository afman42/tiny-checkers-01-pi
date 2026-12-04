import os,json,urllib.request
q=[(2*(i%4)+i//4%2,i//4)for i in range(32)]
r={p:i for i,p in enumerate(q)}
s=[chr(97+x)+str(y+1)for x,y in q]
t=[[(r.get((x+dx,y+dy),-1),r.get((x+2*dx,y+2*dy),-1))for dx,dy in((-1,1),(1,1),(-1,-1),(1,-1))]for x,y in q]
def moves(b,c):
 a=[];z=[]
 def jump(v,i,p,path):
  hit=False
  ds=range(4)if p.isupper()else range(2)if c=='b'else range(2,4)
  for d in ds:
   m,n=t[i][d]
   if n<0 or m<0 or v[m]=='.'or v[m].lower()==c or v[n]!='.':continue
   w=list(v);w[i]=w[m]='.';king=p.islower()and n//4==(7 if c=='b'else 0);w[n]=p.upper()if king else p;w=''.join(w);u=path+s[n];hit=True
   if king:a.append((u,w,True))
   else:jump(w,n,p,u)
  if not hit and len(path)>2:a.append((path,v,True))
 for i,p in enumerate(b):
  if p!='.'and p.lower()==c:jump(b,i,p,s[i])
 if a:return a
 for i,p in enumerate(b):
  if p=='.'or p.lower()!=c:continue
  ds=range(4)if p.isupper()else range(2)if c=='b'else range(2,4)
  for d in ds:
   n=t[i][d][0]
   if n<0 or b[n]!='.':continue
   w=list(b);w[i]='.';w[n]=p.upper()if p.islower()and n//4==(7 if c=='b'else 0)else p;z.append((s[i]+s[n],''.join(w),False))
 return z

u=[];v=[]
for x,y in q:
 d=min(x,7-x)+min(y,7-y);u.append(100+3*y+2*d+(8 if y==0 else 0)+(9 if y==6 else 0));v.append(210+4*d)
w={'b':u,'w':u[::-1],'B':v,'W':v}
def score(b,c):
 z=0;m=[0,0]
 for i,p in enumerate(b):
  if p=='.':continue
  a=p.lower()=='b';h=w[p][i];m[not a]+=100 if p.islower()else 210
  ds=range(4)if p.isupper()else range(2)if a else range(2,4)
  for d in ds:
   n=t[i][d][0]
   if n>=0 and b[n]=='.':h+=2
  z+=h if a else-h
 z+=(m[0]-m[1])*40//max(1,sum(m))
 return (z if c=='b'else-z)+3
cap=6000;tab={};hist={};nodes=0;root=0
class Stop(Exception):pass
def search(b,c,quiet,depth,lo,hi,ply):
 global nodes
 nodes+=1
 if nodes>cap:raise Stop
 if quiet>=40 or root+ply>=400:return 0
 key=(b,c,quiet);old=tab.get(key);orig=lo
 if old and old[0]>=depth:
  val,flag=old[1:3]
  if flag==0 or flag==1 and val>=hi or flag==-1 and val<=lo:return val
 ms=moves(b,c)
 if not ms:return -10000+ply
 if depth<=0 and not ms[0][2]:return score(b,c)
 hint=old[3]if old else''
 ms.sort(key=lambda x:(x[0]==hint,len(x[0]),hist.get((c,x[0]),0)),reverse=True)
 best=-20000;bm=ms[0][0];other='w'if c=='b'else'b'
 for path,board,jump in ms:
  val=-search(board,other,0 if jump else quiet+1,depth-1,-hi,-lo,ply+1)
  if val>best:best,bm=val,path
  lo=max(lo,val)
  if lo>=hi:
   if not jump:hist[c,path]=hist.get((c,path),0)+max(1,depth)**2
   break
 if len(tab)<24000:tab[key]=(depth,best,1 if best>=hi else-1 if best<=orig else 0,bm)
 return best
def pick(pos,legal,plies=0):
 global nodes,root,tab,hist
 board,side,quiet=pos.split();quiet=int(quiet);nodes=0;root=plies;tab={};hist={};ms=moves(board,side)
 if len(ms)<2:
  m=ms[0][0]if ms else legal[0]
  return m if m in legal else legal[0]
 best=ms[0][0]
 try:
  for depth in range(1,65):
   search(board,side,quiet,depth,-20000,20000,0);best=tab[board,side,quiet][3]
 except Stop:pass
 return best if best in legal else legal[0]
def post(path,data):
 req=urllib.request.Request(os.environ['MAKEFUN_ENV_URL']+path,data=json.dumps(data).encode(),headers={'content-type':'application/json'})
 with urllib.request.urlopen(req,timeout=20)as res:return json.load(res)
def main():
 while True:
  g=post('/game',{})
  if g['status']=='done':break
  while g['status']=='your_move':
   move=pick(g['position'],g['legal_moves'],g['plies']);g=post('/move',{'game':g['game'],'move':move})
  print('game',g['game'],g['outcome'],g['reason'],flush=True)
 print('done:',g.get('wins'),g.get('draws'),g.get('losses'),flush=True)
if __name__=='__main__':main()
