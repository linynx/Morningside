#pragma once
#include "HeroShoes.inl"

// Fit in the reference pose. A socket on foot_r rotates about the ankle,
// not about the mesh origin. Project ankle -> ball onto the stance plane
// to preserve the small turnout of the reference foot.
namespace TrackFit42
{
static FTransform Ref(const FReferenceSkeleton& Skeleton, int32 Index)
{
    FTransform Bind=FTransform::Identity;
    for(int32 I=Index;I>=0;I=Skeleton.GetParentIndex(I))
        Bind*=Skeleton.GetRefBonePose()[I];
    Bind.NormalizeRotation();
    return Bind;
}
static void Fit(AActor* Owner, USkeletalMeshComponent* Body)
{
    FString Source=FPaths::ProjectContentDir()/TEXT("Movement/HeroShoes.bin");
    if(!FPaths::FileExists(Source))return;
    const FReferenceSkeleton& Skeleton=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
    float Height=1.45f, L=1.19f, W=1.19f, D=.24f, Side=0.f;
    const TCHAR* Args=FCommandLine::Get();
    FParse::Value(Args,TEXT("Sole42="),Height);
    FParse::Value(Args,TEXT("Last42="),L);
    FParse::Value(Args,TEXT("Width42="),W);
    FParse::Value(Args,TEXT("Toe42="),D);
    FParse::Value(Args,TEXT("Side42="),Side);
    for(bool Right : {false,true})
    {
        const FName Ankle(Right?TEXT("foot_r"):TEXT("foot_l"));
        const int32 FootId=Skeleton.FindBoneIndex(Ankle);
        const int32 MetId=Skeleton.FindBoneIndex(Right?TEXT("ball_r"):TEXT("ball_l"));
        if(FootId<0||MetId<0)continue;
        const FTransform Joint=Ref(Skeleton,FootId);
        const FVector Pivot=Joint.GetTranslation(),Ball=Ref(Skeleton,MetId).GetTranslation();
        const FVector Facing=(Ball-Pivot).GetSafeNormal2D();
        auto* Shoe=NewObject<UProceduralMeshComponent>(Owner,Right?TEXT("CampusRightShoe"):TEXT("CampusLeftShoe"));
        if(!HeroShoes42::Load(Shoe,Right,Source,FVector(L,W,1.18),FVector(D,Right?Side:-Side,0)))
        {
            UE_LOG(LogTemp,Warning,TEXT("Hero42 shoe geometry missing"));
            Shoe->DestroyComponent();
            continue;
        }
        const FTransform Pose(Facing.Rotation(),FVector(Pivot.X,Pivot.Y,-Height));
        Shoe->SetMobility(EComponentMobility::Movable);
        Shoe->SetupAttachment(Body,Ankle);
        Shoe->SetRelativeTransform(Pose.GetRelativeTransform(Joint));
        Shoe->SetCastShadow(true);
        Shoe->RegisterComponent();
        UE_LOG(LogTemp,Display,TEXT("Hero42 ankle %s %s toe %s facing %.2f"),*Ankle.ToString(),*Pivot.ToString(),*Ball.ToString(),Facing.Rotation().Yaw);
    }
}
}
