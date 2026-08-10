using System;
using System.Collections.Generic;
using UnityEngine;

namespace ProductionStudio.Engine
{
    /// <summary>
    /// Unity's concrete implementation of the semantic Scene DSL contract.
    /// Scene DSL contains no positions, FOV or keyframes: this class owns them.
    /// It intentionally uses primitives as a deterministic batch-render preview;
    /// production prefab factories can replace individual Create* methods later.
    /// </summary>
    public sealed class SemanticSceneBuilder
    {
        private readonly SceneDSL dsl;
        private readonly Dictionary<string, Transform> actors = new Dictionary<string, Transform>();
        private readonly Dictionary<string, string> carriedTargets = new Dictionary<string, string>();
        private readonly Dictionary<string, string> thrownTargets = new Dictionary<string, string>();
        private readonly List<TimedGraphic> graphics = new List<TimedGraphic>();
        private Camera camera;
        private Material waterMaterial;
        private Vector3 cameraStart;
        private Vector3 cameraEnd;

        private struct TimedGraphic
        {
            public GameObject Object;
            public string Timing;
        }

        public SemanticSceneBuilder(SceneDSL sceneDsl)
        {
            dsl = sceneDsl ?? throw new ArgumentNullException(nameof(sceneDsl));
        }

        public Camera Build(int width, int height)
        {
            CreateEnvironment();
            CreateSubjects();
            ConfigureInteractions();
            CreateCamera(width, height);
            CreateGraphics();
            CreateLighting();
            return camera;
        }

        public void Evaluate(float localTime)
        {
            float duration = Mathf.Max(0.001f, dsl.timeline.duration);
            float progress = Mathf.Clamp01(localTime / duration);
            if (waterMaterial != null)
                waterMaterial.SetTextureOffset("_BumpMap", new Vector2(localTime * 0.018f, localTime * 0.027f));
            ApplyAnimations(localTime, progress);

            Transform focus = FindFocus();
            Vector3 focusPosition = focus != null ? focus.position : Vector3.zero;
            float eased = Mathf.SmoothStep(0f, 1f, progress);
            camera.transform.position = Vector3.Lerp(cameraStart, cameraEnd, eased);
            camera.transform.rotation = Quaternion.LookRotation(focusPosition - camera.transform.position, Vector3.up);

            foreach (TimedGraphic graphic in graphics)
            {
                graphic.Object.SetActive(IsActiveAt(graphic.Timing, progress));
            }
        }

        private void CreateEnvironment()
        {
            bool space = dsl.visual.environment == "space";
            RenderSettings.ambientLight = space
                ? new Color(0.008f, 0.012f, 0.025f)
                : new Color(0.18f, 0.28f, 0.38f);

            if (space) return;
            ConfigureOceanSky();
            GameObject surface = GameObject.CreatePrimitive(PrimitiveType.Plane);
            surface.name = "RendererOwnedOceanSurface";
            surface.transform.localScale = Vector3.one * 40f;
            Material water = CreateMaterial(dsl.visual.environment == "deep_ocean" || dsl.visual.environment == "underwater_abyss"
                ? new Color(0.005f, 0.06f, 0.16f)
                : new Color(0.005f, 0.20f, 0.34f));
            water.name = "RendererOwnedOceanMaterial";
            water.SetFloat("_Glossiness", 0.88f);
            water.SetFloat("_Metallic", 0.18f);
            Texture2D waterNormals = Resources.Load<Texture2D>("Content/Water/waternormals");
            if (waterNormals != null)
            {
                water.SetTexture("_BumpMap", waterNormals);
                water.SetTextureScale("_BumpMap", new Vector2(7f, 7f));
                water.SetFloat("_BumpScale", 1.15f);
                water.EnableKeyword("_NORMALMAP");
            }
            waterMaterial = water;
            surface.GetComponent<Renderer>().sharedMaterial = water;
        }

        private static void ConfigureOceanSky()
        {
            Texture panorama = Resources.Load<Texture2D>("Content/Environment/belfast_sunset_puresky_4k");
            Shader shader = Shader.Find("Skybox/Panoramic");
            if (panorama == null || shader == null) return;

            Material skybox = new Material(shader) { name = "BelfastPureSky_CC0_Skybox" };
            skybox.SetTexture("_MainTex", panorama);
            skybox.SetFloat("_Exposure", 0.75f);
            RenderSettings.skybox = skybox;
        }

        private void CreateSubjects()
        {
            if (dsl.visual.subjects == null) return;
            foreach (SubjectData subject in dsl.visual.subjects)
            {
                GameObject root = new GameObject(subject.asset);
                actors[subject.asset] = root.transform;
                string asset = subject.asset.ToLowerInvariant();
                if (asset == "earth_globe" || asset == "earth")
                    CreateEarth(root.transform);
                else if (asset.StartsWith("character_") || asset == "character" || asset == "human")
                {
                    CreateCharacter(root.transform);
                    root.transform.position = subject.role == "secondary" ? new Vector3(1.1f, 0f, 0f) : new Vector3(-1.1f, 0f, 0f);
                }
                else if (asset == "submarine" || asset == "submersible")
                    CreateSubmarine(root.transform);
                else if (asset.Contains("whale"))
                    CreateWhale(root.transform);
                else
                    CreateGeneric(root.transform);
            }
        }

        private void ConfigureInteractions()
        {
            if (dsl.interactions == null) return;
            foreach (InteractionIntentData interaction in dsl.interactions)
            {
                if (interaction.type == "carry") carriedTargets[interaction.actor] = interaction.target;
                if (interaction.type == "throw") thrownTargets[interaction.actor] = interaction.target;
            }
        }

        private static void CreateEarth(Transform root)
        {
            GameObject earth = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            earth.name = "Earth";
            earth.transform.SetParent(root, false);
            earth.transform.localScale = Vector3.one * 8f;
            Material earthMaterial = CreateMaterial(Color.white);
            Texture diffuse = Resources.Load<Texture2D>("Content/Earth/earth_diffuse_4k");
            if (diffuse != null) earthMaterial.mainTexture = diffuse;
            earth.GetComponent<Renderer>().sharedMaterial = earthMaterial;
        }

        private static void CreateCharacter(Transform root)
        {
            GameObject model = Resources.Load<GameObject>("Content/Characters/TimelineDefaultMale/DefaultMale");
            if (model != null)
            {
                GameObject body = UnityEngine.Object.Instantiate(model, root);
                body.name = "TimelineDefaultMale";
                body.transform.localPosition = new Vector3(0f, -0.55f, 0f);
                body.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
                body.transform.localScale = Vector3.one * 0.85f;
                ApplyDefaultMaleMaterial(body);
            }

            CreateLifebuoy(root);

            if (model != null) return;
            GameObject head = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            head.name = "CharacterHeadPreview";
            head.transform.SetParent(root, false);
            head.transform.localPosition = Vector3.up * 0.48f;
            head.transform.localScale = Vector3.one * 0.72f;
            head.GetComponent<Renderer>().sharedMaterial = CreateMaterial(new Color(0.95f, 0.72f, 0.56f));
        }

        private static void ApplyDefaultMaleMaterial(GameObject body)
        {
            Texture albedo = Resources.Load<Texture2D>("Content/Characters/TimelineDefaultMale/DefaultMale_Albedo");
            if (albedo == null) return;
            Material material = CreateMaterial(Color.white);
            material.mainTexture = albedo;
            material.SetFloat("_Glossiness", 0.32f);
            foreach (Renderer renderer in body.GetComponentsInChildren<Renderer>())
                renderer.sharedMaterial = material;
        }

        private static void CreateLifebuoy(Transform root)
        {
            const int segments = 36;
            const int sides = 10;
            const float outerRadius = 0.76f;
            const float tubeRadius = 0.17f;
            Vector3[] vertices = new Vector3[segments * sides];
            Vector2[] uv = new Vector2[vertices.Length];
            int[] triangles = new int[segments * sides * 6];
            for (int segment = 0; segment < segments; segment++)
            {
                float angle = segment * Mathf.PI * 2f / segments;
                Vector3 center = new Vector3(Mathf.Cos(angle) * outerRadius, 0f, Mathf.Sin(angle) * outerRadius);
                for (int side = 0; side < sides; side++)
                {
                    float tubeAngle = side * Mathf.PI * 2f / sides;
                    int index = segment * sides + side;
                    vertices[index] = center + new Vector3(Mathf.Cos(angle) * Mathf.Cos(tubeAngle) * tubeRadius, Mathf.Sin(tubeAngle) * tubeRadius, Mathf.Sin(angle) * Mathf.Cos(tubeAngle) * tubeRadius);
                    uv[index] = new Vector2(segment / (float)segments, side / (float)sides);
                    int nextSegment = (segment + 1) % segments;
                    int nextSide = (side + 1) % sides;
                    int triangle = index * 6;
                    triangles[triangle] = index;
                    triangles[triangle + 1] = nextSegment * sides + side;
                    triangles[triangle + 2] = nextSegment * sides + nextSide;
                    triangles[triangle + 3] = index;
                    triangles[triangle + 4] = nextSegment * sides + nextSide;
                    triangles[triangle + 5] = segment * sides + nextSide;
                }
            }
            Mesh mesh = new Mesh { name = "RendererOwnedLifebuoyMesh" };
            mesh.vertices = vertices;
            mesh.uv = uv;
            mesh.triangles = triangles;
            mesh.RecalculateNormals();
            GameObject buoy = new GameObject("Lifebuoy");
            buoy.transform.SetParent(root, false);
            buoy.AddComponent<MeshFilter>().sharedMesh = mesh;
            buoy.AddComponent<MeshRenderer>().sharedMaterial = CreateMaterial(new Color(1f, 0.18f, 0.015f));
        }

        private static void CreateSubmarine(Transform root)
        {
            GameObject body = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            body.name = "SubmarinePreview";
            body.transform.SetParent(root, false);
            body.transform.localScale = new Vector3(3.8f, 1.2f, 1.2f);
            body.GetComponent<Renderer>().sharedMaterial = CreateMaterial(new Color(0.14f, 0.34f, 0.38f));
        }

        private static void CreateWhale(Transform root)
        {
            GameObject body = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            body.name = "WhalePreview";
            body.transform.SetParent(root, false);
            body.transform.localScale = new Vector3(11f, 3f, 3f);
            body.GetComponent<Renderer>().sharedMaterial = CreateMaterial(new Color(0.04f, 0.13f, 0.2f));
        }

        private static void CreateGeneric(Transform root)
        {
            GameObject primitive = GameObject.CreatePrimitive(PrimitiveType.Cube);
            primitive.name = "GenericPreview";
            primitive.transform.SetParent(root, false);
            primitive.GetComponent<Renderer>().sharedMaterial = CreateMaterial(new Color(0.3f, 0.5f, 0.65f));
        }

        private void CreateCamera(int width, int height)
        {
            GameObject objectCamera = new GameObject("RendererOwnedSemanticCamera");
            camera = objectCamera.AddComponent<Camera>();
            camera.clearFlags = dsl.visual.environment == "space" ? CameraClearFlags.SolidColor : CameraClearFlags.Skybox;
            camera.backgroundColor = dsl.visual.environment == "space" ? Color.black : new Color(0.05f, 0.25f, 0.42f);
            camera.aspect = (float)width / height;
            camera.nearClipPlane = 0.01f;

            Transform focus = FindFocus();
            Vector3 focusPosition = focus != null ? focus.position : Vector3.zero;
            SemanticSceneResolver.CameraPose start = SemanticSceneResolver.ResolveCameraStart(dsl.camera, focusPosition);
            SemanticSceneResolver.CameraPose end = SemanticSceneResolver.ResolveCameraEnd(dsl.camera, focusPosition);
            cameraStart = start.Position;
            cameraEnd = end.Position;
            camera.fieldOfView = start.FieldOfView;
            camera.transform.position = cameraStart;
            camera.transform.rotation = start.Rotation;
        }

        private void CreateGraphics()
        {
            if (dsl.graphics == null) return;
            for (int index = 0; index < dsl.graphics.Length; index++)
            {
                GraphicIntentData graphic = dsl.graphics[index];
                if (graphic.type == "none") continue;
                GameObject objectText = new GameObject("Graphic_" + graphic.type);
                objectText.transform.SetParent(camera.transform, false);
                // Keep semantic graphics readable without letting a label dominate the shot.
                objectText.transform.localPosition = new Vector3(0f, 0.25f - index * 0.14f, 5f);
                TextMesh text = objectText.AddComponent<TextMesh>();
                text.text = graphic.content;
                text.anchor = TextAnchor.MiddleCenter;
                text.alignment = TextAlignment.Center;
                text.characterSize = 0.075f;
                text.fontSize = 64;
                text.color = new Color(0.68f, 0.95f, 1f);
                graphics.Add(new TimedGraphic { Object = objectText, Timing = graphic.timing });
            }
        }

        private void CreateLighting()
        {
            GameObject lightObject = new GameObject("RendererOwnedKeyLight");
            Light light = lightObject.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = dsl.visual.environment == "space" ? 1.8f : 1.25f;
            lightObject.transform.rotation = Quaternion.Euler(35f, -25f, 0f);
        }

        private void ApplyAnimations(float time, float progress)
        {
            if (dsl.animation == null) return;
            foreach (AnimationIntentData animation in dsl.animation)
            {
                if (!actors.TryGetValue(animation.actor, out Transform actor))
                    actor = FindActionActor(animation.actor);
                if (actor == null) continue;
                switch (animation.action)
                {
                    case "pick_up":
                        actor.position = new Vector3(-1.2f + progress * 1.2f, Mathf.Lerp(0f, 1.4f, progress), 0f);
                        PlaceCarriedTarget(animation.actor, actor);
                        break;
                    case "throw":
                        actor.position = new Vector3(-1.2f, 0f, 0f);
                        if (thrownTargets.TryGetValue(animation.actor, out string thrownId) && actors.TryGetValue(thrownId, out Transform thrown))
                            thrown.position = new Vector3(Mathf.Lerp(-0.5f, 5.5f, progress), Mathf.Sin(progress * Mathf.PI) * 2.6f, 0f);
                        break;
                    case "fall":
                        actor.position = new Vector3(0f, Mathf.Lerp(8f, 0f, progress), 0f);
                        break;
                    case "impact":
                        actor.position = new Vector3(0f, 0f, 0f);
                        actor.localScale = Vector3.one * (1f + Mathf.Sin(progress * Mathf.PI) * 0.08f);
                        break;
                    case "arrive":
                        actor.position = new Vector3(0f, 0f, Mathf.Lerp(-8f, 0f, progress));
                        break;
                    case "descend":
                        actor.position = new Vector3(0f, Mathf.Lerp(3f, -7f, progress), 0f);
                        break;
                    case "bob":
                    case "float":
                    case "swim":
                        actor.position = new Vector3(0f, Mathf.Sin(time * 2f) * 0.15f, animation.action == "swim" ? time * 0.35f : 0f);
                        break;
                    case "rotate":
                    case "orbit":
                        actor.rotation = Quaternion.Euler(0f, time * 12f, 0f);
                        break;
                }
            }
        }

        private void PlaceCarriedTarget(string carrierId, Transform carrier)
        {
            if (carriedTargets.TryGetValue(carrierId, out string targetId) && actors.TryGetValue(targetId, out Transform target))
                target.position = carrier.position + new Vector3(0.65f, 0.9f, 0f);
        }

        private Transform FindActionActor(string actor)
        {
            if (actor == "victim" && actors.TryGetValue("character_friend", out Transform victim)) return victim;
            if (actor == "friend" && actors.TryGetValue("character_friend", out Transform friend)) return friend;
            return null;
        }

        private Transform FindFocus()
        {
            return actors.TryGetValue(dsl.camera.focus, out Transform focus) ? focus : null;
        }

        private static bool IsActiveAt(string timing, float progress)
        {
            switch (timing)
            {
                case "opening": return progress <= 0.45f;
                case "middle": return progress >= 0.25f && progress <= 0.78f;
                case "closing": return progress >= 0.58f;
                default: return true;
            }
        }

        private static Material CreateMaterial(Color color)
        {
            Shader shader = Shader.Find("Standard") ?? Shader.Find("Sprites/Default");
            Material material = new Material(shader);
            material.color = color;
            return material;
        }
    }
}
