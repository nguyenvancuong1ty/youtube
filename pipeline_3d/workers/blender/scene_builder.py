"""Runs inside Blender and realizes a single validated shot request.

The Phase 1 fallback asset library is intentionally procedural. Replacing an
asset ID with a GLB/FBX import in later phases does not change the timeline API.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.shot_grammar.cameras import CAMERA_PRESET_SPECS


def parse_args() -> argparse.Namespace:
    separator = sys.argv.index("--") if "--" in sys.argv else len(sys.argv)
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", required=True)
    return parser.parse_args(sys.argv[separator + 1:])


def clear_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for block in datablocks:
            if block.users == 0:
                datablocks.remove(block)


def material(name: str, color: tuple[float, float, float, float], metallic: float = 0.0, roughness: float = 0.5):
    result = bpy.data.materials.new(name)
    result.diffuse_color = color
    result.use_nodes = True
    principled = result.node_tree.nodes.get("Principled BSDF")
    principled.inputs["Base Color"].default_value = color
    principled.inputs["Metallic"].default_value = metallic
    principled.inputs["Roughness"].default_value = roughness
    return result


def point_camera(camera: bpy.types.Object, target: Vector) -> None:
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()


def add_sun() -> None:
    bpy.ops.object.light_add(type="SUN", location=(4, -4, 8))
    sun = bpy.context.object
    sun.data.energy = 2.5
    sun.rotation_euler = (math.radians(28), math.radians(-18), math.radians(32))
    bpy.ops.object.light_add(type="AREA", location=(-4, -3, 3))
    fill = bpy.context.object
    fill.data.energy = 600
    fill.data.shape = "DISK"
    fill.data.size = 5
    point_camera(fill, Vector((0, 0, 0)))


def add_ocean(storm: bool = False) -> None:
    ocean = material("Ocean", (0.005, 0.08, 0.19, 1.0), metallic=0.15, roughness=0.18)
    bpy.ops.mesh.primitive_plane_add(size=250, location=(0, 0, 0))
    plane = bpy.context.object
    plane.name = "Ocean"
    plane.data.materials.append(ocean)
    modifier = plane.modifiers.new("OceanWaves", "DISPLACE")
    texture = bpy.data.textures.new("OceanNoise", type="CLOUDS")
    texture.noise_scale = 1.8
    modifier.texture = texture
    modifier.strength = 0.65 if storm else 0.22
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, location=(0, 0, -120))
    sky = bpy.context.object
    sky.name = "SkyDome"
    sky.scale = (150, 150, 150)
    sky.data.materials.append(material("Sky", (0.012, 0.045, 0.12, 1.0), roughness=1.0))
    bpy.ops.object.shade_smooth()


def add_ground(color: tuple[float, float, float, float], roughness: float = 0.9) -> bpy.types.Object:
    bpy.ops.mesh.primitive_plane_add(size=100)
    ground = bpy.context.object
    ground.name = "Ground"
    ground.data.materials.append(material("Ground", color, roughness=roughness))
    return ground


def add_environment(environment: str) -> None:
    if environment == "OPEN_OCEAN":
        add_ocean()
    elif environment == "STORM_OCEAN":
        add_ocean(storm=True)
        bpy.context.scene.world.color = (0.005, 0.008, 0.015)
    elif environment in {"COAST", "BEACH"}:
        add_ground((0.42, 0.24, 0.08, 1))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=(0, 14, -11))
        water = bpy.context.object
        water.scale = (9, 9, 1)
        water.data.materials.append(material("CoastalWater", (0.01, 0.16, 0.22, 1), metallic=0.1, roughness=0.25))
    elif environment == "DESERT":
        add_ground((0.42, 0.20, 0.06, 1))
    elif environment == "MOUNTAIN":
        add_ground((0.09, 0.11, 0.12, 1))
        for x, y, scale in ((-7, 6, 4), (0, 8, 6), (8, 7, 5)):
            bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=scale, radius2=0, depth=scale * 2, location=(x, y, scale - 0.2))
            bpy.context.object.data.materials.append(material(f"Mountain{x}", (0.08, 0.1, 0.12, 1), roughness=0.95))
    elif environment == "FOREST":
        add_ground((0.04, 0.14, 0.05, 1))
        for index in range(16):
            x = ((index * 19) % 13) - 6
            y = 4 + ((index * 11) % 12)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.18, depth=3, location=(x, y, 1.5))
            trunk = bpy.context.object
            trunk.data.materials.append(material("Trunk", (0.12, 0.04, 0.01, 1), roughness=1))
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.2, depth=3, location=(x, y, 4))
            bpy.context.object.data.materials.append(material("Foliage", (0.01, 0.18, 0.03, 1), roughness=0.85))
    elif environment == "CITY":
        add_ground((0.04, 0.045, 0.055, 1))
        for index in range(12):
            x = ((index * 7) % 11) - 5
            y = 4 + ((index * 13) % 11)
            height = 2 + (index % 4) * 1.7
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, height / 2))
            building = bpy.context.object
            building.scale = (1.1, 1.1, height)
            building.data.materials.append(material("Building", (0.08, 0.1, 0.15, 1), metallic=0.25, roughness=0.4))
    elif environment == "INTERIOR":
        add_ground((0.12, 0.08, 0.05, 1))
        for location, scale in (((0, 5, 4), (12, 0.3, 4)), ((-6, 0, 4), (0.3, 12, 4)), ((6, 0, 4), (0.3, 12, 4))):
            bpy.ops.mesh.primitive_cube_add(size=1, location=location)
            wall = bpy.context.object
            wall.scale = scale
            wall.data.materials.append(material("InteriorWall", (0.18, 0.13, 0.09, 1), roughness=0.9))
    elif environment == "INDUSTRIAL":
        add_ground((0.08, 0.08, 0.08, 1))
        for x in (-4, 4):
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.65, depth=9, location=(x, 5, 4.5))
            bpy.context.object.data.materials.append(material("IndustrialPipe", (0.17, 0.18, 0.2, 1), metallic=0.8, roughness=0.35))
    elif environment == "UNDERWATER":
        add_ground((0.005, 0.05, 0.08, 1))
        bpy.context.scene.world.color = (0.0, 0.025, 0.05)
        add_fog(density=0.04, color=(0.02, 0.2, 0.28, 1))
    elif environment == "SPACE":
        bpy.context.scene.world.color = (0.0, 0.0, 0.0)
    elif environment == "VOID":
        bpy.context.scene.world.color = (0.008, 0.0, 0.015)


def add_marker(subject: dict, location: Vector) -> bpy.types.Object:
    role = subject.get("role", "prop").lower()
    asset_id = subject.get("asset_id", "").lower()
    if role == "character" or "human" in asset_id or "male" in asset_id:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=location + Vector((0, 0, 1.1)))
        head = bpy.context.object
        head.data.materials.append(material("CharacterSkin", (0.6, 0.22, 0.12, 1), roughness=0.72))
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.38, depth=1.3, location=location + Vector((0, 0, 0.45)))
        body = bpy.context.object
        body.data.materials.append(material("CharacterClothes", (0.05, 0.24, 0.55, 1), roughness=0.6))
        body.name = subject["id"]
        head.parent = body
        body["subject_action"] = subject.get("action", "IDLE")
        return body
    if "float" in asset_id or "raft" in asset_id or "lifebuoy" in asset_id:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.75, minor_radius=0.18, location=location + Vector((0, 0, 0.2)))
        prop = bpy.context.object
        prop.data.materials.append(material("SafetyOrange", (1.0, 0.12, 0.01, 1), roughness=0.38))
    else:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=location + Vector((0, 0, 0.5)))
        prop = bpy.context.object
        prop.data.materials.append(material("PlaceholderProp", (0.8, 0.36, 0.04, 1), roughness=0.5))
    prop.name = subject["id"]
    prop["subject_action"] = subject.get("action", "IDLE")
    return prop


def import_asset(subject: dict, location: Vector, manifest_dir: Path) -> bpy.types.Object | None:
    """Import a manifest-owned GLB; return its root object, or None for fallback."""
    manifest_path = manifest_dir / f"{subject['asset_id']}.json"
    if not manifest_path.exists():
        return None
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mesh = manifest.get("mesh")
    if not isinstance(mesh, str) or not mesh:
        return None
    asset_path = manifest_dir.parent / mesh
    if not asset_path.exists():
        return None
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(asset_path))
    imported = [obj for obj in bpy.context.scene.objects if obj not in before]
    if not imported:
        return None
    roots = [obj for obj in imported if obj.parent not in imported]
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=location)
    root = bpy.context.object
    root.name = subject["id"]
    for imported_root in roots:
        imported_root.parent = root
    scale = float(manifest.get("scale", 1.0))
    root.scale = (scale, scale, scale)
    root["subject_action"] = subject.get("action", "IDLE")
    root["asset_id"] = subject["asset_id"]
    return root


def add_fog(density: float = 0.012, color: tuple[float, float, float, float] | None = None) -> None:
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 4))
    fog = bpy.context.object
    fog.name = "FogVolume"
    fog.scale = (35, 35, 8)
    volume = bpy.data.materials.new("Fog")
    volume.use_nodes = True
    nodes = volume.node_tree.nodes
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    scatter = nodes.new("ShaderNodeVolumeScatter")
    scatter.inputs["Density"].default_value = density
    if color:
        scatter.inputs["Color"].default_value = color
    volume.node_tree.links.new(scatter.outputs["Volume"], output.inputs["Volume"])
    fog.data.materials.append(volume)


def animate_action(subject: bpy.types.Object, action: str, frame_end: int) -> None:
    """Phase 1 proxy animation; Phase 2 replaces this with animation-library data."""
    if action in {"IDLE", "STAND"}:
        return
    subject.keyframe_insert(data_path="location", frame=1)
    subject.keyframe_insert(data_path="rotation_euler", frame=1)
    if action in {"WALK", "RUN", "SPRINT", "CRAWL", "SWIM"}:
        distance = {"WALK": 2.0, "RUN": 5.0, "SPRINT": 7.0, "CRAWL": 1.2, "SWIM": 3.5}[action]
        subject.location.x += distance
    elif action in {"JUMP", "REACT", "WAVE"}:
        subject.location.z += 1.0 if action == "JUMP" else 0.25
        subject.rotation_euler.y += 0.35 if action == "REACT" else 0.0
    elif action in {"FALL", "DIE", "SIT"}:
        subject.rotation_euler.x += math.radians(80 if action == "FALL" else 65)
        subject.location.z = 0.25
    elif action in {"THROW", "POINT", "LOOK", "TURN", "PICKUP"}:
        subject.rotation_euler.z += math.radians({"THROW": 45, "POINT": 30, "LOOK": 20, "TURN": 130, "PICKUP": -35}[action])
    subject.keyframe_insert(data_path="location", frame=frame_end)
    subject.keyframe_insert(data_path="rotation_euler", frame=frame_end)


def add_effect(effect: str, target: Vector) -> None:
    if effect == "FOG":
        add_fog()
    elif effect in {"SMOKE", "DUST", "BUBBLES"}:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.2, location=target + Vector((0, 0, 1.5)))
        cloud = bpy.context.object
        cloud.name = effect.title()
        cloud.data.materials.append(material(effect.title(), (0.25, 0.25, 0.25, 1), roughness=1))
        cloud.display_type = "WIRE"
    elif effect == "WATER_SPLASH":
        for index in range(9):
            angle = index * math.tau / 9
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.11, location=target + Vector((math.cos(angle), math.sin(angle), 0.3)))
            bpy.context.object.data.materials.append(material("Splash", (0.4, 0.75, 1.0, 1), metallic=0.2, roughness=0.15))
    elif effect in {"FIRE", "EMBERS", "EXPLOSION", "SPARKS", "LIGHTNING"}:
        bpy.ops.object.light_add(type="POINT", location=target + Vector((0, 0, 2)))
        light = bpy.context.object
        light.name = effect.title()
        light.data.energy = 1500 if effect == "EXPLOSION" else 700
        light.data.color = (1.0, 0.16, 0.02) if effect != "LIGHTNING" else (0.3, 0.5, 1.0)
    elif effect == "DEBRIS":
        for index in range(6):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.18, location=target + Vector((index - 3, index % 2, 1 + index * 0.18)))
            bpy.context.object.data.materials.append(material("Debris", (0.08, 0.05, 0.03, 1), roughness=0.95))
    elif effect == "BLOOD":
        bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.8, fill_type="TRIFAN", location=target + Vector((0, 0, 0.03)))
        bpy.context.object.data.materials.append(material("Blood", (0.2, 0.0, 0.0, 1), roughness=0.55))
    elif effect == "RAIN":
        for index in range(30):
            x, y = (index % 6) - 3, (index // 6) - 2
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.01, depth=1.2, location=target + Vector((x, y, 4)))
            bpy.context.object.data.materials.append(material("Rain", (0.3, 0.55, 0.9, 1), metallic=0.15, roughness=0.1))
    elif effect == "SNOW":
        for index in range(24):
            x, y = (index % 6) - 3, (index // 6) - 2
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.06, location=target + Vector((x, y, 3 + (index % 3))))
            bpy.context.object.data.materials.append(material("Snow", (0.9, 0.95, 1.0, 1), roughness=0.5))
    elif effect == "CAUSTICS":
        bpy.ops.object.light_add(type="AREA", location=target + Vector((0, 0, 5)))
        caustic = bpy.context.object
        caustic.name = "Caustics"
        caustic.data.energy = 900
        caustic.data.color = (0.08, 0.65, 1.0)
        caustic.data.size = 3
        point_camera(caustic, target)
    elif effect == "VIGNETTE":
        scene = bpy.context.scene
        scene.use_nodes = True
        nodes = scene.node_tree.nodes
        links = scene.node_tree.links
        composite = nodes.get("Composite") or nodes.new("CompositorNodeComposite")
        lens = nodes.new("CompositorNodeLensdist")
        lens.inputs["Distortion"].default_value = 0.12
        render_layers = nodes.get("Render Layers") or nodes.new("CompositorNodeRLayers")
        links.new(render_layers.outputs["Image"], lens.inputs["Image"])
        links.new(lens.outputs["Image"], composite.inputs["Image"])


def configure_camera(request: dict, target: Vector) -> None:
    camera_spec = request["shot"]["camera"]
    preset = camera_spec["preset"]
    defaults = CAMERA_PRESET_SPECS[preset]
    bpy.ops.object.camera_add(location=defaults.location)
    camera = bpy.context.object
    camera.name = "ProductionCamera"
    camera.data.lens = camera_spec.get("lens") or defaults.lens
    if camera_spec.get("distance") is not None:
        direction = Vector(camera.location).normalized()
        camera.location = direction * camera_spec["distance"]
    if camera_spec.get("height") is not None:
        camera.location.z = camera_spec["height"]
    point_camera(camera, target)
    camera.rotation_euler.rotate_axis("Z", math.radians(defaults.dutch_roll))
    bpy.context.scene.camera = camera
    movement = camera_spec.get("movement") or defaults.movement
    if movement == "STATIC":
        return
    camera.keyframe_insert(data_path="location", frame=1)
    camera.keyframe_insert(data_path="rotation_euler", frame=1)
    if movement == "FOLLOW":
        camera.location.x += 2.5
    elif movement == "DOLLY_IN":
        camera.location.y += 5.5
    elif movement == "DOLLY_OUT":
        camera.location.y -= 5.5
    elif movement == "DOLLY_ZOOM":
        camera.data.keyframe_insert(data_path="lens", frame=1)
        camera.location.y += 5.5
        camera.data.lens = max(20, camera.data.lens * 0.52)
        camera.data.keyframe_insert(data_path="lens", frame=bpy.context.scene.frame_end)
    elif movement == "ORBIT":
        camera.location.x, camera.location.y = -camera.location.y, camera.location.x
    elif movement == "PAN_LEFT":
        point_camera(camera, target + Vector((-5, 0, 0)))
    elif movement == "PAN_RIGHT":
        point_camera(camera, target + Vector((5, 0, 0)))
    elif movement == "TILT_UP":
        point_camera(camera, target + Vector((0, 0, 4)))
    elif movement == "TILT_DOWN":
        point_camera(camera, target + Vector((0, 0, -1)))
    if movement in {"FOLLOW", "DOLLY_IN", "DOLLY_OUT", "DOLLY_ZOOM", "ORBIT"}:
        point_camera(camera, target)
    camera.keyframe_insert(data_path="location", frame=bpy.context.scene.frame_end)
    camera.keyframe_insert(data_path="rotation_euler", frame=bpy.context.scene.frame_end)


def build(request: dict) -> None:
    clear_scene()
    scene = bpy.context.scene
    fps = request["fps"]
    duration = request["shot"]["end"] - request["shot"]["start"]
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x, scene.render.resolution_y = request["resolution"]
    preview = request.get("preview", False)
    scene.render.resolution_percentage = 25 if preview else 100
    if preview:
        scene.render.image_settings.file_format = "PNG"
    else:
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.render.filepath = request["output_path"]
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = 1 if preview else max(1, round(duration * fps))
    scene.render.film_transparent = False
    scene.world.color = (0.005, 0.01, 0.03)
    scene.view_settings.look = "AgX - Medium High Contrast"
    add_sun()
    environment = request["shot"]["environment"]
    add_environment(environment)
    manifest_dir = Path(request["asset_manifest_dir"])
    subject_objects = []
    for index, subject in enumerate(request["shot"].get("subjects", [])):
        location = Vector(((index - 0.5) * 2.0, 0, 0))
        subject_objects.append(import_asset(subject, location, manifest_dir) or add_marker(subject, location))
    target = subject_objects[0].location if subject_objects else Vector((0, 0, 0))
    for subject_object in subject_objects:
        animate_action(subject_object, subject_object.get("subject_action", "IDLE"), scene.frame_end)
    for effect in request["shot"].get("effects", []):
        add_effect(effect, target)
    configure_camera(request, target)
    scene["cinematic_project"] = request["project"]
    scene["cinematic_shot_id"] = request["shot"]["id"]
    Path(request["scene_path"]).parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=request["scene_path"])
    bpy.ops.render.render(write_still=True) if preview else bpy.ops.render.render(animation=True)


def main() -> None:
    args = parse_args()
    request = json.loads(Path(args.request).read_text(encoding="utf-8-sig"))
    build(request)


if __name__ == "__main__":
    main()
