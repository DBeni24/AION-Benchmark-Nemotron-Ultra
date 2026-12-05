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


def create_body():
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
    body = bpy.context.active_object
    body.name = "body"
    body.data.name = "body_mesh"
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.transform.resize(value=(1.2, 0.8, 0.6))
    bpy.ops.object.mode_set(mode='OBJECT')
    return body


def create_wheel(name, location):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.4, depth=0.3, location=location)
    wheel = bpy.context.active_object
    wheel.name = name
    wheel.data.name = f"{name}_mesh"
    wheel.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(rotation=True)
    return wheel


def create_sensor():
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.5, location=(0, -0.9, 1.5))
    sensor = bpy.context.active_object
    sensor.name = "sensor"
    sensor.data.name = "sensor_mesh"
    return sensor


def setup_camera():
    bpy.ops.object.camera_add(location=(5, -5, 4))
    cam = bpy.context.active_object
    cam.name = "Camera"
    cam.rotation_euler = (math.radians(65), 0, math.radians(45))
    bpy.context.scene.camera = cam
    return cam


def setup_light():
    bpy.ops.object.light_add(type='SUN', location=(5, 5, 10))
    light = bpy.context.active_object
    light.name = "Sun"
    light.data.energy = 5.0
    bpy.ops.object.light_add(type='AREA', location=(-3, -3, 5))
    fill = bpy.context.active_object
    fill.name = "FillLight"
    fill.data.energy = 2.0
    fill.data.size = 3


def setup_render():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.render.resolution_x = 512
    scene.render.resolution_y = 512
    scene.render.film_transparent = True
    scene.cycles.samples = 64


def main():
    clear_scene()

    mat_blue = create_material("MatBlue", (0.1, 0.3, 0.8, 1.0), roughness=0.3, metallic=0.2)
    mat_dark = create_material("MatDark", (0.1, 0.1, 0.1, 1.0), roughness=0.7, metallic=0.1)
    mat_sensor = create_material("MatSensor", (0.9, 0.2, 0.1, 1.0), roughness=0.2, metallic=0.5)

    body = create_body()
    body.data.materials.append(mat_blue)

    wheel_positions = [
        ("wheel_FL", (-0.8, 0.65, 0.3)),
        ("wheel_FR", (0.8, 0.65, 0.3)),
        ("wheel_RL", (-0.8, -0.65, 0.3)),
        ("wheel_RR", (0.8, -0.65, 0.3)),
    ]
    for name, loc in wheel_positions:
        wheel = create_wheel(name, loc)
        wheel.data.materials.append(mat_dark)

    sensor = create_sensor()
    sensor.data.materials.append(mat_sensor)

    setup_camera()
    setup_light()
    setup_render()

    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath("//object.blend"))
    bpy.ops.render.render(write_still=True)
    bpy.data.images['Render Result'].save_render(bpy.path.abspath("//object.png"))


if __name__ == "__main__":
    main()