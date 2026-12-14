#pragma once

// Final mesh-space constraint. The locomotion clips were authored barefoot.
// Test the actual fitted sole after animation blending, including toe roll.
namespace SoleContact45
{
inline void Apply(FPoseContext& Output,const FFloorPose45& Floor)
{
    auto& Pose=Output.Pose;
    const auto& Feet=*Floor.Feet;
    auto Index=[&](int32 Id){return Pose.GetBoneContainer().MakeCompactPoseIndex(FMeshPoseBoneIndex(Id));};
    const auto Root=Index(Feet.Root),Pelvis=Index(Feet.Pelvis);
    if(Root.GetInt()<0||Pelvis.GetInt()<0)return;
    FTransform Parent=Pose[Pelvis]*Pose[Root];
    FTransform A[2],B[2],C[2];
    double Gap[2];
    for(int S=0;S<2;++S)
    {
        const auto& L=Feet.Shoe[S];
        const auto I=Index(L.Thigh),J=Index(L.Calf),K=Index(L.Foot);
        if(I.GetInt()<0||J.GetInt()<0||K.GetInt()<0)return;
        A[S]=Pose[I]*Parent;
        B[S]=Pose[J]*A[S];
        C[S]=Pose[K]*B[S];
        const FTransform Sole=L.Socket*C[S];
        const FVector N=Sole.InverseTransformVectorNoScale(Floor.Normal)*Sole.GetScale3D();
        double Low=1.e8;
        for(const FVector& V:L.Vertices)Low=FMath::Min(Low,FVector::DotProduct(V,N));
        const double Base=FVector::DotProduct(Sole.GetTranslation(),Floor.Normal)-Floor.Ground;
        Gap[S]=Base+Low;
        if(!Floor.Inlays.IsEmpty()&&Gap[S]<5.)
        {
            for(const FVector& V:L.Vertices)
            {
                const double Height=Base+FVector::DotProduct(V,N);
                if(Height>Gap[S]+2.)continue;
                const FVector Q=Sole.TransformPosition(V);
                for(int32 Tri=0;Tri<Floor.Inlays.Num();Tri+=3)
                {
                    const FVector Corner=Floor.Inlays[Tri],U=Floor.Inlays[Tri+1]-Corner,W=Floor.Inlays[Tri+2]-Corner;
                    const double Area=U.X*W.Y-U.Y*W.X;
                    if(FMath::Abs(Area)<.001)continue;
                    const double M=((Q.X-Corner.X)*W.Y-(Q.Y-Corner.Y)*W.X)/Area;
                    if(M<0.||M>1.)continue;
                    const double Weight=(U.X*(Q.Y-Corner.Y)-U.Y*(Q.X-Corner.X))/Area;
                    if(Weight<0.||M+Weight>1.)continue;
                    const double Z=Corner.Z+M*U.Z+Weight*W.Z;
                    if(FMath::Abs(Q.Z-Z-Height)<2.)Gap[S]=FMath::Min(Gap[S],Q.Z-Z);
                }
            }
        }
    }

    // Running has a real flight phase. Only walking has continuous support.
    const double Fall=Floor.Walk?FMath::Clamp(FMath::Min(Gap[0],Gap[1])-.12,0.,5.):0.;
    double Drop=0.;
    FVector Goal[2];
    for(int S=0;S<2;++S)
    {
        const double Lift=FMath::Clamp(FMath::Max(.12-Gap[S],-Fall),-5.,15.);
        Goal[S]=C[S].GetLocation()+FVector::UpVector*Lift;
        const FVector D=Goal[S]-A[S].GetLocation();
        const double Reach=FVector::Dist(A[S].GetLocation(),B[S].GetLocation())+
            FVector::Dist(B[S].GetLocation(),C[S].GetLocation())-.04;
        const double MaxHeight=FMath::Sqrt(FMath::Max(0.,Reach*Reach-D.SizeSquared2D()));
        Drop=FMath::Max(Drop,-D.Z-MaxHeight);
    }
    Drop=FMath::Min(Drop,5.);
    if(Drop>0.)
    {
        Parent.AddToTranslation(FVector::DownVector*Drop);
        Pose[Pelvis]=Parent.GetRelativeTransform(Pose[Root]);
    }
    for(int S=0;S<2;++S)
    {
        if(Drop<.001&&FVector::DistSquared(Goal[S],C[S].GetLocation())<1.e-6)continue;
        const auto& L=Feet.Shoe[S];
        const FVector Femur=B[S].GetLocation()-A[S].GetLocation();
        const FVector Tibia=C[S].GetLocation()-B[S].GetLocation();
        const FVector Origin=A[S].GetLocation()+FVector::DownVector*Drop;
        const FVector Delta=Goal[S]-Origin;
        const double U=Femur.Size(),V=Tibia.Size();
        const double D=FMath::Clamp(Delta.Size(),FMath::Abs(U-V)+.01,U+V-.01);
        const FVector Axis=Delta.GetSafeNormal();
        const FVector Before=(Femur+Tibia).GetSafeNormal();
        FVector Pole=Femur-Before*FVector::DotProduct(Femur,Before);
        if(Pole.SizeSquared()<.001||Pole.Y<0.)Pole=FVector::YAxisVector;
        const FVector Bend=(Pole-Axis*FVector::DotProduct(Pole,Axis)).GetSafeNormal();
        const double Along=(U*U-V*V+D*D)/(2.*D);
        const FVector NewFemur=Axis*Along+Bend*FMath::Sqrt(FMath::Max(0.,U*U-Along*Along));
        const FVector NewTibia=Axis*D-NewFemur;
        const FQuat Thigh=FQuat::FindBetweenNormals(Femur/U,NewFemur/U)*A[S].GetRotation();
        const FQuat Calf=FQuat::FindBetweenNormals(Tibia/V,NewTibia/V)*B[S].GetRotation();
        Pose[Index(L.Thigh)].SetRotation((Parent.GetRotation().Inverse()*Thigh).GetNormalized());
        Pose[Index(L.Calf)].SetRotation((Thigh.Inverse()*Calf).GetNormalized());
        Pose[Index(L.Foot)].SetRotation((Calf.Inverse()*C[S].GetRotation()).GetNormalized());
    }
}
}
