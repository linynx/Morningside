// A static, diffuse radiance cache for the campus. XYZ in campus metres.
// Rasterise all triangles orthographically down their dominant axes, then
// integrate incoming light with discrete ordinates. Each of the 30 sweeps
// upwinds the last slice bilinearly. Walls stop the ray, leaves partly pass
// it. Iterate surface exitance to include multiple Lambertian interreflections.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>
#include <thread>
#include <cassert>
using namespace std;
struct V {
    float x,y,z;
    float &operator[](int i){return i==0?x:i==1?y:z;}
    V operator+(V p)const{return {x+p.x,y+p.y,z+p.z};}
    V operator-(V p)const{return {x-p.x,y-p.y,z-p.z};}
    V operator*(V p)const{return {x*p.x,y*p.y,z*p.z};}
    V operator*(float s)const{return {x*s,y*s,z*s};}
    V cross(V p)const{return {y*p.z-z*p.y,z*p.x-x*p.z,x*p.y-y*p.x};}
    float dot(V p)const{return x*p.x+y*p.y+z*p.z;}
    V unit()const{return *this*(1.f/sqrtf(dot(*this)+1e-18f));}
    float grey()const{return x*.25f+y*.6f+z*.15f;}
};
struct Triangle {V a,b,c,reflectance,luminaire;float opacity;};
struct Cell {V color,light;float alpha;};
struct Flux {V color;float vertical;};
struct Volume {
    int dim[3],stride[3],size;
    float pitch;
    bool emittersOnly=false;
    V lo;
    vector<Cell> matter;
    vector<float> sunlight;
    vector<Flux> field;
    void raster(Triangle t){
        V A=(t.a-lo)*(1.f/pitch),B=(t.b-lo)*(1.f/pitch),C=(t.c-lo)*(1.f/pitch);
        V e=B-A,f=C-A,n=e.cross(f);
        int k=fabsf(n.x)>fabsf(n.y)?0:1;
        if(fabsf(n[k])<fabsf(n.z))k=2;
        if(fabsf(n[k])<1.e-7f)return;
        int i=(k+1)%3,j=(k+2)%3;
        auto start=[&](int d){return max(0,int(floorf(min({A[d],B[d],C[d]}))));};
        auto end=[&](int d){return min(dim[d]-1,int(floorf(max({A[d],B[d],C[d]}))));};
        if(start(k)>end(k))return;
        // Let narrow lamps survive on the two finest grids.
        bool emissive=t.luminaire.y>0;
        float margin=emissive?.12f:0.f;
        float area=abs(n[k]);
        for(int x=start(i);x<=end(i);x++)for(int y=start(j);y<=end(j);y++){
            float u=((x+.5f-A[i])*f[j]-(y+.5f-A[j])*f[i])/n[k];
            float v=((y+.5f-A[j])*e[i]-(x+.5f-A[i])*e[j])/n[k];
            if(u < -margin||v < -margin||u+v>1+margin){
                if(!(emissive && pitch<.3f && area<.8f))continue;
            }
            int z=int(floorf(A[k]+u*e[k]+v*f[k]));
            if(z<0||z>=dim[k])continue;
            auto& c=matter[x*stride[i]+y*stride[j]+z*stride[k]];
            if(c.light.y<=t.luminaire.y && (emissive || c.alpha<=t.opacity))
                c={t.reflectance,t.luminaire,t.opacity};
        }
    }
    void sweep(int d,int step,float sx,float sy,vector<Flux>& out,bool direct=false){
        int i=(d+1)%3,j=(d+2)%3,w=dim[i],h=dim[j],W=w+2;
        V ray{};ray[d]=step;ray[i]=sx;ray[j]=sy;ray=ray.unit();
        float height=max(0.f,ray.z);
        V sky=V{.24,.326,.463}*(.81f+height*.45f);
        if(ray.z<0)sky=V{.176,.140,.110};
        if(direct)sky={1,1,1};
        if(emittersOnly)sky={0,0,0};
        vector<V> prev(W*(h+2),sky),next=prev;
        int di=sx>=0?1:-1,dj=sy>=0?W:-W;
        float a=fabsf(sx),b=fabsf(sy);
        for(int t=0;t<dim[d];t++){
            int base=(step>0?dim[d]-1-t:t)*stride[d];
            for(int y=0;y<h;y++)for(int x=0;x<w;x++){
                int p=base+x*stride[i]+y*stride[j],r=x+1+(y+1)*W;
                auto &cell=matter[p];
                V L=prev[r]*((1-a)*(1-b))+prev[r+di]*(a*(1-b))+
                    prev[r+dj]*((1-a)*b)+prev[r+di+dj]*(a*b);
                if(direct){
                    sunlight[p]=L.x;
                    next[r]=L*(1-cell.alpha);continue;
                }
                if(cell.alpha>0){
                    // Incoming flux on the *visible* side, biased toward the receiver.
                    int q=p-step*stride[d];
                    if((t<dim[d]-1)){
                        V indirect=field[q].color;
                        V sun=V{1.74,1.13,.66}*(sunlight[p]*max(0.f,-ray.dot(V{-.74f,-.55f,.387f})));
                        V exitance=cell.light+cell.color*(indirect+sun);
                        L=L*(1-cell.alpha)+exitance*cell.alpha;
                    }else L=cell.light+cell.color*(field[p].color+sky*.15f);
                }
                next[r]=L;
                out[p].color=out[p].color+L;
                out[p].vertical+=L.grey()*ray.z;
            }
            swap(prev,next);
        }
    }
    void bake(FILE* file,FILE* dest){
        fread(dim,sizeof(int),3,file);fread(&pitch,4,1,file);fread(&lo,sizeof(V),1,file);
        stride[0]=1;stride[1]=dim[0];stride[2]=dim[0]*dim[1];size=stride[2]*dim[2];
        matter.resize(size);sunlight.resize(size);field.resize(size);
        Triangle tri;
        while(fread(&tri,sizeof(tri),1,file)==1)raster(tri);
        fprintf(stderr,"cache %d × %d × %d  %.3f m\n",dim[0],dim[1],dim[2],pitch);
        if(!emittersOnly)sweep(0,-1,-.59/.79,.414/.79,field,true);
        array<vector<Flux>,6> sums;
        for(int bounce=0;bounce<4;bounce++){
            array<thread,6> workers;
            for(int n=0;n<6;++n)workers[n]=thread([&,n](){
                auto &sum=sums[n];sum.assign(size,Flux{});
                int d=n/2,k=n%2?1:-1;
                sweep(d,k,0,0,sum);
                for(float x:{-.565f,.565f})for(float y:{-.565f,.565f})sweep(d,k,x,y,sum);
            });
            for(auto& t:workers)t.join();
            float energy=0;
            for(int p=0;p<size;p++){
                V L{};float m=0;
                for(auto &set:sums){L=L+set[p].color;m+=set[p].vertical;}
                field[p]={L*(1.f/30),m/30.f};energy+=field[p].color.grey();
            }
            fprintf(stderr,"  pass %d mean RGB intensity %.5f\n",bounce+1,energy/size);
        }
        // Cross-bilateral smoothing suppresses angular banding without carrying
        // a bright window straight through the solid backing into the next room.
        auto &scratch=sums[0];
        int passes=pitch<.6f?5:2;
        for(int rep=0;rep<passes;rep++)for(int axis=0;axis<3;axis++){
            for(int p=0;p<size;p++){
                int coord=p/stride[axis]%dim[axis];
                auto avg=field[p];float total=1;
                for(int step:{-1,1}){
                    if(coord+step<0 || coord+step>=dim[axis])continue;
                    int q=p+step*stride[axis];
                    float w=matter[p].alpha==matter[q].alpha?.76f:.135f;
                    if(matter[q].light.y>0)w=.035f;
                    avg.color=avg.color+field[q].color*w;
                    avg.vertical+=w*field[q].vertical;
                    total+=w;
                }
                scratch[p]={avg.color*(1.f/total),avg.vertical/total};
            }
            field.swap(scratch);
        }
        // Quantize the mean radiance, plus colour temperature and vertical
        // first moment. Keep channels planar for gzip and filter only after decode.
        vector<unsigned char> bytes(size*2);
        for(int p=0;p<size;p++){
            auto L=field[p].color;
            float Y=L.grey(),warm=(L.x-L.z)/(Y+.032f),grad=2*field[p].vertical/(Y+.04f);
            bytes[p]=int(clamp(roundf(188*sqrtf(Y)),0.f,255.f));
            bytes[p+size]=int(clamp(roundf(warm*9+6),0.f,15.f))*16+
                          int(clamp(roundf(grad*6+7),0.f,15.f));
        }
        fwrite(bytes.data(),1,bytes.size(),dest);
    }
};
int main(int argc,char**argv){
    static_assert(sizeof(Triangle)==64);
    const bool lamp=argc>1&&strcmp(argv[1],"--emitters")==0;
    for(int n=lamp?2:1;n+1<argc;n+=2){
        FILE *in=fopen(argv[n],"rb"),*out=fopen(argv[n+1],"wb");
        if(!in||!out)return 2;
        Volume v;v.emittersOnly=lamp;v.bake(in,out);fclose(in);fclose(out);
    }
}
