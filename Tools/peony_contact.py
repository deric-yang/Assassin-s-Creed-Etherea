"""Measure live game poses, not animation assets. Use a peonyShowRunBaton probe."""
import argparse
from pathlib import Path

import numpy as np

def audit(csv_file):
    rows = np.genfromtxt(csv_file, delimiter=',', names=True)
    drum = rows[rows['id']==141]
    assert len(drum)>1400 and np.ptp(drum['clock'])>38, 'incomplete measured performance'
    for side in (0, 1):
        hand = drum[drum['side']==side]
        print('palm',side,len(hand),'max distance to stick grip (cm)',hand['error'].max(),
              'elbow range',hand['joint'].min(),hand['joint'].max(), 'minimum hide clearance (cm)',hand['tip'].min())
        print('shaft misalignment (degrees)',hand['shaft'].max())
        assert hand['shaft'].max()<3.8
        assert hand['error'].max()<.14 and -.19 < hand['tip'].min()<.2
        assert hand['joint'].min()>22 and hand['joint'].max()<136
        assert (hand['tip']<1.).sum()>=30 and hand['tip'].max()>48

    # In each spectator's own component coordinates. Measure closing and
    # separation, facing direction, onset spread, and repeated contacts.
    seats = rows[rows['id']!=141]
    left = seats[seats['side']==0]
    right = seats[seats['side']==1]
    assert (left['clock']==right['clock']).all() and (left['id']==right['id']).all()
    clapping = (left['live']==1) & (left['blend']>.999)
    gap = np.linalg.norm(np.stack([left[k]-right[k] for k in ('x','y','z')]), axis=0)
    signed = left['x']-right['x']
    print('inward normals', min(side['dot'][clapping].min() for side in (left,right)),
          'minimum lateral separation',signed[clapping].min())
    for side in (left,right):
        assert side['dot'][clapping].min()>.85
        assert side['joint'][clapping].max()<138
    assert signed[clapping].min()>=-.5
    unique = []
    for seat in range(144,162):
        me = left['id']==seat
        hits = clapping[me] & (gap[me]<3.5)
        times = left[me]['clock'][1:][hits[1:] & ~hits[:-1]]
        assert len(times)>4 and gap[me & clapping].max()>16.,seat
        unique.append(times)
    counts = [len(t) for t in unique]
    print('contacts per seat',counts)
    assert len(set(counts))>=4
    stamps = sorted(t[0] for t in unique)
    wave = [t for t in stamps if t<stamps[0]+1.45]
    print('first wave',len(wave),'reaction spread (seconds)',round(wave[-1]-wave[0],3))
    assert 9<=len(wave)<18 and wave[-1]-wave[0]>.325


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv_file',type=Path)
    audit(p.parse_args().csv_file)
