#pragma once

// Source frame in cm after ToWorld. Northing is world X, easting world Y.
// The 2017 CUFO description specifies eight benches, not the five per side
// in the earlier export. The N stations follow four paired bands in the
// local NYS orthophoto. Preserve the local walk width and fit its grade.
namespace
{
struct FFieldLayout47
{
    UMaterialInstanceDynamic *Lawn=nullptr,*Hex=nullptr;
    UMaterialInterface* Blade=nullptr;
    TArray<FVector>& Seats;
    enum EPart {Other,Grain,Flags,Seat,Stripe,Edging};
    EPart Part=Other;
    bool Slab=false;
    int32 Top=0,Grass=0,Removed=0;
    static constexpr double Stations[]={-3570.,-5070.,-6580.,-8080.};
    static constexpr double Old[]={-4263.,-5476.,-6802.,-8020.};
    static double Level(double X)
    {
        return X < -6200. ? 19.+(X+8700.)*.0014 : 22.5+(X+6200.)*(7.5/3300.);
    }

    FFieldLayout47(AActor* Site,bool Active,TArray<FVector>& BenchList):Seats(BenchList)
    {
        Seats.Reset();
        if(!Active)return;
        auto* A=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Field47/M_Lawn47.M_Lawn47"));
        auto* B=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Field47/M_Hex47.M_Hex47"));
        Blade=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Field47/M_Blade47.M_Blade47"));
        if(!A||!B||!Blade)return;
        Lawn=UMaterialInstanceDynamic::Create(A,Site);
        Hex=UMaterialInstanceDynamic::Create(B,Site);
    }

    void Select(const FString& Obj,const FString& Mat,TArray<FVector>& P)
    {
        Part=Other;
        if(!Lawn)return;
        if(Obj==TEXT("Garden • Front lawns"))
        {
            if(Mat==TEXT("Grass")||Mat==TEXT("Grass3"))Part=Grain;
            if(Mat==TEXT("Granite"))Part=Edging;
        }
        if(Obj==TEXT("Ground • Terraces"))
        {
            if(Mat==TEXT("Campus slate"))Part=Flags;
            if(Mat==TEXT("Band"))Part=Stripe;
            if(Mat==TEXT("Granite"))Part=Edging;
        }
        if(Obj!=TEXT("Garden • South evergreen") ||
           !(Mat==TEXT("Band")||Mat==TEXT("Shade")||Mat==TEXT("CutStone")||
             Mat==TEXT("Sand")||Mat==TEXT("Columbia_IndianaLimestone")))return;
        Part=Seat;
        Slab=Mat==TEXT("Columbia_IndianaLimestone");
        for(FVector& Q:P)
        {
            if(FMath::Abs(FMath::Abs(Q.Y)-802.2)>36.)continue;
            for(int J=0;J<4;++J)
            {
                if(FMath::Abs(Q.X-Old[J])>154.)continue;
                const double Z=Q.Z-Level(Q.X);
                Q.X+=Stations[J]-Old[J];
                // Keep the foot and mouldings, shorten the plinth. The
                // final surface is 47.2 cm above the pavers. Seat contact
                // sits on the actual top, including the decorative cap.
                Q.Z=Level(Q.X)+Z-7.3*FMath::Clamp((Z-18.)/18.,0.,1.);
                if(Slab&&Z>54.)Q.Z+=3.54;
                break;
            }
        }
    }

    // Output kind is also the mesh batch discriminator. Only the visible
    // top faces of pedestrian surfaces join collision. Side lips stay smooth.
    int32 Classify(const FVector& P,const FVector& N)
    {
        if(Part==Other)return 0;
        const double E=FMath::Abs(P.Y);
        if(Part==Seat && E<850. && P.X>-8300. && P.X<-2920.)
        {
            if(P.X>-3300.){++Removed;return -1;}
            if(Slab && N.Z>.95)++Top;
            return 3;
        }
        if(Part==Grain && P.X>-10300. && P.X<-2200. && E<4800. && N.Z>.90)
        {++Grass;return 1;}
        if(Part==Flags && N.Z>.90)
        {
            // North of the Sundial this overlay crosses the existing
            // entrances. Leave their physical surface unchanged.
            if(P.X<-2200. && E<835.)return 2;
            return 4;
        }
        if(Part==Stripe && P.X<-2600. && P.X>-9400. && E>423. && E<817.)return -1;
        if(Part==Edging && P.X<-2250. && P.X>-9700. && E<860.)return 5;
        return 0;
    }

    void Vertex(int32 Id,FProcMeshVertex& V)const
    {
        const FVector P=V.Position;
        const FVector Tangent=FMath::Abs(V.Normal.Z)>.90?FVector::YAxisVector:V.Tangent.TangentX;
        V.Tangent=FProcMeshTangent(Tangent,false);
        V.UV0=FVector2D(P.Y,P.X)*.01;
        if(Id!=3&&Id!=5)return;
        const FVector Perp=V.Normal^Tangent;
        V.UV0=FVector2D(P|Tangent,P|Perp)*.01;
        V.UV1=V.UV0;
        V.UV2=FVector2D(7.,P.Z*.01);
        const double High=FMath::Clamp((P.Z-Level(P.X)-7.)/40.,0.,1.);
        const float Shade=Id==5?.97f:float(.66+.36*High);
        V.Color=(FLinearColor::FromSRGBColor(Id==5?FColor(178,167,155):FColor(186,173,155))*Shade).ToFColor(false);
    }

    void Finish()
    {
        if(!Lawn)return;
        if(Top==16 && Removed==264)
            for(double X:Stations)for(double S:{-1.,1.})
                Seats.Emplace(X,802.2*S,Level(X)+51.4);
        UE_LOG(LogTemp,Display,TEXT("Field47 ready seats=%d top=%d retired=%d grass=%d"),Seats.Num(),Top,Removed,Grass);
    }
};
}
