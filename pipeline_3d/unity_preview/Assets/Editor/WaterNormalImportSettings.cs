using UnityEditor;
using UnityEngine;

namespace ProductionStudio.Editor
{
    public sealed class WaterNormalImportSettings : AssetPostprocessor
    {
        private void OnPreprocessTexture()
        {
            if (assetPath.EndsWith("Resources/Content/Water/waternormals.jpg"))
            {
                TextureImporter importer = (TextureImporter)assetImporter;
                importer.textureType = TextureImporterType.NormalMap;
                importer.sRGBTexture = false;
                importer.mipmapEnabled = true;
                importer.wrapMode = TextureWrapMode.Repeat;
            }
        }
    }
}
