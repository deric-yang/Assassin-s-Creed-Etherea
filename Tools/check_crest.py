"""Bound the discrepancy between the shader wave function and the 20 cm river mesh.
Numerical test only. Samples both triangle diagonals so it is independent of export order.
"""
import ast,math,json
from pathlib import Path
import numpy as np
from check_afterdrop import meshes,ROOT
WAVES=ast.literal_eval(next(n.value for n in ast.parse((ROOT/'Tools/current.py').read_text(encoding='utf-8-sig')).body
                          if isinstance(n,ast.Assign) and n.targets[0].id=='PACKETS'))[:8]
def surface(x,y,t):
    bank=np.clip((abs(x)-7.3)/(13.-7.3),0.,1.)
    bank*=bank*(3.-2.*bank)
    u=x+.098*np.sin(.78*y-.422*t+x*.31)+.071*np.cos(.793*x-1.14*y+.37*t)
    v=y+.087*np.sin(.52*x+.321*t-.19*y)+.06*np.cos(.398*x-.44*t+1.16*y)
    h=0.
    for length,angle,steep,phi in WAVES:
        k=math.tau/length
        a,b=math.cos(math.radians(angle)),math.sin(math.radians(angle))
        w=math.sqrt(9.81*k)+.24*k*b
        h+=np.sin((a*k)*u+(b*k)*v-w*t+phi)*steep/k
    return h*(1.-.54*bank)
def errors(x,y,t):
    dx=26.12/132
    fx,fy=(x+13.06)/dx,y*5
    rx,ry=fx%1.,fy%1.
    x0=x-dx*rx
    y0=y-.2*ry
    a=surface(x0,y0,t)
    b=surface(x0+dx,y0,t)
    c=surface(x0,y0+.2,t)
    d=surface(x0+dx,y0+.2,t)
    triangle=a+(b-a)*rx+(c-a)*ry
    cross=a-b-c+d
    sample=surface(x,y,t)
    return sample-triangle-np.maximum(0.,rx+ry-1.)*cross,sample-triangle-np.minimum(rx,ry)*cross,sample
def main():
    (rain,uv),_=meshes()
    p=rain.astype('d').mean(1)[::4]
    origin=p[:,:2]+(p[:,2,None]+1.85)*[.045,-.019]
    phase=(np.floor(uv[::4,0,0])+.5)/256.
    every=1./((.478+.163*np.mod(phase*149.193,1.))*8./9.)
    out=[]
    for row in range(-4,5):
        for cycle in range(1,10):
            t=((24.42+1.85)/27.-phase+cycle)*every
            x,y=origin.T
            out.append(errors(x,y+row*18,t))
    a,b,h=np.concatenate(out,axis=1)*1000
    samples=np.concatenate((a,b))
    result=dict(pairs=len(a),triangles=len(samples),height_mm=[float(h.min()),float(h.max())],
        error_mm=[float(samples.min()),float(samples.max())],p99_mm=float(np.quantile(abs(samples),.99)),
        static_p99_mm=float(np.quantile(abs(h),.99)),centre_below=int((samples< -13.).sum()))
    assert not result['centre_below'] and result['p99_mm']<3. and max(h)<40.
    print(result)
    (ROOT/'QA/CrestRain.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
