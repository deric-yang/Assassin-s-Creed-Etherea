"""Re-use nine fixed world cells around the camera. The shader advances droplets in real time."""
from tide import *
from river_cast import prop
CELLS=[(a,b) for a in [-1,0,1] for b in [-1,0,1]]
def stage():
    for i in range(9):
        a=prop('Rain'+str(i),'Rain')
        c=a.static_mesh_component;c.set_cast_shadow(False)
        setp(c,visible_in_ray_tracing=False,affect_distance_field_lighting=False,bounds_scale=1.15)
    if not NOCAST:
        for i in range(8):
            a=prop('Wake'+str(i),'Froth')
            c=a.static_mesh_component;c.set_cast_shadow(False)
            setp(c,visible_in_ray_tracing=False,affect_distance_field_lighting=False,bounds_scale=1.16)
class Weather:
    def __init__(self,actors):
        self.cells={(j%3,j//3):actors['Rain'+str(j)] for j in range(9)}
        self.previous=None;self.shifts=0
        self.wakes=[actors['Wake'+str(i)] for i in range(8)] if not NOCAST else []
        self.arranged=False
    def step(self,p):
        eye=p.cam.get_actor_location()
        a=round(eye.x/1800);b=round(eye.y/1800)
        if self.previous!=(a,b):
            for dx,dy in CELLS:
                i=a+dx;j=b+dy
                item=self.cells[(i%3,j%3)]
                if self.previous and abs(i-self.previous[0])<=1 and abs(j-self.previous[1])<=1:continue
                item.set_actor_location(V(i*1800,j*1800,0.),False,True)
                self.shifts+=1
            self.previous=(a,b)
        if p.crowd:
            f=p.crowd.fleet
            for i,o in enumerate(self.wakes):
                boat=f.boats[i]
                if not self.arranged:
                    s=boat['s']*(.871 if boat['hull']=='Ferry' else 1)
                    o.set_actor_scale3d(V(s,s,1.))
                if self.arranged and (abs(boat['y']-eye.y*.01)>42 or abs(eye.x)>4300) and (i+p.crowd.frame)%5:continue
                o.set_actor_location_and_rotation(V(100*boat['x'],100*boat['y'],-185.4),rot(boat['yaw']),False,True)
        self.arranged=True
