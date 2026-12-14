// Re-project the actual millimetre mesh into equal solid-angle sky directions.
// Rows use no backface culling: cornices, dormers and glass keep their shadows.
// This is a finite-resolution sky visibility estimate, never a run-time pass.
#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdint>
struct Point {
    float x,y,z;
    float dot(Point q) const {return x*q.x+y*q.y+z*q.z;}
};
using namespace std;
extern "C" void exposure32(const Point *geo,int n,const int32_t *faces,int count,
                            float *output,int size,float pitch,int samples){
    const float center=size*.5f,scale=1.f/pitch;
    vector<Point> projected(n);
    vector<float> sky(n,0),depth(size*size);
    float total=0;
    for(int j=0;j<samples;j++){
        const float a=j*2.3999632297f+.156f,z=(j+.5f)/samples,h=sqrtf(1.f-z*z);
        const float c=cosf(a),s=sinf(a),intensity=.67f+.33f*z;
        total+=intensity;
        const Point right{-s,c,0},up{-c*z,-s*z,h},dir{h*c,h*s,z};
        fill(depth.begin(),depth.end(),-1.e9f);
        for(int i=0;i<n;i++){
            const auto &p=geo[i];
            projected[i]={right.dot(p)*scale+center,up.dot(p)*scale+center,dir.dot(p)};
        }
        for(int i=0;i<3*count;i+=3){
            const Point &a=projected[faces[i]],&b=projected[faces[i+1]],&c=projected[faces[i+2]];
            const float dx=b.x-a.x,dy=b.y-a.y,ex=c.x-a.x,ey=c.y-a.y,det=dx*ey-ex*dy;
            if(fabsf(det)<.012f)continue;
            const int x0=max(0,(int)ceilf(min({a.x,b.x,c.x}))),x1=min(size-1,(int)floorf(max({a.x,b.x,c.x})));
            const int y0=max(0,(int)ceilf(min({a.y,b.y,c.y}))),y1=min(size-1,(int)floorf(max({a.y,b.y,c.y})));
            if(x0>x1||y0>y1)continue;
            // Barycentric coverage at the centre of each depth sample.
            const float U=ey/det,V=-dy/det;
            for(int y=y0;y<=y1;y++){
                float l=((x0-a.x)*ey-(y-a.y)*ex)/det,m=(dx*(y-a.y)-(x0-a.x)*dy)/det;
                for(int x=x0;x<=x1;x++,l+=U,m+=V)if(l>=0&&m>=0&&l+m<=1){
                    float &d=depth[y*size+x];
                    d=max(d,a.z+(b.z-a.z)*l+(c.z-a.z)*m);
                }
            }
        }
        for(int i=0;i<n;i++){
            const Point &p=projected[i];
            const int x=(int)(p.x+.5f),y=(int)(p.y+.5f);
            if(x<0||x>=size||y<0||y>=size)continue;
            const float gap=(depth[y*size+x]-p.z)/pitch;
            sky[i]+=intensity*clamp((2.65f-gap)/1.5f,0.f,1.f);
        }
    }
    for(int i=0;i<n;i++)output[i]=sky[i]/total;
}
