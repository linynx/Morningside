#pragma once
#include "CoreMinimal.h"

// Centimetres in the station frame. +X uptown, +Y east, Z=0 at 116 St.
// Ends are estimated from OSM platform outlines and a 158 m working length.
// Only the street landings have laser returns. No engineering profile is implied.
namespace Line49
{
constexpr double Columbia=-2832., Cathedral=-48318., Half=7900., Pitch=1560.;
constexpr double EndA=Columbia-Half,EndB=Cathedral+Half,Length=Columbia-Cathedral;
constexpr double Radius=365.,Edge=506.;
constexpr double Landing=1.5;
inline FVector Offset(){return FVector(Cathedral,-110.,-520.);}
inline FVector World(){return FVector(0,-14100,-800);}
inline double Blend(double X)
{
    // Short vertical curves at the ends of a constant grade. Platforms are level.
    const double T=FMath::Clamp((EndA-X)/(EndA-EndB),0.,1.);
    constexpr double Ease=.19;
    if(T<Ease)return T*T/(2.*Ease*(1.-Ease));
    if(T>1.-Ease)return 1.-(1.-T)*(1.-T)/(2.*Ease*(1.-Ease));
    return (T-Ease*.5)/(1.-Ease);
}
inline FVector Section(double X)
{
    const double U=Blend(X);
    return FVector(X,-110.*U,-520.*U);
}
inline double Center(int Stop){return Stop==0?Columbia:Cathedral;}
inline int Dir(int Track){return Track==0?1:-1;}
inline double BodyX(int I){return (4.5-I)*Pitch;}
inline bool FullCab(int I,double S){return I%5==(S>0.?0:4);}
inline bool OnPlatform(FVector Local)
{
    return FMath::Min(FMath::Abs(Local.X-Columbia),FMath::Abs(Local.X-Cathedral))<Half&&
        FMath::Abs(Local.Z-Section(Local.X).Z)<174.&&FMath::Abs(Local.Y-Section(Local.X).Y)<1040.;
}
}
