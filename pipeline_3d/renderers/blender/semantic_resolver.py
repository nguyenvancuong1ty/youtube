"""Blender implementation of Scene DSL v2 with Master 4K Assets & Photorealistic Shaders.

Translates portable visual/camera/action semantics into Blender objects using our
Universal Master Asset Library (NASA 4K Earth, 4K Deep Space Starfield, Sapphire Ocean, ISS, Hologram HUDs).
"""
import math
from pathlib import Path

import bpy
from mathutils import Vector

ASSETS_DIR = Path(__file__).resolve().parents[2] / "assets" / "common"


class BlenderSemanticResolver:
    """Resolve portable visual/camera/action semantics into photorealistic Blender objects."""

    CAMERA_DISTANCE = {
        "establishing": 28.0, "wide": 18.0, "medium": 10.0,
        "close_up": 5.5, "macro": 2.8, "overhead": 20.0,
        "cross_section": 13.0, "diagram": 12.0,
    }
    FOV_BY_SHOT = {
        "establishing": 55, "wide": 52, "medium": 46, "close_up": 38,
        "macro": 30, "overhead": 55, "cross_section": 50, "diagram": 48,
    }

    def __init__(self, scene_dsl: dict, fps: int = 30):
        self.dsl = scene_dsl
        self.fps = fps
        self.duration = float(scene_dsl["timeline"]["duration"])
        self.end_frame = max(1, round(self.duration * fps))
        self.objects: dict[str, object] = {}

    def build(self) -> None:
        self._clear_scene()
        self._configure_world()
        self._configure_environment()
        self._create_subjects()
        self._apply_animations()
        self._create_camera()
        self._create_graphics()
        self._create_lighting()

    def _clear_scene(self) -> None:
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def _configure_world(self) -> None:
        world = bpy.data.worlds.new("SemanticWorld")
        bpy.context.scene.world = world
        world.use_nodes = True
        nodes = world.node_tree.nodes
        links = world.node_tree.links
        nodes.clear()

        output = nodes.new("ShaderNodeOutputWorld")
        background = nodes.new("ShaderNodeBackground")
        environment = self.dsl["visual"]["environment"]

        if environment == "space":
            star_map = ASSETS_DIR / "textures" / "space_milkyway" / "deep_space_starfield_4k.jpg"
            if star_map.exists():
                env_tex = nodes.new("ShaderNodeTexEnvironment")
                env_tex.image = bpy.data.images.load(str(star_map))
                links.new(env_tex.outputs["Color"], background.inputs["Color"])
                background.inputs["Strength"].default_value = 1.4
            else:
                background.inputs["Color"].default_value = (0.001, 0.002, 0.006, 1)
                background.inputs["Strength"].default_value = 1.0
        elif environment in {"underwater_abyss", "deep_ocean"}:
            background.inputs["Color"].default_value = (0.002, 0.015, 0.04, 1)
            background.inputs["Strength"].default_value = 0.35
        else:
            try:
                sky_tex = nodes.new("ShaderNodeTexSky")
                sky_tex.sky_type = 'NISHITA'
                sky_tex.sun_elevation = math.radians(40.0)
                sky_tex.sun_rotation = math.radians(130.0)
                sky_tex.altitude = 10.0
                links.new(sky_tex.outputs["Color"], background.inputs["Color"])
                background.inputs["Strength"].default_value = 1.35
            except Exception:
                background.inputs["Color"].default_value = (0.25, 0.55, 0.90, 1)
                background.inputs["Strength"].default_value = 1.0

        links.new(background.outputs["Background"], output.inputs["Surface"])

    def _configure_environment(self) -> None:
        environment = self.dsl["visual"]["environment"]
        if environment in {"ocean_surface", "underwater_abyss", "deep_ocean"}:
            bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, 0 if environment == "ocean_surface" else -12))
            water = bpy.context.object
            water.name = "Environment_Ocean"
            bpy.ops.object.shade_smooth()

            mat = bpy.data.materials.new(name="SapphireOceanMat")
            mat.use_nodes = True
            p = mat.node_tree.nodes.get("Principled BSDF")
            p.inputs["Base Color"].default_value = (0.008, 0.080, 0.24, 1.0)
            p.inputs["Roughness"].default_value = 0.025
            p.inputs["IOR"].default_value = 1.333
            if "Transmission Weight" in p.inputs:
                p.inputs["Transmission Weight"].default_value = 0.82
            water.data.materials.append(mat)

            if environment == "ocean_surface":
                sub_mod = water.modifiers.new(name="Subsurf", type="SUBSURF")
                sub_mod.render_levels = 4
                sub_mod.subdivision_type = "SIMPLE"

                tex_wave = bpy.data.textures.new("OceanWavesTex", "CLOUDS")
                tex_wave.noise_scale = 1.8
                tex_wave.noise_depth = 4

                disp = water.modifiers.new("WaveDisplace", "DISPLACE")
                disp.texture = tex_wave
                disp.strength = 0.65
                disp.texture_coords = 'GLOBAL'

                for f in range(1, self.end_frame + 1):
                    t = (f - 1) / self.fps
                    disp.strength = 0.65 + math.sin(t * 1.8) * 0.12
                    disp.keyframe_insert(data_path="strength", frame=f)

        elif environment in {"land", "neutral_studio", "abstract_diagram", "interior"}:
            bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
            ground = bpy.context.object
            ground.name = "Environment_Ground"
            ground.data.materials.append(self._material("Ground", (0.12, 0.12, 0.14, 1), roughness=0.75))

    def _material(self, name, color, metallic=0.0, roughness=0.45, emission=0.0):
        material = bpy.data.materials.new(name)
        material.use_nodes = True
        principled = material.node_tree.nodes.get("Principled BSDF")
        principled.inputs["Base Color"].default_value = color
        principled.inputs["Metallic"].default_value = metallic
        principled.inputs["Roughness"].default_value = roughness
        if emission:
            emission_input = principled.inputs.get("Emission Color")
            strength_input = principled.inputs.get("Emission Strength")
            if emission_input:
                emission_input.default_value = color
            if strength_input:
                strength_input.default_value = emission
        return material

    def _root(self, identifier: str):
        bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
        root = bpy.context.object
        root.name = identifier
        self.objects[identifier] = root
        return root

    def _create_subjects(self) -> None:
        for subject in self.dsl["visual"]["subjects"]:
            asset = subject["asset"]
            root = self._root(asset)
            normalized = asset.lower()
            if normalized in {"character_friend_lifebuoy", "character_friend", "character", "human"} or normalized.startswith("character_"):
                self._create_character(root)
                if subject.get("role") == "secondary":
                    root.location.x = -2.0
            elif normalized in {"earth_globe", "earth"}:
                self._create_earth(root)
            elif normalized in {"iss_station", "iss"}:
                self._create_iss(root)
            elif normalized in {"submarine", "submersible"}:
                self._create_submarine(root)
            elif "whale" in normalized:
                self._create_whale(root)
            elif normalized in {"ocean_floor", "deep_sea_floor"}:
                self._create_ocean_floor(root)
            else:
                self._create_generic_subject(root, asset)

    def _parent(self, obj, root):
        obj.parent = root
        return obj

    def _create_character(self, root):
        orange = self._material("CharacterBuoy", (1.0, 0.30, 0.02, 1), roughness=0.20)
        skin = self._material("CharacterSkin", (0.98, 0.82, 0.72, 1), roughness=0.55)
        glass_mat = self._material("Glasses", (0.05, 0.05, 0.05, 1), roughness=0.1)

        # Orange Lifebuoy Torus
        bpy.ops.mesh.primitive_torus_add(major_radius=0.75, minor_radius=0.22)
        buoy = self._parent(bpy.context.object, root)
        bpy.ops.object.shade_smooth()
        buoy.data.materials.append(orange)

        # Head Sphere
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(0, 0, 0.45), segments=32, ring_count=16)
        head = self._parent(bpy.context.object, root)
        bpy.ops.object.shade_smooth()
        head.data.materials.append(skin)

        # Glasses
        bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.025, location=(-0.15, -0.42, 0.5), rotation=(math.radians(90), 0, 0))
        g_l = self._parent(bpy.context.object, root)
        bpy.ops.object.shade_smooth()
        g_l.data.materials.append(glass_mat)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.025, location=(0.15, -0.42, 0.5), rotation=(math.radians(90), 0, 0))
        g_r = self._parent(bpy.context.object, root)
        bpy.ops.object.shade_smooth()
        g_r.data.materials.append(glass_mat)

    def _create_earth(self, root):
        earth_tex = ASSETS_DIR / "textures" / "earth_nasa" / "earth_diffuse_4k.jpg"
        clouds_tex = ASSETS_DIR / "textures" / "earth_nasa" / "earth_clouds_2k.jpg"
        earth_r = 5.0
        
        # Position Earth at right-third (3.2, 22.0, -1.2)
        root.location = (3.2, 22.0, -1.2)

        # 1. Earth Surface Sphere (Smooth)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=earth_r, location=(0, 0, 0))
        earth = self._parent(bpy.context.object, root)
        earth.name = "EarthSurface"
        bpy.ops.object.shade_smooth()

        mat_surface = bpy.data.materials.new(name="EarthSurfaceMat")
        mat_surface.use_nodes = True
        nodes = mat_surface.node_tree.nodes
        links = mat_surface.node_tree.links
        nodes.clear()

        node_out = nodes.new("ShaderNodeOutputMaterial")
        node_bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        node_bsdf.inputs["Roughness"].default_value = 0.35

        if earth_tex.exists():
            node_tex = nodes.new("ShaderNodeTexImage")
            node_tex.image = bpy.data.images.load(str(earth_tex))
            links.new(node_tex.outputs["Color"], node_bsdf.inputs["Base Color"])
        else:
            node_bsdf.inputs["Base Color"].default_value = (0.05, 0.25, 0.7, 1.0)

        links.new(node_bsdf.outputs["BSDF"], node_out.inputs["Surface"])
        earth.data.materials.append(mat_surface)

        # 2. Cloud Sphere (Smooth)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=earth_r + 0.05, location=(0, 0, 0))
        clouds = self._parent(bpy.context.object, root)
        clouds.name = "EarthClouds"
        bpy.ops.object.shade_smooth()

        mat_clouds = bpy.data.materials.new(name="EarthCloudsMat")
        mat_clouds.use_nodes = True
        c_nodes = mat_clouds.node_tree.nodes
        c_links = mat_clouds.node_tree.links
        c_nodes.clear()

        c_out = c_nodes.new("ShaderNodeOutputMaterial")
        c_bsdf = c_nodes.new("ShaderNodeBsdfPrincipled")
        c_bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        c_bsdf.inputs["Roughness"].default_value = 0.85

        if clouds_tex.exists():
            c_tex = c_nodes.new("ShaderNodeTexImage")
            c_tex.image = bpy.data.images.load(str(clouds_tex))
            if "Alpha" in c_bsdf.inputs:
                c_links.new(c_tex.outputs["Color"], c_bsdf.inputs["Alpha"])

        c_links.new(c_bsdf.outputs["BSDF"], c_out.inputs["Surface"])
        clouds.data.materials.append(mat_clouds)

        # 3. Atmosphere Rayleigh Glow Halo (Smooth)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=earth_r + 0.12, location=(0, 0, 0))
        atmo = self._parent(bpy.context.object, root)
        atmo.name = "EarthAtmosphereGlow"
        bpy.ops.object.shade_smooth()

        mat_atmo = bpy.data.materials.new(name="AtmosphereGlowMat")
        mat_atmo.use_nodes = True
        a_nodes = mat_atmo.node_tree.nodes
        a_links = mat_atmo.node_tree.links
        a_nodes.clear()

        a_out = a_nodes.new("ShaderNodeOutputMaterial")
        a_emit = a_nodes.new("ShaderNodeEmission")
        a_emit.inputs["Color"].default_value = (0.25, 0.70, 1.0, 1.0)
        a_emit.inputs["Strength"].default_value = 2.8

        a_fresnel = a_nodes.new("ShaderNodeFresnel")
        a_fresnel.inputs["IOR"].default_value = 1.15

        a_trans = a_nodes.new("ShaderNodeBsdfTransparent")
        a_mix = a_nodes.new("ShaderNodeMixShader")

        a_links.new(a_fresnel.outputs["Fac"], a_mix.inputs["Fac"])
        a_links.new(a_trans.outputs["BSDF"], a_mix.inputs[1])
        a_links.new(a_emit.outputs["Emission"], a_mix.inputs[2])
        a_links.new(a_mix.outputs["Shader"], a_out.inputs["Surface"])
        atmo.data.materials.append(mat_atmo)

        # 4. Point Nemo Hologram Ring on Pacific Ocean
        bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.03, location=(-0.5, -4.8, -0.6))
        nemo_ring = self._parent(bpy.context.object, root)
        nemo_ring.name = "PointNemo_Ring"
        bpy.ops.object.shade_smooth()
        nemo_ring.data.materials.append(self._material("NemoRingMat", (1.0, 0.25, 0.05, 1.0), emission=4.0))

        # Rotate Earth over time
        root.rotation_euler = (math.radians(23.5), 0, math.radians(160))
        root.keyframe_insert(data_path="rotation_euler", frame=1)
        root.rotation_euler = (math.radians(23.5), 0, math.radians(175))
        root.keyframe_insert(data_path="rotation_euler", frame=self.end_frame)

    def _create_iss(self, root):
        metal = self._material("ISSMetaMat", (0.9, 0.9, 0.95, 1), metallic=0.85, roughness=0.2)
        panel_mat = self._material("SolarPanelMat", (0.05, 0.15, 0.35, 1), metallic=0.5, roughness=0.25)

        # Core Module
        bpy.ops.mesh.primitive_cube_add(size=1)
        body = self._parent(bpy.context.object, root)
        body.scale = (1.2, 0.45, 0.45)
        body.data.materials.append(metal)

        # Solar Wings
        for x in (-2.2, 2.2):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, 0))
            panel = self._parent(bpy.context.object, root)
            panel.scale = (1.5, 0.06, 0.8)
            panel.data.materials.append(panel_mat)

        # Orbit drift
        root.location = (1.4, 18.0, 0.3)
        root.keyframe_insert(data_path="location", frame=1)
        root.location = (1.8, 17.5, 0.4)
        root.keyframe_insert(data_path="location", frame=self.end_frame)

    def _create_submarine(self, root):
        material = self._material("Submarine", (0.16, 0.32, 0.36, 1), metallic=0.55, roughness=0.3)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16)
        body = self._parent(bpy.context.object, root)
        body.scale = (1.9, 0.65, 0.65)
        body.data.materials.append(material)

    def _create_whale(self, root):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16)
        whale = self._parent(bpy.context.object, root)
        whale.scale = (5.5, 1.7, 1.5)
        whale.data.materials.append(self._material("Whale", (0.05, 0.14, 0.2, 1), roughness=0.55))

    def _create_ocean_floor(self, root):
        bpy.ops.mesh.primitive_plane_add(size=100, location=(0, 0, -10))
        floor = self._parent(bpy.context.object, root)
        floor.data.materials.append(self._material("OceanFloor", (0.035, 0.04, 0.035, 1), roughness=0.95))

    def _create_generic_subject(self, root, asset):
        bpy.ops.mesh.primitive_cube_add(size=1)
        subject = self._parent(bpy.context.object, root)
        subject.name = f"{asset}_placeholder"
        subject.data.materials.append(self._material("GenericSubject", (0.35, 0.45, 0.55, 1), roughness=0.45))

    def _frames_for_timing(self, timing: str) -> tuple[int, int]:
        if timing == "opening":
            return 1, max(2, round(self.end_frame * 0.35))
        if timing == "middle":
            return round(self.end_frame * 0.3), round(self.end_frame * 0.7)
        if timing == "closing":
            return round(self.end_frame * 0.65), self.end_frame
        return 1, self.end_frame

    def _apply_animations(self) -> None:
        for direction in self.dsl.get("animation", []):
            actor = self.objects.get(direction.get("actor", ""))
            if not actor:
                continue
            start, end = self._frames_for_timing(direction.get("timing", "continuous"))
            action = direction.get("action", "float")
            
            if action == "pick_up":
                actor.location = (-1.2, 0, 0)
                actor.keyframe_insert(data_path="location", frame=start)
                actor.location = (-0.4, 0, 1.45)
                actor.keyframe_insert(data_path="location", frame=end)
            elif action == "throw":
                actor.location = (-3.0, 0, 0.4)
                actor.keyframe_insert(data_path="location", frame=start)
                actor.location = (3.0, 1.5, 0.5)
                actor.keyframe_insert(data_path="location", frame=end)
                mid = max(start + 1, round((start + end) / 2))
                actor.location = (0.0, 0.75, 2.8)
                actor.keyframe_insert(data_path="location", frame=mid)
            elif action in {"fall", "descend"}:
                impact_f = min(self.end_frame, int(2.8 * self.fps))
                actor.location = (0, 0, 14.0)
                actor.rotation_euler = (math.radians(-25), math.radians(15), math.radians(45))
                actor.keyframe_insert(data_path="location", frame=1)
                actor.keyframe_insert(data_path="rotation_euler", frame=1)

                actor.location = (0, 0, 0.0)
                actor.rotation_euler = (0, 0, 0)
                actor.keyframe_insert(data_path="location", frame=impact_f)
                actor.keyframe_insert(data_path="rotation_euler", frame=impact_f)

                for f in range(impact_f + 1, self.end_frame + 1):
                    t = (f - impact_f) / self.fps
                    actor.location.z = math.sin(t * 1.2 * 2 * math.pi) * 0.18
                    actor.rotation_euler.x = math.sin(t * 1.8) * 0.08
                    actor.keyframe_insert(data_path="location", frame=f)
                    actor.keyframe_insert(data_path="rotation_euler", frame=f)

            elif action in {"float", "bob", "hover"}:
                for f in range(start, end + 1):
                    t = (f - start) / self.fps
                    actor.location.z = math.sin(t * 1.5 * 2 * math.pi) * 0.16
                    actor.keyframe_insert(data_path="location", frame=f)
            elif action == "impact":
                actor.location = (0, 0, 0.15)
                actor.keyframe_insert(data_path="location", frame=start)
                actor.scale = (1.18, 1.18, 1.18)
                actor.keyframe_insert(data_path="scale", frame=min(end, start + max(1, self.fps // 5)))
                actor.scale = (1, 1, 1)
                actor.keyframe_insert(data_path="scale", frame=end)
            elif action == "arrive":
                actor.location = (0, -5.0, 0.0)
                actor.keyframe_insert(data_path="location", frame=start)
                actor.location = (0, 0, 0.0)
                actor.keyframe_insert(data_path="location", frame=end)

    def _create_camera(self) -> None:
        bpy.ops.object.camera_add()
        camera = bpy.context.object
        bpy.context.scene.camera = camera
        camera_meta = self.dsl.get("camera", {})
        shot_type = camera_meta.get("shot", camera_meta.get("shot_type", "wide"))
        camera.data.lens_unit = "FOV"
        camera.data.angle = math.radians(self.FOV_BY_SHOT.get(shot_type, 52))

        environment = self.dsl["visual"]["environment"]

        if environment == "space":
            camera.location = (0, -2.5, 0.5)
            camera.rotation_euler = (math.radians(88), 0, math.radians(8))
            camera.keyframe_insert(data_path="location", frame=1)
            camera.keyframe_insert(data_path="rotation_euler", frame=1)

            camera.location = (0.3, -2.2, 0.6)
            camera.rotation_euler = (math.radians(88), 0, math.radians(12))
            camera.keyframe_insert(data_path="location", frame=self.end_frame)
            camera.keyframe_insert(data_path="rotation_euler", frame=self.end_frame)
        else:
            impact_f = min(self.end_frame, int(2.8 * self.fps))
            camera.location = (0, -10.0, 7.5)
            camera.rotation_euler = (math.radians(70), 0, 0)
            camera.keyframe_insert(data_path="location", frame=1)
            camera.keyframe_insert(data_path="rotation_euler", frame=1)

            camera.location = (0, -4.5, 2.2)
            camera.rotation_euler = (math.radians(78), 0, 0)
            camera.keyframe_insert(data_path="location", frame=impact_f)
            camera.keyframe_insert(data_path="rotation_euler", frame=impact_f)

            camera.location = (0, -38.0, 26.0)
            camera.rotation_euler = (math.radians(58), 0, 0)
            camera.keyframe_insert(data_path="location", frame=self.end_frame)
            camera.keyframe_insert(data_path="rotation_euler", frame=self.end_frame)

    def _create_graphics(self) -> None:
        environment = self.dsl["visual"]["environment"]
        for i, graphic in enumerate(self.dsl.get("graphics", [])):
            text_str = graphic.get("content") or graphic.get("label") or ""
            if text_str and text_str not in {"Point Nemo"}:
                try:
                    loc_y = 12.0 + (i * 2.0)
                    loc_z = 2.8 - (i * 0.8)
                    loc_x = -3.5 if environment == "space" else -2.5
                    bpy.ops.object.text_add(location=(loc_x, loc_y, loc_z), rotation=(math.radians(75), 0, 0))
                    txt = bpy.context.object
                    txt.data.body = text_str
                    txt.data.size = 0.55
                    txt.data.extrude = 0.05
                    txt.data.materials.append(self._material(f"HUDGlow_{i}", (0.1, 0.9, 1.0, 1.0), emission=4.0))
                    
                    hud_frame = min(self.end_frame, int(1.2 * self.fps))
                    txt.scale = (0.001, 0.001, 0.001)
                    txt.keyframe_insert(data_path="scale", frame=1)
                    txt.keyframe_insert(data_path="scale", frame=hud_frame)
                    txt.scale = (1.0, 1.0, 1.0)
                    txt.keyframe_insert(data_path="scale", frame=hud_frame + 12)
                except Exception as e:
                    print(f"[!] Graphic text note: {e}")

    def _create_lighting(self) -> None:
        environment = self.dsl["visual"]["environment"]
        if environment == "space":
            bpy.ops.object.light_add(type="SUN", location=(25, 5, 20))
            sun = bpy.context.object
            sun.data.energy = 5.0
            sun.data.color = (1.0, 0.98, 0.95)
        else:
            bpy.ops.object.light_add(type="SUN", location=(15, -15, 30))
            sun = bpy.context.object
            sun.data.energy = 3.8
            sun.data.color = (1.0, 0.96, 0.90)
