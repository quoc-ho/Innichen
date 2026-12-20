// Compare raster topologies at four opacity thresholds, including fractional origins.
#include <ft2build.h>
#include FT_FREETYPE_H
#include <algorithm>
#include <cstdint>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <array>
#include <vector>
#include <fstream>
using namespace std;
struct Row {
 long long n=0,blank=0; double ink=0,ink2=0,sq=0;
 array<long long,4> feather{},solid{},islands{},extra{},holes{},closed{};
 void add(const FT_Bitmap &b, int comps,int eyes,double size){
  int w=b.width,h=b.rows;
  int mass=0,sum2=0;
  if(w*h>6400 || w>120 || h>120){fprintf(stderr,"glyph too large\n");exit(8);}
  for(int j=0;j<h;j++){ auto q=b.buffer+j*b.pitch;for(int x=0;x<w;x++){mass+=q[x];sum2+=q[x]*q[x];}}
  n++;if(!mass)blank++;
  double m=mass/(255.0*size*size);
  ink+=m;ink2+=m*m;sq+=sum2/(255.*max(1,mass));
  // Streaming, run-length connected components. Dark pixels connect at corners,
  // white pixels connect on shared edges. Run labels use union-find.
  for(int k=0;k<4;k++){
   int cut=48+32*k;
   int label[124][2]={},par[6406];int top=1;par[1]=1;
   int number[2]={0,0};
   auto root=[&](int t){while(par[t]!=t){par[t]=par[par[t]];t=par[t];}return t;};
   auto join=[&](int a,int b,int val){
    if(b<1)return a;
    if(!a)return b;
    int u=root(a),v=root(b);
    if(u!=v){par[max(u,v)]=min(u,v);number[val]--;}
    return min(u,v);
   };
   for(int y=0;y<h;y++){
    auto p=b.buffer+y*b.pitch;
    int t=y&1;int u=t^1;
    for(int x=0;x<w;){
     int v=p[x]>=cut;
     int end=x+1;while(end<w&&(p[end]>=cut)==v)end++;
     int l=(!v&&(!x||end==w||y==0||y==h-1));
     if(y){
      int a=max(0,x-v),z=min(w,end+v);
      for(int i=a;i<z;i++)if((p[i-b.pitch]>=cut)==v)l=join(l,label[i][u],v);
     }
     if(!l){l=++top;par[l]=l;number[v]++;}
     for(int i=x;i<end;i++) label[i][t]=l;
     x=end;
    }
   }
   feather[k]+=number[1]==0;solid[k]+=number[1]<comps;
   islands[k]+=number[1]>comps;extra[k]+=max(0,number[1]-comps);
   holes[k]+=number[0]<eyes;closed[k]+=number[0]>eyes;
  }
 }
 void print(int gid,int mode,int band){
  double m=ink/n;
  printf("%d,%d,%d,%lld,%lld,%.9g,%.8g,%.8g",gid,mode,band,n,blank,m,sqrt(max(0.,ink2/n-m*m)),sq/n);
  for(int j=0;j<4;j++)printf(",%lld,%lld,%lld,%lld,%lld,%lld",feather[j],solid[j],islands[j],extra[j],holes[j],closed[j]);
  puts("");*this={};
 }
};
int main(int argc,char **argv){
 if(argc<9)return 1;
 FT_Library lib;FT_Face f;
 if(FT_Init_FreeType(&lib)||FT_New_Face(lib,argv[1],0,&f))return 2;
 int nx=atoi(argv[3]), ny=atoi(argv[4]), step=atoi(argv[5]), first=atoi(argv[6]),last=atoi(argv[7]);
 int flags[]={FT_LOAD_DEFAULT,FT_LOAD_TARGET_LIGHT,FT_LOAD_NO_HINTING,FT_LOAD_FORCE_AUTOHINT};
 struct Item{int id,components,eyes;Row r;};vector<Item> it;Item t;
 ifstream fin(argv[2]);while(fin>>t.id>>t.components>>t.eyes)it.push_back(t);
 printf("gid,mode,band,n,blank,ink,sd,edge");
 for(int k=48;k<=144;k+=32)printf(",lost%d,merge%d,split%d,extra%d,fill%d,seal%d",k,k,k,k,k,k);puts("");
 for(auto ch:string(argv[8])){
  int i=ch-'0';
  for(int sz=first; sz<=last; sz+=step){
   if(FT_Set_Char_Size(f,0,sz,72,72))return 3;
   for(auto &el:it){
    for(int u=0;u<nx;u++)for(int v=0;v<ny;v++){
     FT_Vector dv={u*64L/nx,v*64L/ny};FT_Set_Transform(f,nullptr,&dv);
     if(FT_Load_Glyph(f,el.id,FT_LOAD_NO_BITMAP|FT_LOAD_RENDER|flags[i]))return 4;
     el.r.add(f->glyph->bitmap,el.components,el.eyes,sz/64.);
    }
    if((sz+step)/64!=sz/64||sz+step>last)el.r.print(el.id,i,sz/64);
   }
   if((sz+step)/64!=sz/64||sz+step>last){fflush(stdout);fprintf(stderr,"%d %d\n",i,sz/64);}
  }
 }
 return 0;
}
