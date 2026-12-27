# Ciels HDRI Poly Haven (CC0) : écrête le disque solaire (le soleil du moteur fait les ombres et les reflets) et écrit /tmp/hdri/ciel_*.exr
import bpy,numpy as np
sc=bpy.context.scene;st=sc.render.image_settings;st.file_format='OPEN_EXR';st.color_depth='16';st.exr_codec='ZIP';sc.view_settings.view_transform='Standard'
for f,n in (('kloofendal_48d_partly_cloudy_puresky_4k','ciel_jour'),('qwantani_sunset_puresky_2k','ciel_couchant'),('qwantani_night_puresky_2k','ciel_nuit')):
    im=bpy.data.images.load(f'/tmp/hdri/{f}.exr');w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(-1,4);a[:,:3]=np.minimum(a[:,:3],40)
    o=bpy.data.images.new(n,w,h,float_buffer=True);o.colorspace_settings.name='Linear Rec.709';o.pixels.foreach_set(a.ravel());o.filepath_raw=f'/tmp/hdri/{n}.exr';o.save_render(f'/tmp/hdri/{n}.exr',scene=sc)
    b=bpy.data.images.load(f'/tmp/hdri/{n}.exr');c=np.empty(w*h*4,np.float32);b.pixels.foreach_get(c);print('HD',n,abs(c.reshape(-1,4)[:,:3]-a[:,:3]).mean(),a[:,:3].mean())
