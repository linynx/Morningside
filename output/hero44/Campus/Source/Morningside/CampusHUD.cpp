#include "Campus.h"
#include "Line49.h"

#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

void ACampusHUD::DrawHUD()
{
    Super::DrawHUD();
    const auto* Game = GetWorld()->GetAuthGameMode<ACampusGameMode>();
    const auto* Player = Cast<AVisitor>(GetOwningPawn());
    if (!Player || !Game || !Canvas) return;

    const float Scale = FMath::Min(Canvas->SizeX / 1280.f, Canvas->SizeY / 800.f);
    if (Scale < .01) return;
    const float Width = Canvas->SizeX / Scale, Height = Canvas->SizeY / Scale;
    const float X0 = (Width - 1280) * .5f, Y0 = (Height - 800) * .5f;
    const FLinearColor Paper(.87, .92, .95), Ink(.007, .023, .045, .92), Azure(.30, .68, 1.),
        Muted(.37, .52, .66), Gold(1., .57, .16), Line(.07, .15, .24), Water(.014, .053, .090, .97);
    auto Label = [&](const FString& S, float X, float Y, float Size, FLinearColor Color, float MaxW = 0.f)
    {
        UFont* Font = GEngine->GetMediumFont();
        float W, H;
        GetTextSize(S, W, H, Font, 1.f);
        if (H < 1 || W < 1) return;
        const float TextScale = MaxW > 0 ? FMath::Min(Size / H, MaxW / W) : Size / H;
        DrawText(S, Color, X * Scale, (Y + (Size - TextScale * H) * .5f) * Scale, Font, TextScale * Scale);
    };
    auto Box = [&](float X, float Y, float W, float H, FLinearColor Color)
    {
        DrawRect(Color, X * Scale, Y * Scale, W * Scale, H * Scale);
    };
    if (!Game->Problem.IsEmpty())
    {
        Box(0,0,Width,Height,Ink);
        Label(Game->Problem, X0 + 94, Y0 + 350, 30, Paper, 1060);
        return;
    }
    const bool Large = Player->bShowMap;
    if (!Player->bShowHud && !Large) return;
    const FVector Here = Player->GetActorLocation();
    if(!Large&&!Player->Classic53&&Player->Mode37)
    {
#include "Dash53.inl"
        return;
    }
    const auto& Rail=Game->Rider49;
    const bool Subway=Rail.Active&&!Player->bDriving&&!Player->bDrone;
    const double Feet = Here.Z - Player->EyeHeight;
    const bool In114=Game->Hospital52!=INDEX_NONE&&!Large&&!Subway&&!Player->bDriving&&!Player->bDrone&&
        Here.X> -22000.&&Here.X< -14200.&&Here.Y>10300.&&Here.Y<26100.;
    const bool Local51=Game->Metro48!=INDEX_NONE&&!Large&&!Subway&&!Player->bDriving&&!Player->bDrone&&
        Here.X> -10800.&&Here.X<12800.&&Here.Y> -20300.&&Here.Y< -9200.&&Feet> -340.;
    double Range;
    const int32 Near = Game->NearestBuilding(Here, Range);
    const int32 Highlight = Large ? Player->Selected : Near;
    const float X = Large ? X0 + 62 : 30;
    const float Y = Large ? Y0 + 124 : Height - 240;
    const float Side = Large ? 605 : 202;
    if (Large)
    {
        Box(0, 0, Width, Height, Ink);
        Label(TEXT("MORNINGSIDE"), X0 + 62, Y0 + 50, 34, Paper);
        Label(TEXT("COLUMBIA UNIVERSITY    /    CAMPUS DIRECTORY"), X0 + 62, Y0 + 91, 15, Azure);
        Label(TEXT("M    CLOSE MAP"), X0 + 1090, Y0 + 60, 17, Paper);
        Box(X0 + 705, Y0 + 124, 515, 605, Water);
        Label(TEXT("BUILDINGS"), X0 + 727, Y0 + 139, 18, Azure);
        Label(FString::Printf(TEXT("%02d   /   %02d"), Highlight + 1, Game->Buildings.Num()),
            X0 + 1128, Y0 + 139, 17, Paper);
        const int32 First = FMath::Clamp(Highlight - 5, 0, FMath::Max(0, Game->Buildings.Num() - 11));
        for (int32 I = First; I < FMath::Min(First + 11, Game->Buildings.Num()); ++I)
        {
            const float Row = Y0 + 175 + 35 * (I - First);
            const bool Focus = Highlight == I;
            const auto& B = Game->Buildings[I];
            if (Focus) Box(X0 + 720, Row - 5, 485, 32, Azure);
            Label(FString::Printf(TEXT("%02d"), I+1), X0+730, Row+1, 18, Focus ? Ink : Muted);
            Label(B.Name, X0+780, Row, 20, Focus ? Ink : Paper, 346);
            Label(FString::Printf(TEXT("%d FL"), B.Floors.Num()), X0+1144, Row+2, 16, Focus ? Ink : Muted);
        }
        Box(X0 + 725, Y0 + 570, 474, 1, Line);
        if (Game->Buildings.IsValidIndex(Highlight))
        {
            const auto& B = Game->Buildings[Highlight];
            if (B.Floors.IsValidIndex(Player->Floor))
            {
                const auto& P = Game->Places[B.Floors[Player->Floor]];
                Label(FString::Printf(TEXT("<   LEVEL   %s   >"), *P.Level), X0+728, Y0+586, 26, Gold, 250);
                Label(TEXT("ENTER    VISIT"), X0+1060, Y0+590, 19, Paper);
                Label(B.PublishedLabels.Contains(P.Level) ? TEXT("Level based on records") : TEXT("Estimated level label"),
                    X0+728,Y0+617,15,Muted);
            }
            else Label(TEXT("EXTERIOR ONLY"), X0+728, Y0+586, 22, Muted);
        }
        Label(TEXT("W / S    Building         A / D    Floor         1-9    Landmarks"), X0+728, Y0+643, 17, Paper, 464);
        if(Game->Metro48!=INDEX_NONE)
            Label(TEXT("1 TRAIN     L    Columbia    /    \\    Cathedral Pkwy"), X0+728, Y0+668, 16, Gold, 464);
        Label(Game->Hospital52!=INDEX_NONE?TEXT("W 114 ST    Semicolon    Mount Sinai    /    Exterior only"):TEXT("Conceptual interiors and estimated elevations."), X0+728, Y0+692, 15, Muted, 464);
    }
    else
    {

        if(!Subway)
        {
            const int Mins=(FMath::RoundToInt(Game->Hour39*60.)+1440)%1440;
            const float ClockLeft=Width*.5f-149.f;
            Box(ClockLeft,29,298,58,Ink); Box(ClockLeft,29,298,2,Line);
            Box(ClockLeft+Mins/1440.f*294.f,28,4,5,Gold);
            Label(FString::Printf(TEXT("%02d:%02d    /    %s"),Mins/60,Mins%60,
                Player->Run39?TEXT("LIVE   60x"):Player->Track39?TEXT("SEEKING"):TEXT("HOLD")),ClockLeft+14,37,16,Gold,262);
            Label(TEXT(", .   Scrub      [ ]   Scene      /   Play"),ClockLeft+14,59,14,Paper,270);
        }
        if(Subway)
        {
            const double Left=Width-382.;
            const FLinearColor Red(.86,.026,.018,1.);
            const bool North=Rail.Track==0;
            const bool Last=Rail.Stop==Rail.Track&&!Rail.Inside;
            const int Seconds=FMath::CeilToInt(Rail.Seconds);
            const bool Rolling=Rail.Inside&&Rail.Speed>.1;
            Box(Left,29,352,114,Ink);
            Box(Left,29,352,3,Red);
            for(int J=-12;J<=12;++J)
            {
                const double R=FMath::Sqrt(169.-J*J);
                Box(Left+27-R,54+J,R*2.,1.2,Red);
            }
            Label(TEXT("1"),Left+21.7,43,21,Paper);
            Label(North?TEXT("Uptown   /   116 St"):TEXT("Downtown   /   110 St"),Left+52,42,20,Paper,282);
            const TCHAR* A=North?TEXT("110 St"):TEXT("116 St");
            const TCHAR* D=North?TEXT("116 St"):TEXT("110 St");
            Label(A,Left+14,73,14,Muted);Label(D,Left+293,73,14,Muted);
            Box(Left+72,80,206,2,Muted);
            const double Progress=FMath::Clamp(1.-100.*Rail.Meters/Line49::Length,0.,1.);
            Box(Left+72,79,206*Progress,4,Red);
            for(double X1:{72.,278.})Box(Left+X1-4.,77,8,8,Paper);
            Box(Left+66.+206*Progress,75,12,12,Red);
            FString State;
            if(Rolling)State=FString::Printf(TEXT("%d km/h      %d m      Arrival in %ds"),
                FMath::RoundToInt(Rail.Speed*.036),FMath::RoundToInt(Rail.Meters),Seconds);
            else if(Rail.Inside&&Rail.Through&&Rail.Terminal)State=TEXT("End of ride    /    Step onto platform");
            else if(Last)State=North?TEXT("For 110 St use the west platform"):TEXT("For 116 St use the east platform");
            else if(Rail.Holding)State=TEXT("Doors held   /   Clear the threshold");
            else if(Rail.Inside&&Rail.Through)State=FString::Printf(TEXT("On board     /     Doors close in %ds"),Seconds);
            else if(Rail.Through)State=FString::Printf(TEXT("Walk through open doors     %ds"),Seconds);
            else if(Rail.CanWait)State=FString::Printf(TEXT("E   Wait for train     /     %ds"),Seconds);
            else if(Rail.Leaf>0.||Rail.Inside)State=TEXT("Stand clear of the doors");
            else State=FString::Printf(TEXT("Next train     /     %ds"),Seconds);
            Label(State,Left+16,105,16,Gold,323);
        }
        else if(!Player->bDrone&&!Player->bDriving&&!Player->Mode37&&Here.Y>31000.){
            const float Left38=Width-365;
            Box(Left38,29,335,72,Ink);Box(Left38+331,29,4,72,Gold);
            Label(Player->Trail38!=INDEX_NONE?FString::Printf(TEXT("C    Stop walk     /    %.0f m"),Player->Left38):
                FString(TEXT("C    Walk the waterfall trail")),Left38+16,40,16,Paper,302);
            Label(TEXT("Z   Steps    X   Pond    Y   Next    P   Car"),Left38+16,66,15,Azure,305);
        }else
        if(Player->Mode37 && Player->Mode37!=3 && Player->Mode37!=4)
        {
            const float Left37=Width-365;
            Box(Left37,29,335,72,Ink);
            Box(Left37+331,29,4,72,Gold);
            Label(Player->Label37(),Left37+16,40,17,Paper,298);
            Label(Player->Mode37==1?TEXT("T  Stop    /    WASD  Take over"):TEXT("V  Change view"),Left37+16,66,15,Azure,299);
        }
        else
        if (!Player->bDriving && (Player->bDrone || Player->bDoorNear36 || Player->WalkTarget36>=0 ||
            (Here.X < -20500. && Here.X>-38700. && Here.Y>12700. && Here.Y<32800.)))
        {
            const float LB=Width-365;
            Box(LB,29,335,72,Ink);
            Box(LB+331,29,4,72,Gold);
            if (Player->bDrone)
            {
                Label(TEXT("U / I   Next or previous camera"),LB+16,39,16,Paper,294);
                Label(TEXT("Wheel   Zoom      L   Return to street"),LB+16,66,15,Azure,294);
            }
            else
            {
                Label(Player->Near36()!=INDEX_NONE ? TEXT("T   Walk to driver’s door") : Player->bDoorNear36 ?
                    (Player->bTurning36 ? TEXT("400    /    Door turning") : TEXT("E    Turn the glass door")) :
                    TEXT("O   West 113th     J   Door     K   Steps"),LB+16,40,16,Paper,297);
                Label(Player->WalkTarget36>=0 ?
                    FString::Printf(TEXT("B   Stop walking      %.0f m"),Player->RouteMeters36) :
                    FString(TEXT("B   To steps    N   Return    U   Aerial views")),LB+16,66,15,Azure,299);
            }
        }


        Box(30, 29, 344, 72, Ink);
        Box(30, 29, 4, 72, Azure);
        Label(Player->bDriving ? (Player->Borrowed36==INDEX_NONE?TEXT("MORNINGSIDE    /    YELLOW CAB"):TEXT("MORNINGSIDE    /    113TH   •   T   EXIT")) : Player->bDrone ? TEXT("MORNINGSIDE    /    FLIGHT") :
            (Player->bFirstPerson ? TEXT("MORNINGSIDE    /    FIRST PERSON") : TEXT("MORNINGSIDE    /    WALK")), 49, 41, 14, Azure);
        FString Place(TEXT("College Walk"));
        if (Game->Buildings.IsValidIndex(Near))
        {
            const auto& B = Game->Buildings[Near];
            Place = B.Name;
            if (Range > 1) Place += FString::Printf(TEXT("    %dm"), FMath::RoundToInt(Range / 100.));
            else if (B.Floors.Num())
            {
                const int32 Level = Game->ClosestFloor(Near, Feet);
                const auto& P = Game->Places[B.Floors[Level]];
                if (FMath::Abs(Feet - P.Feet.Z) < 200) Place += TEXT("  /  ") + P.Level;
            }
        }
        for (const int32 I : Game->Landmarks)
        {
            const auto& L = Game->Places[I];
            if (FVector::Dist2D(L.Feet,Here) < 1600 && FMath::Abs(Feet-L.Feet.Z) < 160 && Range > 1)
                Place = L.Name;
        }
        if (Player->bDriving) Place = FString::Printf(TEXT("%d km/h"), FMath::RoundToInt(.036f * FMath::Abs(Player->DriveSpeed)));
        if (Game->District.Enabled() && (Player->bDriving || Range>2400))
        {
            const FString Street=Game->District.Street(Here);
            if (!Street.IsEmpty()) Place=Player->bDriving ? Street+TEXT("    ")+Place : Street;
        }
        if(!Player->bDriving && Here.X < -25500. && Here.X>-28000. && Here.Y>16700. && Here.Y<31800.)
            Place=Here.X<-26400. && Here.Y>25700. && Here.Y<27900.?TEXT("North transept"):TEXT("Enclave    /    W 113 St");
        if(!Player->bDriving&&Here.Y>31100.&&Here.Y<53900.&&Here.X>-49000.&&Here.X<56000.)
            Place=Here.Y>42800.&&Here.X>-26600.&&Here.X<-17900.?TEXT("Morningside Pond"):
                Here.X<-24000.&&Here.X>-27400.?TEXT("West 113th Steps"):TEXT("Morningside Park");
        if (Game->Hospital52!=INDEX_NONE&&!Player->bDriving&&Here.X> -18300.&&Here.X< -14600.&&Here.Y>14000.&&Here.Y<21700.)
            Place=Here.X< -16900.?TEXT("Clark Building    /    W 114 St"):TEXT("Mount Sinai Morningside    /    W 114 St");
        if(Local51)
        {
            if(Here.X>=9020.&&Here.X<11580.)
                Place=Here.Y< -16600.?TEXT("Barnard Hall"):Here.Y< -15560.?TEXT("Barnard College"):
                    Here.Y< -12600.?TEXT("Broadway    /    W 117 St"):TEXT("Earl Hall Gate");
            else if(Here.X>1060.&&Here.X<4240.&&Here.Y< -15950.)Place=TEXT("Barnard    /    Reid Hall");
            else if(Here.X>4240.&&Here.X<7350.&&Here.Y< -15560.)Place=TEXT("Barnard    /    Sulzberger");
            else if(Here.X> -1590.&&Here.X<=1060.)
                Place=Here.Y> -12200.?TEXT("College Walk"):TEXT("Broadway    /    W 116 St");
            else if(Here.X> -4220.&&Here.X<= -1590.&&Here.Y< -11980.&&
                (Here.Y< -15600.||Here.Y> -12530.))Place=TEXT("M104    /    W 116 St");
            else if(Here.X> -9380.&&Here.X< -8420.&&Here.Y> -12500.)Place=TEXT("Lerner Gate");
            else if(Here.X<= -9380.&&Here.Y> -12500.&&Here.Y< -11600.)Place=TEXT("Columbia Bookstore");
        }
        if(Game->Metro48!=INDEX_NONE&&!Player->bDriving&&FMath::Abs(Here.Y+14100)<2020.&&Here.X>-7800.&&Here.X<8000.)
        {
            if(Feet<-265.&&Here.X> -6260.)
                Place=Feet>-570.?TEXT("116 St   /   Mezzanine"):
                    Here.Y>-14100.?TEXT("1   Uptown   /   125 St"):TEXT("1   Downtown   /   110 St");
            else if(Here.X>1060.&&Here.X<4020.&&Here.Y> -15950.)Place=TEXT("116 St   /   Columbia University");
            else if(Here.X<-4980.&&Here.X>-5980.&&Here.Y>-13000.)Place=TEXT("115 St   /   Exit only");
        }
        if(Game->Metro49!=INDEX_NONE&&FMath::Abs(Here.Y+14210.)<2070.&&FMath::Abs(Here.X-Line49::Cathedral)<4000.)
            Place=TEXT("110 St   /   Cathedral Parkway");
        if(Subway)Place=Rail.Inside?FString::Printf(TEXT("Broadway   /   Car %02d"),Rail.Car+1):
            Rail.Stop==0?TEXT("116 St   /   Columbia University"):TEXT("110 St   /   Cathedral Parkway");
        Label(Place, 49, 63, 22, Paper, 308);
        Box(Width - 418, Height - 91, 388, 54, Ink);
        Label(Player->SitStage47>0 ? TEXT("E   Stand up      V   View      Mouse   Look") :
            Player->ClosestSeat47()!=INDEX_NONE ? TEXT("E   Sit on bench     Shift   Jog") :
            Player->bDriving ? TEXT("W / S   Throttle     A / D   Steer     Space   Brake") :
            Player->bDrone ? TEXT("WASD   Fly     Q / E   Height     Shift   Fast") :
            Player->HasHero42() ? TEXT("WASD   Walk    Shift   Jog    Tab   Portrait") :
            TEXT("WASD   Walk     Shift   Run     Space   Jump"), Width-402, Height-84, 15, Paper, 355);
        Label(Player->bDriving ? TEXT("T  Park & exit    V  View     M  Map     H  HUD") :
            Player->bDrone ? TEXT("M   Map      F   Land      H   HUD      R   Reset") :
            Player->HasHero42() ? TEXT("Wheel   Zoom     V   View     M   Map     H   HUD") :
            (Player->bDoorNear36 ? TEXT("M   Map     E   Door     F   Fly     V   View     H   HUD") :
                TEXT("M   Map     Q / E   Floors     F   Fly     V   View     H   HUD")), Width-402, Height-62, 15, Azure, 355);
        if (Player->NearTaxi() || (Player->ToastEnd > GetWorld()->GetTimeSeconds() && Place != Player->Toast))
        {
            Box(30, 107, 344, 36, Ink);
            Label(Player->NearTaxi() ? TEXT("G    Drive yellow cab") : Player->Toast, 49, 115, 17, Gold, 307);
        }
    }

    // Fixed north-up footprint map, shared by the HUD and directory.
    Box(X, Y, Side, Side, Ink);
    const bool Follow=Game->District.Enabled() && !Large && (Player->bDriving || (Here.X<-19500 && Here.Y>11800) || !Game->MapBounds.IsInside(FVector2D(Here)));
    const FVector2D Center = (Follow||Local51||In114) ? FVector2D(Here) : Game->MapBounds.GetCenter();
    const double Unit = In114?Side/10300.:Local51?Side/9800.:(Side - (Large ? 64 : 20)) / (Follow ? ((Here.X<-19500 && Here.Y>11800 && !Player->bDriving)?14600.:32500.) : FMath::Max(1000., Game->MapBounds.GetSize().GetMax()));
    auto InMap=[&](FVector2D P){ return P.X>=X+3 && P.Y>=Y+3 && P.X<=X+Side-3 && P.Y<=Y+Side-3; };
    auto ProjectPoint = [&](const FVector2D& Point)
    {
        FVector2D D = (Point - Center) * Unit;
        return FVector2D(X + Side*.5 + D.Y, Y + Side*.5 - D.X);
    };
    auto Segment = [&](FVector2D A, FVector2D B, FLinearColor C, float Thickness)
    {
        if (Game->District.Enabled() && !(InMap(A)&&InMap(B)))
        {
            // Clip both ends of long links. Skipping links at the edges leaves gaps.
            const auto D=B-A;
            double L=0,H=1;
            auto Clip=[&](double P,double V,double Start,double End)
            {
                if (FMath::Abs(V)<.0001) return P>=Start && P<=End;
                const double Low=(Start-P)/V, High=(End-P)/V;
                L=FMath::Max(L,FMath::Min(Low,High)); H=FMath::Min(H,FMath::Max(Low,High));
                return L<H;
            };
            if (!Clip(A.X,D.X,X+3,X+Side-3) || !Clip(A.Y,D.Y,Y+3,Y+Side-3)) return;
            B=A+H*D;
            A+=L*D;
        }
        DrawLine(A.X*Scale, A.Y*Scale, B.X*Scale, B.Y*Scale, C, Thickness*Scale);
    };
    if(Subway&&!Large)
    {
        #include "RailMap49.inl"
    }
    for (const auto& Link:Game->District.Links)
        Segment(ProjectPoint(Link.A),ProjectPoint(Link.B),Line,Large?4.5f:2.4f);
    for (int32 I = 0; I < Game->Buildings.Num(); ++I)
    {
        const auto& B = Game->Buildings[I];
        const auto& V = B.Boundary;
        const bool Focus = Highlight == I;
        for (int32 K=0, J=V.Num()-1; K < V.Num(); J=K++)
            Segment(ProjectPoint(V[K]), ProjectPoint(V[J]), Focus ? Gold : Muted, Focus ? (Large ? 3 : 2) : (Large ? 1.4f : .75f));
    }
    if(In114)
    {
        #include "StreetMap52.inl"
    }
    else if(Local51)
    {
        #include "StreetMap51.inl"
    }
    else if(Game->Metro48!=INDEX_NONE)
    {
        for(const auto Q:{FVector2D(2730.,-14100.),FVector2D(Line49::Cathedral,-14210.)})
        {
            const auto P=ProjectPoint(Q);
            if(!InMap(P))continue;
            const double R=Large?11.:4.;
            Box(P.X-R,P.Y-R,2.*R,2.*R,FLinearColor(.82,.026,.028));
            if(Large)Label(TEXT("1"),P.X-4,P.Y-9,17,Paper);
        }
    }
    for (int32 I = 0; I < FMath::Min(10, Game->Landmarks.Num()); ++I)
    {
        const auto& L = Game->Places[Game->Landmarks[I]];
        const auto P = ProjectPoint(FVector2D(L.Feet));
        if (Follow && !InMap(P)) continue;
        const float Dot = Large ? 18 : 3;
        const float Offset = Large && FVector::Dist2D(Here,L.Feet) * Unit < 16. ? -22 : 0;
        Box(P.X+Offset-Dot*.5, P.Y-Dot*.5, Dot, Dot, Azure);
        if (Large)
        {
            Label(FString::FromInt((I+1)%10), P.X+Offset-4, P.Y-8, 15, Ink);
            if (I < 9)
            {
                const float Legend = X0 + 62 + (I%3)*206;
                Label(FString::Printf(TEXT("%d   %s"), I+1, *L.Name), Legend, Y0 + 733 + (I/3)*19, 15, Paper, 196);
            }
        }
    }
    if(!In114 && !Large && !Player->bDriving && Here.X<-19500 && Here.X>-34100 && Here.Y>11800 && Here.Y<35000)
    {
        const auto Path=Player->SurveyWalk36();
        for(int32 K=1;K<Path.Num();++K)
        {
            const bool Active=Player->WalkTarget36>=0 && ((Player->WalkSign36>0 && K>=Player->WalkTarget36) ||
                (Player->WalkSign36<0 && K<=Player->WalkTarget36+1));
            Segment(ProjectPoint(Path[K-1]),ProjectPoint(Path[K]),Active?Gold:Azure,Active?2.9f:1.7f);
        }
        for(int32 Node:{0,7,15})
        {
            auto Pt=ProjectPoint(Path[Node]);
            if(InMap(Pt)) Box(Pt.X-2.5,Pt.Y-2.5,5,5,Paper);
        }
    }
    if(!Large&&Here.Y>=31000.){
        const auto& Trail=Game->District.Route38;
        for(int32 J=1;J<Trail.Num();J++)
            Segment(ProjectPoint(FVector2D(Trail[J-1])),ProjectPoint(FVector2D(Trail[J])),Player->Trail38<0?Azure:Gold,Player->Trail38<0?1.8f:2.8f);
    }
    FVector2D Pin = ProjectPoint(FVector2D(Here));
    Pin.X = FMath::Clamp(Pin.X, X + 10., X + Side - 10.);
    Pin.Y = FMath::Clamp(Pin.Y, Y + 10., Y + Side - 10.);
    const double Bearing = FMath::DegreesToRadians(Player->GetControlRotation().Yaw);
    const FVector2D Forward(FMath::Sin(Bearing), -FMath::Cos(Bearing));
    const FVector2D Right(-Forward.Y, Forward.X);
    const double Size = Large ? 11 : 7;
    const auto Tip = Pin + Forward * Size;
    if (Game->Buildings.Num() >= 10)
    {
        const auto Taxi = ProjectPoint(FVector2D(Player->TaxiPoint()));
        if (InMap(Taxi)) Box(Taxi.X-3, Taxi.Y-3, 6, 6, Gold);
        if (Large && InMap(Taxi)) Label(TEXT("G   CAB"), Taxi.X - 8, Taxi.Y - 29, 14, Gold);
    }
    Segment(Tip, Pin - Forward * Size * .65 + Right * Size * .68, Gold, 3);
    Segment(Tip, Pin - Forward * Size * .65 - Right * Size * .68, Gold, 3);
    if (Large)
    {
        Label(TEXT("UPTOWN    /    W 122 ST"), X + 15, Y + 8, 14, Muted);
        Label(TEXT("W 114 ST"), X + 15, Y + Side - 22, 14, Muted);
        Label(TEXT("YOU"), Pin.X + 13, Pin.Y - 7, 14, Gold);
    }
    else Label(TEXT("M"), X + Side - 18, Y + Side - 21, 14, Azure);
}
