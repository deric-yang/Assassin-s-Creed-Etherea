"""Contact surfaces for books. Run from the local art checkout with Mien GLBs.

At a fixed wrist orientation only the convex hull can touch the back or
the edge of the book first. Blended points near the cuff need the
forearm weight too, since they have a different effective orientation.
Work in centimetres about the hand in bind
space. This makes contact independent of imported bone axes. Animation
workers only see a static view of the hull selected on the game thread.
"""
from pathlib import Path
import argparse
from hashlib import sha256
import numpy as np
from scipy.spatial import ConvexHull
from stride_rig import Rig

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'Source/Bianjing/RiverReaderPads.inl'
BODIES = ['Runner', 'Traveller', 'InkMaster', 'Herbalist', 'Musician',
          'Embroiderer', 'Merchant', 'Baker', 'Cantor', 'GateClerk', 'SilkDyer']


# Elevation of the extended thumb and rise of the palm towards the
# fingertips, measured on the posed T meshes. Positive first component
# turns +Z towards the thumb, positive second lowers the fingertips.
# A baker's hands and the embroiderer's hands are edge-on in bind pose.
GRIPS = {'Embroiderer': (1.54, .124), 'Baker': (1.58, .31),
         'Herbalist': (.57, -.206), 'Merchant': (.17, .319)}


def make():
    lines = ['// Tools/reader_touch.py, centimetre contact hulls in bind space.']
    total = 0
    for name in BODIES:
        rig = Rig(name, 'Mien')
        file = ROOT/'SourceAssets/Characters'/name/'Prepared/Mien'/(name+'.glb')
        lines.append('// '+name+'  '+sha256(file.read_bytes()).hexdigest())
        lines.append('if(Role==TEXT("'+name+'"))')
        lines.append('{')
        for i,side in enumerate('lr'):
            bone = 'hand_'+side
            local = (rig.v-rig.P[bone])[:,[0,2,1]]*100.
            w = rig.weight([bone])
            shape = local[w>.8]
            rigid = local[w>.999]
            seam = (w>=.498) & (w<=.999)
            hull = rigid[ConvexHull(rigid).vertices] if len(rigid)>4 else rigid
            corners = np.vstack([np.column_stack([hull, np.zeros(len(hull))]),
                                 np.column_stack([local[seam], 1.-w[seam]])])
            # Consolidate seams at identical positions after quantisation.
            corners = np.unique(np.rint(corners*[100.,100.,100.,10000.]).astype(int),axis=0)
            sign = 1. if not i else -1.
            roll, pitch = GRIPS.get(name, (0., 0.))
            s, c = np.sin(roll), np.cos(roll)
            u = np.array([0., c, s])
            normal = np.cos(pitch)*np.array([0., -s, c]) + np.sin(pitch)*np.array([sign, 0., 0.])
            along = np.cross(u, normal)
            length = np.quantile(np.abs(shape @ along), .555)
            # The merchant's thick cuff is the first part to meet the
            # underside. Put the heel above the near rim of the volume.
            if name == 'Merchant':
                length = min(length, 8.72)
            center = np.median(shape @ u)
            deep = np.min(shape @ normal)
            pad = sign*length*along + center*u + deep*normal
            assert 5.<length<20. and len(shape)>120
            total += len(corners)
            print(name, bone, len(shape), len(corners))
            lines.extend([f'    if(K=={i})', '    {', '        static constexpr FRiverContact::FPadSample Skin[]={'])
            def point(p):
                return '{'+','.join(f'{v*.01:.2f}f' for v in p[:3])+f',{p[3]*.0001:.4f}f'+'}'
            for j in range(0,len(corners),4):
                lines.append('            '+','.join(map(point,corners[j:j+4]))+',')
            lines.extend(['        };','        Hand.ContactHull=Skin;'])
            def xyz(vec):
                return 'FVector('+','.join(f'{v:.6f}' for v in vec)+')'
            if roll or pitch:
                lines.extend([f'        static const FQuat Basis=FRotationMatrix::MakeFromXZ({xyz(along)},',
                              f'            {xyz(normal)}).ToQuat().Inverse();',
                              '        Align=Basis;'])
            lines.extend([f'        return {xyz(pad)};',
                          '    }'])
        lines.append('}')
    print(total,'points')
    return ('\n'.join(lines)+'\n').encode()


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--verify',action='store_true')
    args = p.parse_args()
    data = make()
    if args.verify:
        assert data==OUT.read_bytes()
    else:
        OUT.write_bytes(data)
