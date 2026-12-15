#pragma once

#include "CoreMinimal.h"

// Display and physics share the site's horizontal axes, packed pavement mask,
// terrain triangles and street names. This interface uses Unreal centimetres.
struct FSurveyRoads
{
    bool Load(const FString& Path);
    bool Correct114();
    bool Enabled() const { return !Mask.IsEmpty(); }
    double Height(double North, double East) const;
    bool Paved(double North, double East) const;
    bool Room(const FVector& P, double Yaw) const;
    FTransform Pose(FVector P, double Yaw) const;
    FString Street(const FVector& P) const;
    int32 Validate() const;

    struct FLink { FVector2D A,B; int32 Name; };
    TArray<float> Heights38;
    TArray<FVector> Route38,Stops38,Look38;
    static bool Park38(double North,double East){
        return East>=23600.&&East<53800.&&North>=-49000.&&North<56000.&&(East>=32800.||North>=-12000.);
    }
    TArray<FLink> Links;
private:
    TArray<int16> X, Y, Z;
    TArray<float> CrossX36,CrossY36,CrossZ36;
    TArray<uint8> Mask;
    TArray<FString> Names;
};
