using System;
using System.IO;
using UnityEngine;

namespace ProductionStudio.Engine
{
    // Scene DSL v2 holds portable intent only. Unity's scene builder and
    // SemanticSceneResolver own all Transform, FOV, easing and physics values.
    [Serializable]
    public class SceneDSL
    {
        public string schema_version;
        public string shot_id;
        public TimelineData timeline;
        public VisualData visual;
        public CameraIntentData camera;
        public AnimationIntentData[] animation;
        public InteractionIntentData[] interactions;
        public GraphicIntentData[] graphics;
        public string transition;
        public SourceData source;
    }

    [Serializable]
    public class TimelineData
    {
        public float start;
        public float end;
        public float duration;
    }

    [Serializable]
    public class VisualData
    {
        public string concept;
        public string environment;
        public SubjectData[] subjects;
    }

    [Serializable]
    public class SubjectData
    {
        public string asset;
        public string role;
        public string purpose;
    }

    [Serializable]
    public class CameraIntentData
    {
        public string shot;
        public string composition;
        public string movement;
        public string focus;
        public string pace;
        public string emphasis;
    }

    [Serializable]
    public class AnimationIntentData
    {
        public string event_id;
        public string actor;
        public string target;
        public string action;
        public string timing;
        public string intensity;
    }

    [Serializable]
    public class InteractionIntentData
    {
        public string type;
        public string actor;
        public string target;
        public string event_id;
        public string timing;
    }

    [Serializable]
    public class GraphicIntentData
    {
        public string type;
        public string content;
        public string purpose;
        public string timing;
    }

    [Serializable]
    public class SourceData
    {
        public string beat_id;
        public string[] source_shot_ids;
        public string narration_summary;
        public string[] action_event_ids;
    }

    public static class SceneDSLParser
    {
        public static SceneDSL ParseJson(string jsonContent)
        {
            SceneDSL scene = JsonUtility.FromJson<SceneDSL>(jsonContent);
            if (scene == null || scene.schema_version != "2.0")
            {
                throw new ArgumentException("Unity renderer requires semantic Scene DSL schema_version 2.0.");
            }
            return scene;
        }

        public static SceneDSL ParseFile(string filePath)
        {
            if (!File.Exists(filePath))
            {
                throw new FileNotFoundException($"Scene DSL file not found: {filePath}");
            }
            return ParseJson(File.ReadAllText(filePath));
        }
    }
}
