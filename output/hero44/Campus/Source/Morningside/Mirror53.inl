// Physical rear glass for the four fleet bodies. The driver and all three
// pieces of glass are excluded from these captures. The car itself stays
// in the scene, including the rear pillars, headrests and side of the body.
#include "Camera/PlayerCameraManager.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Materials/MaterialParameters.h"
#include "ProceduralMeshComponent.h"

struct FMirror53
{
    struct FPane
    {
        TWeakObjectPtr<UProceduralMeshComponent> Glass;
        TWeakObjectPtr<USceneCaptureComponent2D> Lens;
        FVector Centre=FVector::ZeroVector;
        FVector Axis=FVector::ZeroVector;
        double Age=1.;
        int32 Frames=0;
    };
    FPane Panes[3];
    TWeakObjectPtr<AActor> Vehicle;
    FVector Neutral=FVector::ZeroVector;
    FTransform LastFrame=FTransform::Identity;
    bool Failed=false;

    bool Prepare(AVisitor& Player,AActor* Driver)
    {
        auto* Source=LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Engine/EngineMaterials/EmissiveTexturedMaterial.EmissiveTexturedMaterial"));
        TArray<FMaterialParameterInfo> Tex;
        TArray<FGuid> IDs;
        if(Source)Source->GetAllTextureParameterInfo(Tex,IDs);
        if(Tex.Num()!=1)
        {
            Failed=true;
            UE_LOG(LogTemp,Warning,TEXT("Mirror53 missing emissive sampler"));
            return false;
        }
        for(int32 J=0;J<3;++J)
        {
            FPane& P=Panes[J];
            auto* Viewport=NewObject<UTextureRenderTarget2D>(&Player);
            Viewport->RenderTargetFormat=RTF_RGBA16f;
            Viewport->bAutoGenerateMips=false;
            Viewport->ClearColor=FLinearColor::Black;
            Viewport->InitAutoFormat(J?192:352,J?112:100);
            Viewport->UpdateResourceImmediate(true);
            auto* Cam=NewObject<USceneCaptureComponent2D>(&Player);
            Cam->TextureTarget=Viewport;
            Cam->CaptureSource=SCS_SceneColorHDR;
            Cam->bCaptureEveryFrame=false;
            Cam->bCaptureOnMovement=false;
            Cam->bUseRayTracingIfEnabled=false;
            Cam->bOverride_CustomNearClippingPlane=true;
            Cam->MaxViewDistanceOverride=17500.f;
            Cam->LODDistanceFactor=1.9f;
            Cam->ShowFlags.SetDynamicShadows(false);
            Cam->ShowFlags.SetMotionBlur(false);
            Cam->ShowFlags.SetScreenSpaceReflections(false);
            Cam->ShowFlags.SetLumenReflections(false);
            Cam->ShowFlags.SetLumenGlobalIllumination(false);
            Cam->ShowFlags.SetVolumetricFog(false);
            Cam->HiddenActors.Add(&Player);
            if(Driver)Cam->HiddenActors.Add(Driver);
            Cam->RegisterComponent();
            P.Lens=Cam;

            auto* Face=NewObject<UProceduralMeshComponent>(&Player);
            Face->SetMobility(EComponentMobility::Movable);
            Face->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Face->SetCanEverAffectNavigation(false);
            Face->SetCastShadow(false);
            Face->SetVisibility(false);
            auto* Mat=UMaterialInstanceDynamic::Create(Source,Face);
            Mat->SetTextureParameterValue(Tex[0].Name,Viewport);
            Face->SetMaterial(0,Mat);
            if(!J)
            {
                auto* Base=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Golden/M_Stone.M_Stone"));
                if(Base)
                {
                    auto* Stem=UMaterialInstanceDynamic::Create(Base,Face);
                    Stem->SetVectorParameterValue(TEXT("Tint"),FLinearColor::White);
                    Stem->SetScalarParameterValue(TEXT("Roughness"),.42f);
                    Stem->SetScalarParameterValue(TEXT("Specular"),.27f);
                    Stem->SetScalarParameterValue(TEXT("Metalness"),.19f);
                    Face->SetMaterial(1,Stem);
                }
            }
            Face->RegisterComponent();
            P.Glass=Face;
        }
        UE_LOG(LogTemp,Display,TEXT("Mirror53 sampler=%s centre=352x100 wings=192x112"),*Tex[0].Name.ToString());
        return true;
    }

    // The stock stem stops below the roof of the estate and convertible.
    // Extend it to the header. The tall body already has a full bracket.
    static void Bracket(UProceduralMeshComponent* Face,int32 Body)
    {
        if(Body==1||!Face->GetMaterial(1))
        {
            if(Face->GetNumSections()>1)Face->ClearMeshSection(1);
            return;
        }
        TArray<FVector> V,N;
        TArray<FColor> C;
        TArray<int32> I;
        auto Tube=[&](FVector A,FVector B,double R0,double R1,FColor Finish)
        {
            const auto D=(B-A).GetSafeNormal();
            const auto Y=FVector::RightVector;
            const auto X=Y^D;
            const int32 Start=V.Num();
            for(int32 K=0;K<16;++K)
            {
                const auto Angle=UE_DOUBLE_TWO_PI*K/16.;
                const auto Radial=X*FMath::Cos(Angle)+Y*FMath::Sin(Angle);
                V.Add(A+Radial*R0);V.Add(B+Radial*R1);
                N.Add(Radial);N.Add(Radial);
                C.Add(Finish);C.Add(Finish);
                const int32 M=Start+2*K,L=Start+2*((K+1)%16);
                I.Append({M,M+1,L+1,M,L+1,L});
                if(K>0&&K<15)I.Append({Start,M,L,Start+1,L+1,M+1});
            }
        };
        const FVector Foot=Body==0?FVector(37.,0.,148.95):FVector(39.6,0.,141.98);
        Tube(FVector(44.95,0.,140.92),Foot,1.4,1.26,FColor(1,1,2));
        Tube(Foot-FVector(0.,0.,.91),Foot+FVector(0.,0.,2.2),1.96,2.76,FColor(2,2,3));
        Face->CreateMeshSection(1,V,I,N,TArray<FVector2D>(),C,TArray<FProcMeshTangent>(),false);
    }

    void Mount(AActor& Unit,int32 Body,const FVector& LocalEye)
    {
        Vehicle=&Unit;
        LastFrame=Unit.GetActorTransform();
        Neutral=LocalEye;
        for(int32 J=0;J<3;++J)
        {
            auto& P=Panes[J];
            P.Age=1.;P.Frames=0;
            const double Side=J==1?-1.:1.;
            const bool Tall=Body==1;
            // Dimensions measured from the inside face and the curved side
            // inserts of fleet.dat. Leave the original black rubber surround.
            P.Centre=J==0?FVector(47.02,0.,133.61):
                (Tall?FVector(60.44,Side*103.5,108.8):FVector(60.00,Side*101.2,105.9));
            auto* Face=P.Glass.Get();
            Face->AttachToComponent(Unit.GetRootComponent(),FAttachmentTransformRules::SnapToTargetNotIncludingScale);
            Face->SetRelativeTransform(FTransform::Identity);
            const double Width=J==0?10.73:(Tall?10.94:8.35);
            const double Height=J==0?2.97:(Tall?5.92:3.97);
            TArray<FVector> V,N;
            TArray<FVector2D> UV;
            TArray<int32> I;
            auto Point=[&](double U,double H)
            {
                FVector Q=P.Centre+FVector(0.,Width*U,Height*H);
                if(!J)Q.X-=.1655*Height*H;
                else Q.X+=(Tall?1.04:1.07)*(U*U+H*H)-Side*(Tall?.94:1.10)*U;
                V.Add(Q);
                N.Add(FVector(-1.,0.,0.));
                // In a rear camera, image right is vehicle left. The coated
                // glass reverses that axis once, including during reverse.
                UV.Add(FVector2D(.5-.495*U,.5-.495*H));
            };
            Point(0.,0.);
            if(!J)
            {
                const double Radius=.87;
                for(int32 Corner=0;Corner<4;++Corner)
                for(int32 K=0;K<=6;++K)
                {
                    const double A=(Corner+K/6.)*UE_DOUBLE_PI*.5;
                    const double U=Corner==1||Corner==2?-1.:1.;
                    const double H=Corner<2?1.:-1.;
                    Point(U+(FMath::Cos(A)-U)*Radius/Width,H+(FMath::Sin(A)-H)*Radius/Height);
                }
            }
            else
            {
                for(int32 K=0;K<48;++K)
                {
                    const double A=K*UE_DOUBLE_TWO_PI/48.;
                    const double C=FMath::Cos(A),S=FMath::Sin(A);
                    const double Exponent=Tall?.74:.91;
                    Point(FMath::Sign(C)*FMath::Pow(FMath::Abs(C),Exponent),
                          FMath::Sign(S)*FMath::Pow(FMath::Abs(S),Exponent));
                }
            }
            for(int32 K=1;K<V.Num();++K)I.Append({0,K,K+1==V.Num()?1:K+1});
            Face->CreateMeshSection(0,V,I,N,UV,TArray<FColor>(),TArray<FProcMeshTangent>(),false);
            if(!J)Bracket(Face,Body);
            const FVector Rear=J?FVector(-1.,Side*.199,-.077):
                FVector(-1.,0.,Body==2?-.029:-.011);
            P.Axis=((LocalEye-P.Centre).GetSafeNormal()+Rear.GetSafeNormal()).GetSafeNormal();
            P.Lens->FOVAngle=J?(Tall?27.f:25.f):20.6f;
        }
    }

    void Stow()
    {
        if(!Vehicle.IsValid())return;
        for(auto& P:Panes)if(P.Glass.IsValid())P.Glass->SetVisibility(false);
        UE_LOG(LogTemp,Display,TEXT("Mirror53 exposures centre=%d left=%d right=%d"),
            Panes[0].Frames,Panes[1].Frames,Panes[2].Frames);
        Vehicle.Reset();
    }

    void Update(double Dt,const FTransform& Car,const APlayerCameraManager* Camera,double Kph)
    {
        FVector Eye=Neutral;
        FRotator Aim=FRotator::ZeroRotator;
        double Fov=99.;
        if(Camera)
        {
            // The player camera manager is one frame behind the chassis.
            // Recover head movement in the previous car's local coordinates.
            const FVector E=LastFrame.InverseTransformPosition(Camera->GetCameraLocation());
            if(FVector::DistSquared(E,Neutral)<20.*20.)
                Eye+= (E-Neutral).GetClampedToMaxSize(4.);
            Aim=LastFrame.InverseTransformRotation(Camera->GetCameraRotation().Quaternion()).Rotator();
            Fov=Camera->GetFOVAngle();
        }
        LastFrame=Car;
        int32 Chosen=INDEX_NONE;
        double Best=1.-1.e-6;
        for(int32 J=0;J<3;++J)
        {
            auto& P=Panes[J];
            P.Age+=Dt;
            const auto Bearing=(P.Centre-Eye).Rotation();
            const double Off=FMath::Abs(FRotator::NormalizeAxis(Bearing.Yaw-Aim.Yaw));
            const bool Visible=Off<=.5*Fov+11.&&FMath::Abs(Bearing.Pitch-Aim.Pitch)<.43*Fov+8.;
            // At most one extra, small, non-shadowed view per game frame.
            // Wings share the budget with the central lens.
            const double Hertz=(Off<25.?15.:10.)*(Kph>3.?1.:.65);
            const double Score=Visible?P.Age*Hertz:0.;
            if(Score>Best){Chosen=J;Best=Score;}
        }
        if(Chosen==INDEX_NONE)return;
        auto& P=Panes[Chosen];
        // Reflect the eye in the plane bisecting the normal driving gaze
        // and the line through the rear window. The side optics are convex.
        const FVector Virtual=Eye-2.*((Eye-P.Centre)|P.Axis)*P.Axis;
        const auto Ray=P.Centre-Virtual;
        auto* Cam=P.Lens.Get();
        Cam->CustomNearClippingPlane=float(Ray.Size()+3.);
        Cam->SetWorldLocationAndRotation(Car.TransformPosition(Virtual),
            Car.TransformRotation(Ray.Rotation().Quaternion()));
        Cam->CaptureScene();
        ++P.Frames;
        P.Age=0.;
        P.Glass->SetVisibility(true);
    }
};

void AVisitor::Reflect53(float Dt)
{
    if(Classic53||!FApp::CanEverRender())return;
    const int32 Bay=Borrowed36-FirstCar36;
    AActor* Unit=(Mode37==3||Mode37==4)&&bFirstPerson&&!Rear53&&Body37.IsValidIndex(Bay)?Active37():nullptr;
    if(!Unit)
    {
        if(Mirror53)Mirror53->Stow();
        return;
    }
    if(!Mirror53)
    {
        Mirror53=MakeShared<FMirror53>();
        if(!Mirror53->Prepare(*this,Hero42.Get()))return;
    }
    if(Mirror53->Failed)return;
    const FTransform Frame=Unit->GetActorTransform();
    if(Mirror53->Vehicle.Get()!=Unit)
        Mirror53->Mount(*Unit,Body37[Bay],Frame.InverseTransformPosition(Head37)+FVector(-2.8,0.,5.1));
    const auto* PC=Cast<APlayerController>(GetController());
    Mirror53->Update(Dt,Frame,PC?PC->PlayerCameraManager.Get():nullptr,FMath::Abs(DriveSpeed)*.036);
}
