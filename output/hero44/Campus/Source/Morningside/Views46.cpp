#include "Campus.h"
#include "UnrealClient.h"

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
    constexpr int32 Wait=24;
    const int32 Index=Frame/Wait;
    if(Index>=UE_ARRAY_COUNT(Points))
    {
        UE_LOG(LogTemp,Display,TEXT("Survey46 completed %d views"),Index);
        FPlatformMisc::RequestExit(false);
        return;
    }
    auto Convert=[](FVector V){return FVector(V.Y,V.X,V.Z)*100.;};
    const auto& V=Points[Index];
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
