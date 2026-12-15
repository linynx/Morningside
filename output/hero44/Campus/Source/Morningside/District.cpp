#include "District.h"

#include "Misc/FileHelper.h"

bool FSurveyRoads::Load(const FString& Path)
{
    TArray<uint8> Raw;
    if (!FFileHelper::LoadFileToArray(Raw,*Path) || Raw.Num()<20 || FMemory::Memcmp(Raw.GetData(),"MSD2",4)) return false;
    const uint8* Ptr=Raw.GetData()+4;
    auto Read=[&](void* Dest,int32 Bytes){ FMemory::Memcpy(Dest,Ptr,Bytes); Ptr+=Bytes; };
    uint32 D[4]; Read(D,sizeof(D));
    const uint32 NX=D[0], NY=D[1], LabelCount=D[2], LinkCount=D[3];
    constexpr uint32 MaskSize=4096*512;
    if (NX<2 || NY<2 || NX>4096 || NY>4096 || LabelCount>2000 || LinkCount>100000 ||
        20+2*(NX+NY+NX*NY)+MaskSize+64*LabelCount+20*LinkCount!=uint32(Raw.Num())) return false;
    X.SetNumUninitialized(NX); Y.SetNumUninitialized(NY); Z.SetNumUninitialized(NX*NY);
    Read(X.GetData(),2*NX); Read(Y.GetData(),2*NY); Read(Z.GetData(),2*NX*NY);
    for (int32 I=1;I<X.Num();++I) if (X[I]<=X[I-1]) return false;
    for (int32 I=1;I<Y.Num();++I) if (Y[I]<=Y[I-1]) return false;
    const uint8* Packed=Ptr;
    Ptr+=MaskSize;
    for (uint32 I=0;I<LabelCount;++I)
    {
        char Label[65]={}; Read(Label,64);
        Names.Add(UTF8_TO_TCHAR(Label));
    }
    for (uint32 I=0;I<LinkCount;++I)
    {
        int32 Data[5]; Read(Data,sizeof(Data));
        if (!Names.IsValidIndex(Data[4])) return false;
        Links.Add({FVector2D(Data[0],Data[1])/10.,FVector2D(Data[2],Data[3])/10.,Data[4]});
    }
    Mask.Append(Packed,MaskSize);
    TArray<uint8> Overlay;
    if(!FFileHelper::LoadFileToArray(Overlay,*(Path+TEXT(".deck"))) || Overlay.Num()<12 ||
       FMemory::Memcmp(Overlay.GetData(),"113D",4))return false;
    Ptr=Overlay.GetData()+4;
    uint32 Sizes[2];Read(Sizes,8);
    const uint32 DX=Sizes[0],DY=Sizes[1];
    if(DX!=183 || DY!=19 || 12+4*(DX+DY+DX*DY)!=uint32(Overlay.Num()))return false;
    CrossX36.SetNumUninitialized(DX);
    CrossY36.SetNumUninitialized(DY);
    CrossZ36.SetNumUninitialized(DX*DY);
    Read(CrossX36.GetData(),DX*4);Read(CrossY36.GetData(),DY*4);Read(CrossZ36.GetData(),DX*DY*4);
    UE_LOG(LogTemp,Display,TEXT("113th wheel deck %d x %d"),CrossX36.Num(),CrossY36.Num());
    UE_LOG(LogTemp,Display,TEXT("District: %dx%d elevations | %d street segments | %d names"),X.Num(),Y.Num(),Links.Num(),Names.Num());
    return true;
}

// Reproduce the grid interpolation in avenue52.py. The old deck picked
// up a raised strip at the intersection. Wheel queries follow the same grade.
bool FSurveyRoads::Correct114()
{
    const int J=Y.IndexOfByKey(-176);
    if(J<0||J+7>=Y.Num()||Y[J+7]!=-162)return false;
    for(int T=1;T<7;++T)if(Y[J+T]!=-176+2*T)return false;
    for(int I=0;I<X.Num();++I)if(X[I]>=124&&X[I]<=170)
    {
        const int K=J*X.Num()+I;
        for(int T=1;T<7;++T)
            Z[K+T*X.Num()]=((7-T)*int(Z[K])+T*int(Z[K+7*X.Num()]))/7;
    }
    TArray<uint8> Raw;
    if(!FFileHelper::LoadFileToArray(Raw,*(FPaths::ProjectContentDir()/TEXT("Amsterdam52/Grade52.bin")))||
       Raw.Num()<8||FMemory::Memcmp(Raw.GetData(),"GR52",4))return false;
    uint32 Count=0;
    FMemory::Memcpy(&Count,Raw.GetData()+4,4);
    if(!Count||Count>4000||Raw.Num()!=8+int(Count)*6)return false;
    for(uint32 K=0;K<Count;++K)
    {
        int16 Entry[3];
        FMemory::Memcpy(Entry,Raw.GetData()+8+6*K,6);
        const int East=X.IndexOfByKey(Entry[0]),North=Y.IndexOfByKey(Entry[1]);
        if(East==INDEX_NONE||North==INDEX_NONE||Entry[0]<122||Entry[0]>158||Entry[1]< -162||Entry[1]> -80)return false;
        Z[North*X.Num()+East]=Entry[2];
    }
    UE_LOG(LogTemp,Display,TEXT("Grade52 samples=%u N134=%.1f N128=%.1f"),Count,Height(-13400.,14800.),Height(-12800.,14800.));
    return true;
}

double FSurveyRoads::Height(double North,double East) const
{
    auto Locate=[](const auto& Axis,double V,double& Fraction)
    {
        int32 L=0, H=Axis.Num()-1;
        while (H-L>1)
        {
            const int32 M=(L+H)/2;
            if (Axis[M]>V) H=M; else L=M;
        }
        Fraction=FMath::Clamp((V-Axis[L])/(Axis[H]-Axis[L]),0.,1.);
        return L;
    };
    if(!Heights38.IsEmpty()&&Park38(North,East)){
        const double G=East*.01-236.,H=North*.01+490.;
        const int32 I=FMath::FloorToInt(G),J=FMath::FloorToInt(H),K=I+303*J;
        const double S=G-I,T=H-J;
        return 100.*(S+T<=1.?Heights38[K]*(1.-S-T)+Heights38[K+1]*S+Heights38[K+303]*T :
            Heights38[K+304]*(S+T-1.)+Heights38[K+1]*(1.-T)+Heights38[K+303]*(1.-S));
    }
    double U,V;
    if(East>=14600.&&East<32800.&&North>=-25600.&&North< -24200. && !CrossZ36.IsEmpty())
    {
        const auto& H=CrossZ36;
        const int32 W=CrossX36.Num(), I=Locate(CrossX36,East*.01,U)+W*Locate(CrossY36,North*.01,V);
        return 100.*(U+V<=1. ? H[I]*(1.-U-V)+H[I+1]*U+H[I+W]*V:
            H[I+W+1]*(U+V-1)+H[I+1]*(1-V)+H[I+W]*(1.-U));
    }
    const int32 N=X.Num(), K=Locate(X,East*.01,U)+N*Locate(Y,North*.01,V);
    return U+V<=1. ? Z[K]*(1-U-V)+Z[K+1]*U+Z[K+N]*V :
        Z[K+N+1]*(U+V-1)+Z[K+1]*(1-V)+Z[K+N]*(1-U);
}

bool FSurveyRoads::Paved(double North,double East) const
{
    if(East>14700. && East<32700. && North>-25590. && North< -24215.)
        return North>= -25355. && North<= -24454.;
    const int32 I=FMath::FloorToInt(East*.02+.5)+2048, J=FMath::FloorToInt(North*.02+.5)+2048;
    if(uint32(I)>=4096 || uint32(J)>=4096)return false;
    const int Slot=J*512+(I>>3), Bit=128>>(I&7);
    if(Mask[Slot]&Bit)return true;
    // Two isolated half-metre raster gaps at W 111 St. Preserve the
    // median noses and sidewalk by requiring pavement on BOTH sides.
    return ((J==1221 && I>=1771 && I<=1795)||(J==1243 && I>=1736 && I<=1760))
        && (Mask[Slot-512]&Mask[Slot+512]&Bit);
}

bool FSurveyRoads::Room(const FVector& P,double Yaw) const
{
    const FVector F=FRotator(0,Yaw,0).Vector(), R(-F.Y,F.X,0);
    for (double A:{-226.,-145.,0.,145.,226.})
        for (double B:{-91.,0.,91.})
        {
            const FVector Q=P+F*A+R*B;
            if (!Paved(Q.X,Q.Y)) return false;
        }
    return true;
}

FTransform FSurveyRoads::Pose(FVector P,double Yaw) const
{
    const FVector F=FRotator(0,Yaw,0).Vector()*140., R(-F.Y*85./140.,F.X*85./140.,0.);
    auto Wheel=[&](const FVector& V){ return Height(V.X,V.Y); };
    const double FL=Wheel(P+F-R), FR=Wheel(P+F+R), BL=Wheel(P-F-R), BR=Wheel(P-F+R);
    P.Z=(FL+FR+BL+BR)*.25+2.5;
    return FTransform(FRotator(FMath::RadiansToDegrees(FMath::Atan2(FL+FR-BL-BR,560.)),
        Yaw,FMath::RadiansToDegrees(FMath::Atan2(FL+BL-FR-BR,340.))),P);
}

FString FSurveyRoads::Street(const FVector& P) const
{
    const FVector2D Here(P);
    int32 Selected=INDEX_NONE;
    double Best=2500.*2500.;
    for (const auto& Link:Links)
    {
        const auto Delta=Link.B-Link.A;
        const auto V=Here-Link.A;
        const double Dist=(V-Delta*FMath::Clamp((V|Delta)/FMath::Max(1.,Delta.SizeSquared()),0.,1.)).SizeSquared();
        if (Dist<Best) { Best=Dist; Selected=Link.Name; }
    }
    return Selected==INDEX_NONE ? FString() : Names[Selected];
}

int32 FSurveyRoads::Validate() const
{
    int32 Samples=0, Missed=0;
    for (const auto& Link:Links)
    {
        const FVector Delta(Link.B-Link.A,0);
        const int32 N=FMath::Max(1,FMath::CeilToInt(Delta.Size()/47.));
        for (int32 I=0;I<=N;++I)
        {
            const FVector At=FVector(Link.A,0)+Delta*(double(I)/N);
            if (!Room(At,Delta.Rotation().Yaw)) ++Missed;
            ++Samples;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("District: %d/%d centreline poses fit all 15 tyre and body probes"),Samples-Missed,Samples);
    return Missed;
}
