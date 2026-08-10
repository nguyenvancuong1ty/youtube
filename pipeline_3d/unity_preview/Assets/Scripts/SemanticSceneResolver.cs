using System.Collections.Generic;
using UnityEngine;

namespace ProductionStudio.Engine
{
    /// <summary>
    /// Unity-owned translation of Scene DSL v2 into spatial implementation.
    /// The numbers here are renderer recipes; they are intentionally absent
    /// from the portable Scene DSL and can evolve independently from Blender.
    /// </summary>
    public static class SemanticSceneResolver
    {
        public struct CameraPose
        {
            public Vector3 Position;
            public Quaternion Rotation;
            public float FieldOfView;
        }

        private static readonly Dictionary<string, float> DistanceByShot = new Dictionary<string, float>
        {
            { "establishing", 26f }, { "wide", 16f }, { "medium", 10f },
            { "close_up", 5.5f }, { "macro", 2.8f }, { "overhead", 18f },
            { "cross_section", 13f }, { "diagram", 12f }
        };

        private static readonly Dictionary<string, float> FovByShot = new Dictionary<string, float>
        {
            { "establishing", 62f }, { "wide", 54f }, { "medium", 46f },
            { "close_up", 38f }, { "macro", 30f }, { "overhead", 58f },
            { "cross_section", 50f }, { "diagram", 48f }
        };

        public static CameraPose ResolveCameraStart(CameraIntentData intent, Vector3 focus)
        {
            float distance = DistanceByShot.TryGetValue(intent.shot, out float value) ? value : 12f;
            float lateral = intent.composition == "rule_of_thirds" || intent.composition == "layered_depth"
                ? distance * 0.24f : 0f;
            Vector3 position = intent.composition == "top_down" || intent.composition == "vertical_reveal"
                ? focus + new Vector3(lateral, distance, -distance * 0.15f)
                : focus + new Vector3(lateral, distance * 0.32f, -distance);
            return CreatePose(position, focus, intent.shot);
        }

        public static CameraPose ResolveCameraEnd(CameraIntentData intent, Vector3 focus)
        {
            CameraPose start = ResolveCameraStart(intent, focus);
            Vector3 position = start.Position;
            switch (intent.movement)
            {
                case "pull_back": position = focus + (position - focus) * 1.8f; break;
                case "push_in": position = focus + (position - focus) * 0.6f; break;
                case "slow_descend": position.y -= 5f; break;
                case "rise": position.y += 8f; break;
                case "orbit": position.x += 8f; position.z += 4f; break;
                case "track": position.z += 5f; break;
                case "reveal":
                case "drift": position.x += 3f; break;
            }
            return CreatePose(position, focus, intent.shot);
        }

        private static CameraPose CreatePose(Vector3 position, Vector3 focus, string shot)
        {
            float fov = FovByShot.TryGetValue(shot, out float value) ? value : 50f;
            return new CameraPose
            {
                Position = position,
                Rotation = Quaternion.LookRotation(focus - position, Vector3.up),
                FieldOfView = fov
            };
        }
    }
}
