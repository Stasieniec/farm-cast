# Close-up of one cap with shallow focus. Same bed and arguments as block.py, different camera.
import sys,os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'block.py')).read()
cam='''
bpy.context.view_layer.update()
best=max(caps,key=lambda c:c[1]*2-(c[0].matrix_world.translation-Vector((.5,-1.05,0))).length*.35)
t=best[0].matrix_world.translation.copy()
S.render.resolution_y=int(W*.6)
cd.lens=62;cam.location=t+Vector((.62,-1.75,.42));cam.rotation_euler=(t+Vector((-.30,0,.10))-cam.location).to_track_quat('-Z','Y').to_euler()
cd.dof.use_dof=True;cd.dof.focus_distance=(t-cam.location).length-best[1]*.8;cd.dof.aperture_fstop=.9
'''
mark='from bpy_extras.object_utils'
assert src.count(mark)==1
exec(compile(src.replace(mark,cam+mark),'block.py','exec'))
