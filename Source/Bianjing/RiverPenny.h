#pragma once

#include "CoreMinimal.h"

// The locations are independent. Infer the next useful stop from the actual
// contents of the satchel so partial and older saves need no extra stage flag.
namespace River::Penny
{
    enum ELead { Inn, Kitchen, Chemist, Landing, Letter };
    inline ELead Next(const TSet<FString>& Bag)
    {
        if(Bag.Contains(TEXT("FirstFare")))return Letter;
        if(!Bag.Contains(TEXT("SeamBowl")))return Inn;
        if(!Bag.Contains(TEXT("FoldGauge")))return Kitchen;
        if(!Bag.Contains(TEXT("PeelWeight")))return Chemist;
        return Landing;
    }

    inline const TCHAR* Hint(ELead Stop)
    {
        switch(Stop)
        {
        case Inn:     return TEXT("去汴梁酒家，给早行客盛碗汤。");
        case Kitchen: return TEXT("去麦香汤饼，帮春荞拉一回面。");
        case Chemist: return TEXT("济生药铺的柜台上有杆秤，去称一包陈皮。");
        case Landing: return TEXT("过柳桥，到双汊埠连廊下找摆渡的胡二伯。");
        default:      return TEXT("蓉儿的来信，收在信札「明早我撑船」里。");
        }
    }
}
