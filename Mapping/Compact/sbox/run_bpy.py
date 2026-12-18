import sys,runpy
script=sys.argv[1]; sys.argv=['blender','--',*sys.argv[2:]]
import bpy
runpy.run_path(script,run_name='__main__')
