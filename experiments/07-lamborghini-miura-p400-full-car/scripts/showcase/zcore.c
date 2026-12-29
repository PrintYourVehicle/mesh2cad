// zbuffer: returns tri id and barycentrics per pixel
#include <math.h>
void zb(int nt,const int*T,const double*S,int W,int H,int*id,float*b,float*z){
 for(int t=0;t<nt;t++){const double*A=S+3*T[3*t],*B=S+3*T[3*t+1],*C=S+3*T[3*t+2];
  if(A[2]<=1||B[2]<=1||C[2]<=1)continue;
  double x0=fmin(A[0],fmin(B[0],C[0])),x1=fmax(A[0],fmax(B[0],C[0])),y0=fmin(A[1],fmin(B[1],C[1])),y1=fmax(A[1],fmax(B[1],C[1]));
  int X0=fmax(0,floor(x0)),X1=fmin(W-1,ceil(x1)),Y0=fmax(0,floor(y0)),Y1=fmin(H-1,ceil(y1));
  double d=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1]); if(fabs(d)<1e-12)continue;
  for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){double px=x+.5,py=y+.5;
   double w0=((B[1]-C[1])*(px-C[0])+(C[0]-B[0])*(py-C[1]))/d,w1=((C[1]-A[1])*(px-C[0])+(A[0]-C[0])*(py-C[1]))/d,w2=1-w0-w1;
   if(w0<-1e-6||w1<-1e-6||w2<-1e-6)continue;
   double iz=w0/A[2]+w1/B[2]+w2/C[2],zz=1/iz;int k=y*W+x;if(zz>=z[k])continue;z[k]=zz;id[k]=t;b[2*k]=w0/A[2]*zz;b[2*k+1]=w1/B[2]*zz;}}}
