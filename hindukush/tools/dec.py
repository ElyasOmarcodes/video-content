import bpy,sys
src,dst,tri,tex=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
for im in bpy.data.images:
    if im.size[0]>tex: im.scale(tex,tex)
ms=[o for o in bpy.data.objects if o.type=='MESH' and o.data.uv_layers]; tot=sum(len(o.data.polygons) for o in ms)
for o in ms:
    if tot>tri:
        m=o.modifiers.new('d','DECIMATE'); m.ratio=tri/tot
        o.modifiers.move(len(o.modifiers)-1,0)
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_image_format='JPEG',export_jpeg_quality=88,export_animations=True,export_skins=True)
print('OK',dst,tot,[len(o.data.polygons) for o in ms])
