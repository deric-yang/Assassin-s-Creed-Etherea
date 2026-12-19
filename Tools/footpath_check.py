"""Run RiverFootpath.h against sampled street origins and the actual family
marks. Kinematic waypoint continuity only. Collision and input are tested
separately in UE with eddy*BookHomeKeysHint. Requires an x64 MSVC toolset.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,math,json,os,winreg
ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'Source'/'Bianjing'
QA=ROOT/'QA'/'Quay'
SHIM=r"""
#include <cmath>
#include <vector>
#include <algorithm>
using int32=int;
struct FMath {
    static double Abs(double x){return std::abs(x);}
};
struct FVector2D {
    double X,Y;
    FVector2D(double x,double y): X(x),Y(y){}
    static double DistSquared(FVector2D a,FVector2D b){return (a.X-b.X)*(a.X-b.X)+(a.Y-b.Y)*(a.Y-b.Y);}
    static double Distance(FVector2D a,FVector2D b){return std::sqrt(DistSquared(a,b));}
};
template <class T> struct TArray {
    std::vector<T> v;
    void Reserve(int n){v.reserve(n);}
    void Add(T x){v.push_back(x);}
    const T& Last()const{return v.back();}
    int Num()const{return int(v.size());}
    void Pop(){v.pop_back();}
    const T& operator[](int i)const{return v[i];}
};
"""
RUNNER=r"""
#include <cstdio>
#include "RiverFootpath.h"
int main(){
  int k,idx,waiting;
  double ay,ax,by,bx,step;
  while(std::scanf("%d%lf%lf%d%d%lf%lf%lf",&idx,&ax,&ay,&k,&waiting,&bx,&by,&step)==8){
    FVector2D A(ax,ay), B(bx,by);
    if(waiting)B=RiverPath::WaitFor(k,B);
    bool lamp=k<0;
    double estimate=RiverPath::Length(RiverPath::To(A,B,lamp));
    const double radius=waiting?.54:1.36;
    const int max=int((estimate*1.46+7.)/step);
    int backwards=0;
    double prevX=0.,prevY=0.;
    int n=0;
    while(n<max && FVector2D::Distance(A,B)>radius){
      auto p=RiverPath::To(A,B,lamp);
      auto C=p[1];double d=FVector2D::Distance(A,C);
      if(d<.00001)break;
      double ux=(C.X-A.X)/d,uy=(C.Y-A.Y)/d;
      if(ux*prevX+uy*prevY<-.75)++backwards;
      prevX=ux;prevY=uy;
      A.X+=step*ux;A.Y+=step*uy;++n;
    }
    if(FVector2D::Distance(A,B)>radius)
      std::printf("%d,%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d\n",idx,k,ax,ay,B.X,B.Y,A.X,A.Y,step,backwards);
  }
}"""
def compiler():
    v=Path(os.environ['ProgramFiles(x86)'])/'Microsoft Visual Studio'/'Installer'/'vswhere.exe'
    out=subprocess.check_output([str(v),'-latest','-products','*','-find','VC/Tools/MSVC/*/bin/Hostx64/x64/cl.exe','-utf8']).decode('utf-8')
    cl=Path(out.splitlines()[-1])
    tools=cl.parents[3]
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\Microsoft\Windows Kits\Installed Roots') as key:
        sdk=Path(winreg.QueryValueEx(key,'KitsRoot10')[0])
    def pick(d):return (d/'um'/'x64'/'kernel32.lib').is_file()
    sdk=next(p for p in (sdk,Path(os.environ['ProgramFiles(x86)'])/'Windows Kits'/'10') if (p/'Lib').is_dir())
    lib=max(x for x in (sdk/'Lib').iterdir() if pick(x))
    inc=sdk/'Include'/lib.name
    env=os.environ.copy()
    env.update(INCLUDE=os.pathsep.join(str(x) for x in (tools/'include',inc/'ucrt',inc/'shared',inc/'um')),
        LIB=os.pathsep.join(str(x) for x in (tools/'lib'/'x64',lib/'um'/'x64',lib/'ucrt'/'x64')))
    return cl,env

def trials():
    data=json.loads((ROOT/'Content/River/Data/Households.json').read_text(encoding='utf-8-sig'))
    stops=[(ax,ay) for ax in (-16.25,-13.21,13.21,16.0) for ay in (-36.0,-17.53,-2.29,-1.5,-.65,7.17,18.,32.)]
    stops.extend([(-31,-1.5),(-23,-.9),(-28,1.4),(-51.,45.),(47.,-2.85),(59.,0.),(92.,-4.5),(37.,-3.),(24.,.17),(20.,-2.3),(8.,-1.5),(-6.,-1.5),(0.,-1.5),(0.,-3.1),(21.79,-35.55)])
    targets=[]
    for k,group in enumerate(data['programmes']):
        for row in group['frames'][::data['rate']]:
            a,b=row[:2],row[4:6]
            apart=math.dist(a,b)>2.02
            targets.append((k,int(apart),*(a if apart else b)))
    targets+= [(-1,0,x,y) for x in (-8.7,9.2) for y in (-17.,7.4,-26.3,19.3)]
    for i,(x,y) in enumerate(stops):
        for k,act,a,b in sorted(set(targets)):
            for step in (.11,.22,.32):yield f"{i} {x} {y} {k} {act} {a} {b} {step}"
def run():
    cl,env=compiler()
    QA.mkdir(parents=True,exist_ok=True)
    paths=list(trials())
    with TemporaryDirectory(prefix='path-',dir=QA) as temp:
        folder=Path(temp)
        (folder/'CoreMinimal.h').write_text(SHIM)
        (folder/'test.cpp').write_text(RUNNER)
        subprocess.run([str(cl),'/nologo','/O2','/EHsc','/std:c++20','/I.',f'/I{HERE}','test.cpp'],cwd=temp,env=env,check=True)
        lines=subprocess.check_output([str(folder/'test.exe')],input='\n'.join(paths).encode('ascii')).decode('ascii').splitlines()
    (QA/'Miss.csv').write_text('\n'.join(['id,k,x,y,bx,by,endx,endy,step,reversals']+lines)+'\n')
    print(len(paths),'static approaches',len(lines),'unresolved')
    print('\n'.join(lines[:4]))
    if lines:raise SystemExit(1)

if __name__=='__main__':run()
