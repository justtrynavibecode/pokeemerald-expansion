import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from boy import *
REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
walk=walk_frames()
# running: pass poses sit high, strides low and leaning forward
def run_frames():
    hf,hb,hs=head_front(),head_back(),head_side()
    f=[]
    f.append(compose(hf,body_front_pose(0)))
    f.append(compose(hb,body_back_pose(0)))
    f.append(compose(hs,body_side_pose(0)))
    f.append(compose(hf,body_front_pose(1),y0=5))
    f.append(compose(hf,body_front_pose(2),y0=5))
    f.append(compose(hb,body_back_pose(1),y0=5))
    f.append(compose(hb,body_back_pose(2),y0=5))
    f.append(compose(hs,body_side_pose(1),y0=5))
    f.append(compose(hs,body_side_pose(2),y0=5))
    return f
run=run_frames()
sheet(walk).save(REPO+'/graphics/object_events/pics/people/brendan/walking.png')
sheet(run).save(REPO+'/graphics/object_events/pics/people/brendan/running.png')
with open(REPO+'/graphics/object_events/palettes/brendan.pal','w',newline='\r\n') as fh:
    fh.write('JASC-PAL\n0100\n16\n')
    for c in PAL: fh.write('%d %d %d\n'%c)

print('ok')
