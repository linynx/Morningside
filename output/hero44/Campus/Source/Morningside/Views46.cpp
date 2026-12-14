#include "Campus.h"
#include "UnrealClient.h"
#include "Misc/CommandLine.h"

// Repeatable survey in the gameplay renderer. All distances below are metres
// in the source model (east, uptown, height). Camera zero is the player view.
void AVisitor::Observe46(int32 Frame)
{
    if(Frame<0)return;
    struct FView {const TCHAR* Name; FVector Eye, Aim; float Lens; double Hour;};
    static const FView Points[]={
        {TEXT("spawn"), {}, {}, 0.f, 14.67},
        {TEXT("front"), {0,21.3,4.27}, {0,71.3,15.1}, 64.f, 14.67},
        {TEXT("bond"), {4.4,24.3,4.18}, {0,30.4,2.57}, 78.f, 14.67},
        {TEXT("dedication"), {.02,32.73,4.36}, {0,34.95,2.79}, 66.f, 14.67},
        {TEXT("doors"), {.13,70.72,10.63}, {0,76.53,11.65}, 63.f, 14.67},
        {TEXT("sprig"), {-46.72,1.80,2.40}, {-50.38,3.53,4.20}, 72.f, 14.67},
        {TEXT("cherry"), {-30.1,1.55,2.67}, {-41.9,5.4,5.43}, 67.f, 14.67},
        {TEXT("steps"), {-8.9,39.46,4.05}, {-4.1,45.2,4.18}, 69.f, 14.67},
        {TEXT("wing"), {14.9,39.7,4.41}, {21.2,45.62,5.68}, 76.f, 14.67},
        {TEXT("garden"), {16,53.14,7.38}, {19.8,56.24,7.29}, 71.f, 14.67},
        {TEXT("portico"), {-8.43,62.97,8.05}, {-4.1,76.7,14.06}, 80.f, 14.67},
        {TEXT("frieze"), {1.15,51.85,10.6}, {0,71.32,22.45}, 68.f, 14.67},
        {TEXT("walk"), {-11.43,0,1.62}, {-52,0,2.87}, 76.f, 14.67},
        {TEXT("terrace"), {-12.8,54.1,7.44}, {-30.9,63.2,11.6}, 79.f, 14.67},
        {TEXT("axis"), {4.16,59.4,7.69}, {-3,0,4.50}, 71.f, 14.67},
        {TEXT("overlook"), {3,66,25}, {0,30,2.65}, 84.f, 14.67},
        {TEXT("afternoon"), {-16.9,28.7,4.36}, {-3.1,59,11.74}, 76.f, 16.95},
        {TEXT("evening"), {10,35.85,4.53}, {0,61,11.18}, 78.f, 18.64},
        {TEXT("night"), {0,21.3,4.27}, {0,71.3,15.1}, 64.f, 20.9},
        {TEXT("columns"), {0,40.32,4.38}, {0,71.34,14.28}, 77.f, 21.12},
        {TEXT("lamps"), {-25.71,24.82,4.28}, {-4.8,60.1,10.4}, 75.f, 20.27}
    };
    static const FView Field[]={
        {TEXT("lawn"),{0,-21.84,3.00},{0,-111,5.7},69.f,14.67},
        {TEXT("lawnLow"),{-5.82,-29.22,1.96},{-6.,-107.,5.3},69.f,16.2},
        {TEXT("turf"),{2.62,-46.82,.59},{4.9,-51.37,.71},76.f,15.1},
        {TEXT("path"),{5.61,-37.91,1.68},{7.1,-35.53,.28},72.f,14.67},
        {TEXT("bench"),{-5.64,-49.11,1.83},{-8.12,-50.7,.82},83.f,14.67},
        {TEXT("field"),{31,-63.7,1.96},{-4,-83.,3.1},76.f,16.2},
        {TEXT("south"),{-16.6,-57.2,2.03},{3,-109,9.5},74.f,14.67},
        {TEXT("butler"),{.2,-58.4,2.01},{0,-109,10.55},81.f,15.7},
        {TEXT("entry"),{1.18,-94.,1.87},{.56,-110.,6.21},78.f,14.67},
        {TEXT("colonnade"),{14.4,-87.83,2.41},{4,-109.,12.47},74.f,15.87},
        {TEXT("order"),{-4.61,-96.5,8.65},{-4.22,-110,16.67},70.f,15.3},
        {TEXT("around"),{37.9,-88,2.14},{26,-109,9},80.f,14.67},
        {TEXT("return"),{-6.13,-84.,1.79},{0,-5.,4.6},69.f,15.67},
        {TEXT("sundial"),{-.31,-11.3,2.82},{-.31,-19.16,1.6},67.f,14.67},
        {TEXT("bronze"),{-.31,-21.7,4.7},{-.31,-19.16,1.89},56.f,14.67},
        {TEXT("pedestal"),{-.31,-26.5,1.58},{-.31,-19.16,1.17},58.f,14.67},
        {TEXT("above"),{-6.71,-58,76.},{0,-59,0},82.f,14.67},
        {TEXT("dusk"),{6.21,-35,1.96},{1,-106.,8.3},67.f,18.58},
        {TEXT("evening"),{0,-61.5,2.2},{0,-109.,10},79.f,20.74}
    };
    const bool South=FParse::Param(FCommandLine::Get(),TEXT("FieldSurvey"));
    const int32 Wait=South?32:24;
    const int32 Index=Frame/Wait;
    if(Index>=(South?int32(UE_ARRAY_COUNT(Field)):int32(UE_ARRAY_COUNT(Points))))
    {
        UE_LOG(LogTemp,Display,TEXT("Survey46 completed %d views"),Index);
        FPlatformMisc::RequestExit(false);
        return;
    }
    auto Convert=[](FVector V){return FVector(V.Y,V.X,V.Z)*100.;};
    const auto& V=South?Field[Index]:Points[Index];
    if(Frame%Wait==0)
    {
        CineEye38=Convert(V.Eye);
        CineLook38=V.Lens?(Convert(V.Aim)-CineEye38).Rotation():FRotator::ZeroRotator;
        CineLens38=V.Lens;
        Game->Hour39=V.Hour;
    }
    if(Frame%Wait==Wait-3)
    {
        UE_LOG(LogTemp,Display,TEXT("Survey46 frame=%d index=%d view=%s hour=%.2f"),Frame,Index,V.Name,Game->Hour39);
        FScreenshotRequest::RequestScreenshot(Survey46/(FString(V.Name)+TEXT(".png")),false,false);
    }
}
