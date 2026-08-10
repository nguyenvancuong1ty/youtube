using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace ProductionStudio.Preview
{
    public class SemanticPreviewBehaviour : MonoBehaviour
    {
        [Tooltip("Scene DSL v2 file relative to StreamingAssets/scenes")]
        public string shot = "shot_001.scene.json";

        private ProductionStudio.Engine.SceneDSL dsl;
        private readonly Dictionary<string, Transform> actors = new Dictionary<string, Transform>();
        private Camera previewCamera;
        private Vector3 cameraStart;
        private Vector3 cameraEnd;
        private Vector3 focusPosition;
        private float elapsed;

        private void Start()
        {
            string path = Path.Combine(Application.streamingAssetsPath, "scenes", shot);
            dsl = ProductionStudio.Engine.SceneDSLParser.ParseFile(path);
            BuildPreview();
        }

        private void BuildPreview()
        {
            RenderSettings.ambientLight = dsl.visual.environment == "space"
                ? new Color(0.015f, 0.02f, 0.05f)
                : new Color(0.18f, 0.28f, 0.38f);
            if (dsl.visual.environment != "space")
            {
                GameObject water = GameObject.CreatePrimitive(PrimitiveType.Plane);
                water.name = "RendererOwnedWater";
                water.transform.localScale = Vector3.one * 40f;
                water.GetComponent<Renderer>().material = Material(ColorFromEnvironment());
            }

            foreach (ProductionStudio.Engine.SubjectData subject in dsl.visual.subjects)
            {
                GameObject actor = CreateSubject(subject.asset);
                actors[subject.asset] = actor.transform;
            }
            focusPosition = actors.TryGetValue(dsl.camera.focus, out Transform focus)
                ? focus.position
                : Vector3.zero;

            GameObject cameraObject = new GameObject("RendererOwnedSemanticCamera");
            previewCamera = cameraObject.AddComponent<Camera>();
            previewCamera.fieldOfView = 50f;
            ProductionStudio.Engine.SemanticSceneResolver.CameraPose start =
                ProductionStudio.Engine.SemanticSceneResolver.ResolveCameraStart(dsl.camera, focusPosition);
            ProductionStudio.Engine.SemanticSceneResolver.CameraPose end =
                ProductionStudio.Engine.SemanticSceneResolver.ResolveCameraEnd(dsl.camera, focusPosition);
            cameraStart = start.Position;
            cameraEnd = end.Position;
            previewCamera.transform.position = cameraStart;
            previewCamera.transform.rotation = start.Rotation;

            CreateGraphics();
            CreateLight();
        }

        private GameObject CreateSubject(string asset)
        {
            GameObject root = new GameObject(asset);
            if (asset == "earth_globe" || asset == "earth")
            {
                GameObject sphere = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                sphere.transform.SetParent(root.transform, false);
                sphere.transform.localScale = Vector3.one * 8f;
                sphere.GetComponent<Renderer>().material = Material(new Color(0.04f, 0.24f, 0.75f));
            }
            else if (asset == "character_friend" || asset == "character_friend_lifebuoy")
            {
                GameObject buoy = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                buoy.transform.SetParent(root.transform, false);
                buoy.transform.localScale = new Vector3(1.3f, 0.18f, 1.3f);
                buoy.GetComponent<Renderer>().material = Material(new Color(1f, 0.24f, 0.02f));
                GameObject head = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                head.transform.SetParent(root.transform, false);
                head.transform.localPosition = Vector3.up * 0.55f;
                head.transform.localScale = Vector3.one * 0.72f;
                head.GetComponent<Renderer>().material = Material(new Color(0.95f, 0.72f, 0.56f));
            }
            else
            {
                GameObject mesh = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                mesh.transform.SetParent(root.transform, false);
                mesh.GetComponent<Renderer>().material = Material(new Color(0.3f, 0.5f, 0.65f));
            }
            return root;
        }

        private void CreateGraphics()
        {
            if (dsl.graphics == null) return;
            for (int i = 0; i < dsl.graphics.Length; i++)
            {
                ProductionStudio.Engine.GraphicIntentData graphic = dsl.graphics[i];
                GameObject label = new GameObject("Graphic_" + graphic.type);
                label.transform.SetParent(previewCamera.transform, false);
                label.transform.localPosition = new Vector3(0f, 0.28f - i * 0.18f, 2.5f);
                label.transform.localRotation = Quaternion.identity;
                TextMesh text = label.AddComponent<TextMesh>();
                text.text = graphic.content;
                text.anchor = TextAnchor.MiddleCenter;
                text.alignment = TextAlignment.Center;
                text.characterSize = 0.16f;
                text.fontSize = 64;
                text.color = new Color(0.7f, 0.95f, 1f);
            }
        }

        private void CreateLight()
        {
            GameObject lightObject = new GameObject("RendererOwnedKeyLight");
            Light light = lightObject.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = dsl.visual.environment == "space" ? 1.8f : 1.2f;
            lightObject.transform.rotation = Quaternion.Euler(35f, -25f, 0f);
        }

        private void Update()
        {
            if (dsl == null || previewCamera == null) return;
            elapsed += Time.deltaTime;
            float progress = Mathf.Clamp01(elapsed / Mathf.Max(0.1f, dsl.timeline.duration));
            float eased = Mathf.SmoothStep(0f, 1f, progress);
            previewCamera.transform.position = Vector3.Lerp(cameraStart, cameraEnd, eased);
            previewCamera.transform.LookAt(focusPosition);

            if (dsl.animation == null) return;
            foreach (ProductionStudio.Engine.AnimationIntentData animation in dsl.animation)
            {
                if (!actors.TryGetValue(animation.actor, out Transform actor)) continue;
                if (animation.action == "descend" || animation.action == "fall")
                    actor.position = new Vector3(0f, Mathf.Lerp(3f, -1f, progress), 0f);
                else if (animation.action == "bob" || animation.action == "float")
                    actor.position = new Vector3(0f, Mathf.Sin(elapsed * 2f) * 0.15f, 0f);
                else if (animation.action == "rotate" || animation.action == "orbit")
                    actor.Rotate(Vector3.up, 12f * Time.deltaTime, Space.World);
            }
        }

        private Color ColorFromEnvironment()
        {
            return dsl.visual.environment == "underwater_abyss" || dsl.visual.environment == "deep_ocean"
                ? new Color(0.01f, 0.12f, 0.28f)
                : new Color(0.01f, 0.28f, 0.48f);
        }

        private static Material Material(Color color)
        {
            Material material = new Material(Shader.Find("Standard"));
            material.color = color;
            return material;
        }
    }
}
