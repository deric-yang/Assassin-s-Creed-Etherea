"""Negative controls on private, in-memory copies of a good silk capture."""
from pathlib import Path
import argparse

import numpy as np
from ribbon_review import analyse, check, clock_rates, intercepted, read


def variable_clocks():
    dt = np.tile([.015,.025],1000)
    end = np.cumsum(dt)
    good = np.column_stack((27.+end-dt, dt, (29.+end)%40.))
    rate, steps = clock_rates(good,True)
    if rate!=50 or not np.array_equal(steps,dt):
        raise AssertionError('Wrong variable clock')

    def reject(rows,message):
        try:
            clock_rates(rows,True)
        except ValueError as err:
            if message not in str(err):
                raise
        else:
            raise AssertionError('Accepted clock error ' + message)

    reject(np.delete(good,110,axis=0),'Missing frames')
    reject(good[:-6],'complete real-time')
    for index in [0,2]:
        frozen = good.copy()
        frozen[4,index] = frozen[3,index]
        reject(frozen,'Missing frames')
        # A variable step distinguishes the clock captured at the start
        # of Tick from the performance clock already advanced by this dt.
        swapped = good.copy()
        swapped[:,index] += dt if index==0 else -dt
        reject(swapped,'Missing frames')
    print('Verified both clocks across a wrap, a cut, a short take, freezes and swaps')


def exercise(trace):
    def require(data, expected):
        try:
            check(analyse(data,False))
        except ValueError as error:
            if not expected or expected not in str(error):
                raise
            print('Rejected', str(error))
        else:
            if expected:
                raise AssertionError('Missed ' + expected)
            print('Accepted original')

    require(trace,None)
    n = len(trace)//3
    broken = trace.copy()
    broken[n,25]+=1.0  # move the attachment but keep the mesh pose
    require(broken,'pin_cm')

    broken = trace.copy()
    silk = broken[:,25:].reshape(len(trace),2,246,3)[:,:,1:].reshape(len(trace),2,49,5,3)
    # Keep the centreline, reverse the breadth of only the terminal segment.
    silk[n,0,-1] = silk[n,0,-1,::-1].copy()
    require(broken,'twist_deg_60')

    # Collapse a triangle at an inner rail. Neither edge nor midline moves.
    broken = trace.copy()
    silk = broken[:,25:].reshape(len(trace),2,246,3)[:,:,1:].reshape(len(trace),2,49,5,3)
    silk[n,1,14,1] = silk[n,1,14,0]
    require(broken,'Collapsed triangle')

    # An otherwise perfect recording with one frozen clock must also fail.
    broken = trace.copy()
    broken[n,2] = broken[n-1,2]
    require(broken,'Missing frames')

    square = np.array([[[[[-1.,-1.,1.],[-1.,1.,1.]],[[1.,-1.,1.],[1.,1.,1.]]]]])
    camera = np.zeros((1,3))
    for target,count in [([1.,-1.,2.],1),([-1.,1.,2.],1),([3.,0.,2.],0),
                         ([.4,0.,.5],0),([0.,0.,-2.],0),([1.,0.,0.],0)]:
        if intercepted(camera,np.array([target]),square)!=count:
            raise AssertionError(target)
    print('Verified both triangles, two misses, a rear point and a parallel ray')


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('take',type=Path)
    folder = cli.parse_args().take
    variable_clocks()
    exercise(read(folder)[0])
