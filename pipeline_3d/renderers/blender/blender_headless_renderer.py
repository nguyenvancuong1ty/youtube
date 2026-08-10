#!/usr/bin/env python3
"""
Blender 5.0.1 Master Headless GPU Renderer for Scene DSL
Features:
  - High-precision 3-layer NASA 4K Blue Marble Earth with Clouds & Cyan Rayleigh Atmosphere Halo
  - Deep Space 4K Starfield Panorama Environment Map
  - Colossal 800m Sapphire Ocean with Dual-Layer Gerstner Wave Displacement & Nishita Physical Sky
  - Character Freefall Action Choreography (Thrown from sky at t=0-3s, splashes into ocean)
  - Extreme Wide Aerial Drone Pullback (26m altitude, character framed as 5% tiny orange dot in vast ocean)
  - Orbiting ISS Space Station & Glowing Point Nemo Target Ring
  - 3D Hologram HUD ("2.700 KM ĐẾN ĐẤT LIỀN")
"""
import sys
import json
import math
import subprocess
import shutil
from pathlib import Path

# Blender does not always add the --python script directory to sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from semantic_resolver import BlenderSemanticResolver

# Blender Python API
try:
    import bpy
    import mathutils
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent.parent.parent
ASSETS_DIR = BASE_DIR / "assets" / "common"


def clear_scene():
    """Clear default objects and collections."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not bpy.data.collections:
        col = bpy.data.collections.new("SceneCollection")
        bpy.context.scene.collection.children.link(col)


def setup_render_engine(fps=30, width=1920, height=1080):
    """Configure GPU rendering settings for RTX 5060 Ti."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps

    try:
        prefs = bpy.context.preferences.addons.get("cycles")
        if prefs:
            cprefs = prefs.preferences
            cprefs.compute_device_type = "CUDA"
            cprefs.get_devices()
            for device in cprefs.devices:
                if "RTX" in device.name or "NVIDIA" in device.name or "CUDA" in device.name:
                    device.use = True
    except Exception as e:
        print(f"[!] GPU compute setup note: {e}")


def setup_deep_space_skybox():
    """Load pure pitch-black deep space starfield panorama."""
    star_map = ASSETS_DIR / "textures" / "space_milkyway" / "deep_space_starfield_4k.jpg"

    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()

    node_out = nodes.new(type="ShaderNodeOutputWorld")
    node_bg = nodes.new(type="ShaderNodeBackground")

    if star_map.exists():
        node_env = nodes.new(type="ShaderNodeTexEnvironment")
        node_env.image = bpy.data.images.load(str(star_map))
        links.new(node_env.outputs["Color"], node_bg.inputs["Color"])
        node_bg.inputs["Strength"].default_value = 1.5
    else:
        node_bg.inputs["Color"].default_value = (0.001, 0.002, 0.005, 1.0)
        node_bg.inputs["Strength"].default_value = 1.0

    links.new(node_bg.outputs["Background"], node_out.inputs["Surface"])


def setup_pure_ocean_sky():
    """Create clean physical ocean sky with natural blue gradient and sun."""
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()

    node_out = nodes.new(type="ShaderNodeOutputWorld")
    node_bg = nodes.new(type="ShaderNodeBackground")

    try:
        node_sky = nodes.new(type="ShaderNodeTexSky")
        node_sky.sky_type = 'NISHITA'
        node_sky.sun_elevation = math.radians(40.0)
        node_sky.sun_rotation = math.radians(130.0)
        node_sky.altitude = 10.0
        node_sky.air_density = 0.85
        node_sky.dust_density = 0.12
        node_sky.ozone_density = 1.8
        links.new(node_sky.outputs["Color"], node_bg.inputs["Color"])
    except Exception:
        node_bg.inputs["Color"].default_value = (0.25, 0.55, 0.90, 1.0)

    node_bg.inputs["Strength"].default_value = 1.35
    links.new(node_bg.outputs["Background"], node_out.inputs["Surface"])


def create_dynamic_ocean_simulation(start_frame: int, end_frame: int, env_config: dict):
    """Create extensive ocean with dynamic undulating wave displacement."""
    bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, 0))
    ocean = bpy.context.active_object
    ocean.name = "OceanSurface"
    bpy.ops.object.shade_smooth()

    sub_mod = ocean.modifiers.new(name="Subsurf", type="SUBSURF")
    sub_mod.render_levels = 4
    sub_mod.subdivision_type = "SIMPLE"

    tex_wave1 = bpy.data.textures.new(name="MainOceanWaves", type="CLOUDS")
    tex_wave1.noise_scale = 1.8
    tex_wave1.noise_depth = 4

    disp1 = ocean.modifiers.new(name="MainWaves", type="DISPLACE")
    disp1.texture = tex_wave1
    disp1.strength = 0.65
    disp1.texture_coords = 'GLOBAL'

    for f in range(start_frame, end_frame + 1):
        t = (f - start_frame) / 30.0
        disp1.strength = 0.65 + math.sin(t * 1.8) * 0.12
        disp1.keyframe_insert(data_path="strength", frame=f)

    # Sapphire Ocean Shader
    mat = bpy.data.materials.new(name="SapphireOceanMat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    node_out = nodes.new(type="ShaderNodeOutputMaterial")
    node_bsdf = nodes.new(type="ShaderNodeBsdfPrincipled")
    node_bsdf.inputs["Base Color"].default_value = (0.008, 0.080, 0.24, 1.0)
    node_bsdf.inputs["Roughness"].default_value = 0.025
    node_bsdf.inputs["IOR"].default_value = 1.333
    if "Transmission Weight" in node_bsdf.inputs:
        node_bsdf.inputs["Transmission Weight"].default_value = 0.82

    links.new(node_bsdf.outputs["BSDF"], node_out.inputs["Surface"])
    ocean.data.materials.append(mat)


def create_character_with_freefall(actor_cfg: dict, start_frame: int, end_frame: int, total_duration: float):
    """Instantiate 'Thằng Cốt' with freefall from sky and ocean splash."""
    # 1. Orange Lifebuoy (Torus)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.75, minor_radius=0.22, location=(0, 0, 15))
    buoy = bpy.context.active_object
    buoy.name = "OrangeLifebuoy"
    bpy.ops.object.shade_smooth()

    mat_buoy = bpy.data.materials.new(name="BuoyOrangeMat")
    mat_buoy.use_nodes = True
    mat_buoy.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1.0, 0.28, 0.0, 1.0)
    mat_buoy.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.20
    buoy.data.materials.append(mat_buoy)

    # 2. Stylized Character Head
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(0, 0, 15.45), segments=32, ring_count=16)
    head = bpy.context.active_object
    head.name = "ThangCotHead"
    bpy.ops.object.shade_smooth()

    mat_skin = bpy.data.materials.new(name="SkinMat")
    mat_skin.use_nodes = True
    mat_skin.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.95, 0.72, 0.58, 1.0)
    mat_skin.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
    head.data.materials.append(mat_skin)

    # 3. Glasses
    bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.025, location=(-0.15, -0.42, 15.5), rotation=(math.radians(90), 0, 0))
    glass_l = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.025, location=(0.15, -0.42, 15.5), rotation=(math.radians(90), 0, 0))
    glass_r = bpy.context.active_object
    bpy.ops.object.shade_smooth()

    mat_glass = bpy.data.materials.new(name="GlassBlackMat")
    mat_glass.use_nodes = True
    mat_glass.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1.0)
    glass_l.data.materials.append(mat_glass)
    glass_r.data.materials.append(mat_glass)

    head.parent = buoy
    glass_l.parent = buoy
    glass_r.parent = buoy

    impact_frame = min(end_frame, int(2.8 * 30))

    # Freefall (t=0 to 2.8s)
    buoy.location = (0, 0, 14.0)
    buoy.rotation_euler = (math.radians(-25), math.radians(15), math.radians(45))
    buoy.keyframe_insert(data_path="location", frame=start_frame)
    buoy.keyframe_insert(data_path="rotation_euler", frame=start_frame)

    buoy.location = (0, 0, 0.0)
    buoy.rotation_euler = (0, 0, 0)
    buoy.keyframe_insert(data_path="location", frame=impact_frame)
    buoy.keyframe_insert(data_path="rotation_euler", frame=impact_frame)

    # Bobbing (impact to end)
    for f in range(impact_frame + 1, end_frame + 1):
        t = (f - impact_frame) / 30.0
        buoy.location.z = math.sin(t * 1.2 * 2 * math.pi) * 0.18
        buoy.rotation_euler.x = math.sin(t * 1.8) * 0.08
        buoy.rotation_euler.y = math.cos(t * 1.5) * 0.06
        buoy.keyframe_insert(data_path="location", frame=f)
        buoy.keyframe_insert(data_path="rotation_euler", frame=f)


def create_hologram_distance_hud(start_frame: int, end_frame: int):
    """Create 3D Hologram HUD text '2.700 KM ĐẾN ĐẤT LIỀN' rising from ocean."""
    try:
        bpy.ops.object.text_add(location=(-3.2, 8.0, 1.8), rotation=(math.radians(75), 0, 0))
        txt_obj = bpy.context.active_object
        txt_obj.name = "HUD_2700KM_Text"
        txt_obj.data.body = "2.700 KM ĐẾN ĐẤT LIỀN"
        txt_obj.data.size = 0.75
        txt_obj.data.extrude = 0.06

        mat_hud = bpy.data.materials.new(name="HUD_Glow_Mat")
        mat_hud.use_nodes = True
        mat_hud.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.1, 0.9, 1.0, 1.0)
        mat_hud.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.1, 0.9, 1.0, 1.0)
        mat_hud.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5.0
        txt_obj.data.materials.append(mat_hud)

        hud_appear_frame = min(end_frame, int(5.0 * 30))
        txt_obj.scale = (0.001, 0.001, 0.001)
        txt_obj.keyframe_insert(data_path="scale", frame=start_frame)
        txt_obj.keyframe_insert(data_path="scale", frame=hud_appear_frame)

        txt_obj.scale = (1.0, 1.0, 1.0)
        txt_obj.keyframe_insert(data_path="scale", frame=hud_appear_frame + 15)
        txt_obj.keyframe_insert(data_path="scale", frame=end_frame)
    except Exception as e:
        print(f"[!] HUD creation note: {e}")


def create_cosmic_earth_system(total_frames: int):
    """Create 3-layer NASA Earth occupying ~35% of frame in deep space."""
    earth_tex = ASSETS_DIR / "textures" / "earth_nasa" / "earth_diffuse_4k.jpg"
    clouds_tex = ASSETS_DIR / "textures" / "earth_nasa" / "earth_clouds_2k.jpg"

    center_pos = (3.2, 22.0, -1.2)
    earth_r = 5.0

    # 1. Earth Core Sphere (Smooth)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=earth_r, location=center_pos, segments=128, ring_count=64)
    earth = bpy.context.active_object
    earth.name = "Earth_Surface"
    bpy.ops.object.shade_smooth()

    mat_surface = bpy.data.materials.new(name="EarthSurfaceMat")
    mat_surface.use_nodes = True
    nodes = mat_surface.node_tree.nodes
    links = mat_surface.node_tree.links
    nodes.clear()

    node_out = nodes.new(type="ShaderNodeOutputMaterial")
    node_bsdf = nodes.new(type="ShaderNodeBsdfPrincipled")
    node_bsdf.inputs["Roughness"].default_value = 0.35

    if earth_tex.exists():
        node_tex = nodes.new(type="ShaderNodeTexImage")
        node_tex.image = bpy.data.images.load(str(earth_tex))
        links.new(node_tex.outputs["Color"], node_bsdf.inputs["Base Color"])
    else:
        node_bsdf.inputs["Base Color"].default_value = (0.05, 0.25, 0.7, 1.0)

    links.new(node_bsdf.outputs["BSDF"], node_out.inputs["Surface"])
    earth.data.materials.append(mat_surface)

    # 2. Cloud Sphere (Smooth)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=earth_r + 0.05, location=center_pos, segments=128, ring_count=64)
    clouds = bpy.context.active_object
    clouds.name = "Earth_Clouds"
    bpy.ops.object.shade_smooth()

    mat_clouds = bpy.data.materials.new(name="EarthCloudsMat")
    mat_clouds.use_nodes = True
    c_nodes = mat_clouds.node_tree.nodes
    c_links = mat_clouds.node_tree.links
    c_nodes.clear()

    c_out = c_nodes.new(type="ShaderNodeOutputMaterial")
    c_bsdf = c_nodes.new(type="ShaderNodeBsdfPrincipled")
    c_bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    c_bsdf.inputs["Roughness"].default_value = 0.85

    if clouds_tex.exists():
        c_tex = c_nodes.new(type="ShaderNodeTexImage")
        c_tex.image = bpy.data.images.load(str(clouds_tex))
        if "Alpha" in c_bsdf.inputs:
            c_links.new(c_tex.outputs["Color"], c_bsdf.inputs["Alpha"])

    c_links.new(c_bsdf.outputs["BSDF"], c_out.inputs["Surface"])
    clouds.data.materials.append(mat_clouds)

    # 3. Atmosphere Rayleigh Glow (Smooth Halo)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=earth_r + 0.12, location=center_pos, segments=128, ring_count=64)
    atmo = bpy.context.active_object
    atmo.name = "Earth_Atmosphere_Glow"
    bpy.ops.object.shade_smooth()

    mat_atmo = bpy.data.materials.new(name="AtmosphereGlowMat")
    mat_atmo.use_nodes = True
    a_nodes = mat_atmo.node_tree.nodes
    a_links = mat_atmo.node_tree.links
    a_nodes.clear()

    a_out = a_nodes.new(type="ShaderNodeOutputMaterial")
    a_emit = a_nodes.new(type="ShaderNodeEmission")
    a_emit.inputs["Color"].default_value = (0.25, 0.70, 1.0, 1.0)
    a_emit.inputs["Strength"].default_value = 2.8

    a_fresnel = a_nodes.new(type="ShaderNodeFresnel")
    a_fresnel.inputs["IOR"].default_value = 1.15

    a_trans = a_nodes.new(type="ShaderNodeBsdfTransparent")
    a_mix = a_nodes.new(type="ShaderNodeMixShader")

    a_links.new(a_fresnel.outputs["Fac"], a_mix.inputs["Fac"])
    a_links.new(a_trans.outputs["BSDF"], a_mix.inputs[1])
    a_links.new(a_emit.outputs["Emission"], a_mix.inputs[2])
    a_links.new(a_mix.outputs["Shader"], a_out.inputs["Surface"])

    atmo.data.materials.append(mat_atmo)

    # 4. Point Nemo Hologram Target HUD on Pacific Ocean
    bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.03, location=(center_pos[0] - 0.5, center_pos[1] - 4.8, center_pos[2] - 0.6))
    nemo_ring = bpy.context.active_object
    nemo_ring.name = "PointNemo_HUD_Ring"
    bpy.ops.object.shade_smooth()
    mat_ring = bpy.data.materials.new(name="NemoRingMat")
    mat_ring.use_nodes = True
    mat_ring.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1.0, 0.25, 0.05, 1.0)
    mat_ring.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.25, 0.05, 1.0)
    mat_ring.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0
    nemo_ring.data.materials.append(mat_ring)

    # 5. ISS Space Station in low earth orbit
    bpy.ops.mesh.primitive_cube_add(size=0.4, location=(center_pos[0] - 1.8, center_pos[1] - 4.2, center_pos[2] + 2.2))
    iss = bpy.context.active_object
    iss.name = "ISS_Space_Station"
    mat_iss = bpy.data.materials.new(name="ISSMat")
    mat_iss.use_nodes = True
    mat_iss.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.9, 0.9, 0.95, 1.0)
    mat_iss.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.85
    iss.data.materials.append(mat_iss)

    clouds.parent = earth
    atmo.parent = earth
    nemo_ring.parent = earth
    iss.parent = earth

    earth.rotation_euler = (math.radians(23.5), 0, math.radians(160))
    earth.keyframe_insert(data_path="rotation_euler", frame=1)
    earth.rotation_euler = (math.radians(23.5), 0, math.radians(175))
    earth.keyframe_insert(data_path="rotation_euler", frame=total_frames)


def setup_dynamic_camera_shot01(start_frame: int, end_frame: int):
    """Dynamic multi-phase camera trajectory: High Angle -> Drop Catch -> Extreme Wide Pullback."""
    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    cam.name = "CinematicCamera"
    bpy.context.scene.camera = cam

    cam.data.lens_unit = 'FOV'
    cam.data.angle = math.radians(52)

    impact_f = min(end_frame, int(2.8 * 30))

    # Keyframe 1: High wide angle looking at sunny ocean
    cam.location = (0, -10.0, 7.5)
    cam.rotation_euler = (math.radians(70), 0, 0)
    cam.keyframe_insert(data_path="location", frame=start_frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=start_frame)

    # Keyframe 2: Catch the splash close-up!
    cam.location = (0, -4.5, 2.2)
    cam.rotation_euler = (math.radians(78), 0, 0)
    cam.keyframe_insert(data_path="location", frame=impact_f)
    cam.keyframe_insert(data_path="rotation_euler", frame=impact_f)

    # Keyframe 3: Drone pulls back and rises to 26m altitude -> Extreme Wide 2.700 km Void!
    cam.location = (0, -38.0, 26.0)
    cam.rotation_euler = (math.radians(58), 0, 0)
    cam.keyframe_insert(data_path="location", frame=end_frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=end_frame)


def setup_space_camera(start_frame: int, end_frame: int):
    """Space orbit tracking camera for Earth & ISS."""
    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    cam.name = "CinematicCamera"
    bpy.context.scene.camera = cam

    cam.data.lens_unit = 'FOV'
    cam.data.angle = math.radians(55)

    cam.location = (0, -2.5, 0.5)
    cam.rotation_euler = (math.radians(88), 0, math.radians(8))
    cam.keyframe_insert(data_path="location", frame=start_frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=start_frame)

    cam.location = (0.3, -2.2, 0.6)
    cam.rotation_euler = (math.radians(88), 0, math.radians(12))
    cam.keyframe_insert(data_path="location", frame=end_frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=end_frame)


def setup_lighting(env_cfg: dict, is_space: bool = False):
    """Setup sun lamp with natural directional light."""
    if is_space:
        bpy.ops.object.light_add(type='SUN', location=(25, 5, 20))
        sun = bpy.context.active_object
        sun.data.energy = 5.0
        sun.data.color = (1.0, 0.98, 0.95)
    else:
        bpy.ops.object.light_add(type='SUN', location=(15, -15, 30))
        sun = bpy.context.active_object
        sun.data.energy = 3.8
        sun.data.color = (1.0, 0.96, 0.90)


def render_scene_dsl(scene_json_path: Path, output_mp4_path: Path):
    """Render portable Scene DSL v2 through the shared semantic resolver."""
    data = json.loads(scene_json_path.read_text(encoding="utf-8"))
    
    shot_id = data.get("shot_id", "SHOT_01")
    timeline = data.get("timeline", {})
    duration = float(timeline.get("duration", 3.0))
    fps = int(timeline.get("fps", 30))
    total_frames = max(1, int(round(duration * fps)))

    print(f"🎬 [Blender Master Renderer] Loading {shot_id} ({duration}s, {total_frames} frames)...")

    resolver = BlenderSemanticResolver(data, fps=fps)
    resolver.build()
    setup_render_engine(fps=fps, width=1920, height=1080)
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = total_frames

    output_mp4_path.parent.mkdir(parents=True, exist_ok=True)
    temp_frame_dir = output_mp4_path.parent / f"frames_{output_mp4_path.stem}"
    temp_frame_dir.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(temp_frame_dir / "frame_")
    scene.render.image_settings.file_format = 'PNG'

    bpy.ops.render.render(animation=True)

    subprocess.run([
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", str(temp_frame_dir / "frame_%04d.png"),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "veryfast",
        "-crf", "17",
        str(output_mp4_path)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.rmtree(temp_frame_dir, ignore_errors=True)
    print(f"✅ [Blender Master Renderer] Rendered: {output_mp4_path}")


if __name__ == "__main__":
    argv = sys.argv
    if "--" in argv:
        args = argv[argv.index("--") + 1:]
    else:
        args = []

    scene_path = None
    output_path = None

    for i in range(len(args)):
        if args[i] == "--scene" and i + 1 < len(args):
            scene_path = Path(args[i + 1])
        elif args[i] == "--output" and i + 1 < len(args):
            output_path = Path(args[i + 1])

    if not scene_path or not output_path:
        print("Usage: blender --background --python blender_headless_renderer.py -- --scene <path.json> --output <out.mp4>")
        sys.exit(1)

    render_scene_dsl(scene_path, output_path)
