import bpy
import math


def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    for block in bpy.data.meshes:
        if block.users == 0:
            bpy.data.meshes.remove(block)
    for block in bpy.data.materials:
        if block.users == 0:
            bpy.data.materials.remove(block)
    for block in bpy.data.actions:
        if block.users == 0:
            bpy.data.actions.remove(block)


def create_material(name, color, roughness=0.5, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
    return mat


def create_head():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 0), segments=32, ring_count=16)
    head = bpy.context.active_object
    head.name = "head"
    head.data.name = "head_mesh"
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.transform.resize(value=(1.0, 1.2, 1.1))
    bpy.ops.object.mode_set(mode='OBJECT')
    return head


def create_eye(name, location):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, location=location, segments=16, ring_count=8)
    eye = bpy.context.active_object
    eye.name = name
    eye.data.name = f"{name}_mesh"
    return eye


def create_mouth():
    bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.05, location=(0, -0.4, -0.3))
    mouth = bpy.context.active_object
    mouth.name = "mouth"
    mouth.data.name = "mouth_mesh"
    mouth.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(rotation=True)
    return mouth


def setup_animation(head, eye_L, eye_R, mouth):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 48
    scene.render.fps = 24

    action = bpy.data.actions.new(name="FaceAnimation")
    head.animation_data_create()
    head.animation_data.action = action
    eye_L.animation_data_create()
    eye_L.animation_data.action = action
    eye_R.animation_data_create()
    eye_R.animation_data.action = action
    mouth.animation_data_create()
    mouth.animation_data.action = action

    fcurves = {}

    def get_fcurve(obj, data_path, index=-1):
        key = (obj.name, data_path, index)
        if key not in fcurves:
            if index >= 0:
                fc = action.fcurves.new(data_path=data_path, index=index)
            else:
                fc = action.fcurves.new(data_path=data_path)
            fcurves[key] = fc
        return fcurves[key]

    def add_keyframe(fc, frame, value, interpolation='BEZIER'):
        kf = fc.keyframe_points.insert(frame, value)
        kf.interpolation = interpolation
        return kf

    # Blinking: scale Z of eyes
    for eye in [eye_L, eye_R]:
        fc = get_fcurve(eye, "scale", 2)
        # Open eyes (frames 1, 12, 24, 36, 48)
        for f in [1, 12, 24, 36, 48]:
            add_keyframe(fc, f, 1.0)
        # Blink (frames 6, 18, 30, 42)
        for f in [6, 18, 30, 42]:
            add_keyframe(fc, f, 0.05)

    # Mouth movement: scale Y and Z for open/close and smile
    fc_scale_y = get_fcurve(mouth, "scale", 1)
    fc_scale_z = get_fcurve(mouth, "scale", 2)
    fc_loc_z = get_fcurve(mouth, "location", 2)
    fc_rot_x = get_fcurve(mouth, "rotation_euler", 0)

    # Mouth shapes over time
    # Frame 1: neutral
    add_keyframe(fc_scale_y, 1, 1.0)
    add_keyframe(fc_scale_z, 1, 1.0)
    add_keyframe(fc_loc_z, 1, -0.3)
    add_keyframe(fc_rot_x, 1, math.radians(90))

    # Frame 6: slight smile
    add_keyframe(fc_scale_y, 6, 1.2)
    add_keyframe(fc_scale_z, 6, 0.8)
    add_keyframe(fc_rot_x, 6, math.radians(95))

    # Frame 12: open mouth (surprise)
    add_keyframe(fc_scale_y, 12, 1.0)
    add_keyframe(fc_scale_z, 12, 1.5)
    add_keyframe(fc_loc_z, 12, -0.25)
    add_keyframe(fc_rot_x, 12, math.radians(85))

    # Frame 18: smile
    add_keyframe(fc_scale_y, 18, 1.3)
    add_keyframe(fc_scale_z, 18, 0.7)
    add_keyframe(fc_rot_x, 18, math.radians(100))

    # Frame 24: neutral
    add_keyframe(fc_scale_y, 24, 1.0)
    add_keyframe(fc_scale_z, 24, 1.0)
    add_keyframe(fc_loc_z, 24, -0.3)
    add_keyframe(fc_rot_x, 24, math.radians(90))

    # Frame 30: open mouth
    add_keyframe(fc_scale_y, 30, 0.9)
    add_keyframe(fc_scale_z, 30, 1.6)
    add_keyframe(fc_loc_z, 30, -0.2)
    add_keyframe(fc_rot_x, 30, math.radians(80))

    # Frame 36: frown
    add_keyframe(fc_scale_y, 36, 1.1)
    add_keyframe(fc_scale_z, 36, 0.8)
    add_keyframe(fc_rot_x, 36, math.radians(105))

    # Frame 42: open
    add_keyframe(fc_scale_y, 42, 1.0)
    add_keyframe(fc_scale_z, 42, 1.4)
    add_keyframe(fc_loc_z, 42, -0.28)
    add_keyframe(fc_rot_x, 42, math.radians(88))

    # Frame 48: neutral
    add_keyframe(fc_scale_y, 48, 1.0)
    add_keyframe(fc_scale_z, 48, 1.0)
    add_keyframe(fc_loc_z, 48, -0.3)
    add_keyframe(fc_rot_x, 48, math.radians(90))


def setup_camera():
    bpy.ops.object.camera_add(location=(0, -4, 0))
    cam = bpy.context.active_object
    cam.name = "Camera"
    cam.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.scene.camera = cam
    cam.data.lens = 50
    return cam


def setup_light():
    bpy.ops.object.light_add(type='SUN', location=(3, 3, 5))
    light = bpy.context.active_object
    light.name = "Sun"
    light.data.energy = 3.0
    bpy.ops.object.light_add(type='AREA', location=(-3, -2, 4))
    fill = bpy.context.active_object
    fill.name = "FillLight"
    fill.data.energy = 1.5
    fill.data.size = 4


def setup_render():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.render.resolution_x = 512
    scene.render.resolution_y = 512
    scene.render.film_transparent = True
    scene.cycles.samples = 64


def main():
    clear_scene()

    mat_skin = create_material("MatSkin", (0.95, 0.8, 0.7, 1.0), roughness=0.6, metallic=0.0)
    mat_eye = create_material("MatEye", (0.1, 0.1, 0.1, 1.0), roughness=0.1, metallic=0.0)
    mat_mouth = create_material("MatMouth", (0.6, 0.2, 0.2, 1.0), roughness=0.5, metallic=0.0)

    head = create_head()
    head.data.materials.append(mat_skin)

    eye_L = create_eye("eye_L", (-0.25, 0.85, 0.2))
    eye_L.data.materials.append(mat_eye)

    eye_R = create_eye("eye_R", (0.25, 0.85, 0.2))
    eye_R.data.materials.append(mat_eye)

    mouth = create_mouth()
    mouth.data.materials.append(mat_mouth)

    setup_animation(head, eye_L, eye_R, mouth)
    setup_camera()
    setup_light()
    setup_render()

    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath("//face.blend"))

    # Render first frame as preview
    bpy.context.scene.frame_set(1)
    bpy.ops.render.render(write_still=True)
    bpy.data.images['Render Result'].save_render(bpy.path.abspath("//face.png"))


if __name__ == "__main__":
    main()