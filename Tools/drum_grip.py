"""Pose the drummer's thumb over a diagonal staff. Same original rig."""
from handcraft import generate
from mien_shapes import write

if __name__=='__main__':
    generate('Fisher','DrumGrip',True,'lr')
    write('Fisher','DrumGrip')
