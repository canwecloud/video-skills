"""renders the picture printed on the photo: evening sea, from the first film's ocean set"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../undersea-cables-hindi/v2"); sys.argv+=["--spp","40"]
from lib import *; import lib as L
reset(.1); o=ocean(); octick(o,2.); s=L.S; s.render.resolution_x=900; s.render.resolution_y=900; look((0,-3,2.1),(-20,85,4),34); s.render.filepath=os.path.dirname(os.path.abspath(__file__))+"/tex/photo.png"; s.render.image_settings.file_format="PNG"; bpy.ops.render.render(write_still=True)
