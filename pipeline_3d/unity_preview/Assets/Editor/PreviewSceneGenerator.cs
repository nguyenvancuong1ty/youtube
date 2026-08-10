#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace ProductionStudio.Preview
{
    [InitializeOnLoad]
    public static class PreviewSceneGenerator
    {
        private const string ScenePath = "Assets/Scenes/OceanFriendPreview.unity";

        static PreviewSceneGenerator()
        {
            EditorApplication.delayCall += EnsureScene;
        }

        private static void EnsureScene()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) return;
            if (File.Exists(ScenePath)) return;
            Directory.CreateDirectory("Assets/Scenes");
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            GameObject root = new GameObject("OceanFriendSemanticPreview");
            root.AddComponent<SemanticPreviewBehaviour>();
            EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(), ScenePath);
            Selection.activeGameObject = root;
            Debug.Log("[Semantic Preview] Created Assets/Scenes/OceanFriendPreview.unity");
        }
    }
}
#endif
