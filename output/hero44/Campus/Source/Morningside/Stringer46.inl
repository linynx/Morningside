#pragma once

namespace
{
// The two inner stringer faces were exported with identical winding. At
// Y=+2007 the stair is on the -Y side. Retain the original geometry, including
// the 6 cm fascia below the cap and all existing collision flags.
bool ReverseStringer46(const FVector& A, const FVector& B, const FVector& C)
{
    if (FMath::Abs(A.Y-2007.)>.01 || FMath::Abs(B.Y-2007.)>.01 || FMath::Abs(C.Y-2007.)>.01)
        return false;
    if (((C-A) ^ (B-A)).Y<=0.) return false;  // already inward, or degenerate

    // Only accept the five panels under the two runs and their landings.
    constexpr double X[] = {4000.,4018.,4479.,4700.,5161.,5400.};
    constexpr double Cap[] = {334.,334.,475.,475.,617.,648.};
    const double Start = FMath::Min3(A.X,B.X,C.X);
    const double End = FMath::Max3(A.X,B.X,C.X);
    for (int32 I=0; I<5; ++I)
    {
        if (FMath::Abs(Start-X[I])>.01 || FMath::Abs(End-X[I+1])>.01) continue;
        for (const FVector* P : {&A,&B,&C})
        {
            const int32 J = FMath::Abs(P->X-Start)<.01 ? I : I+1;
            if (FMath::Abs(P->X-X[J])>.01) return false;
            if (FMath::Abs(P->Z-281.)>.01 && FMath::Abs(P->Z-Cap[J])>.01 &&
                FMath::Abs(P->Z-(Cap[J]-6.))>.01) return false;
        }
        return true;
    }
    return false;
}
}
