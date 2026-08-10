using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace ProductionStudio.Engine
{
    /// <summary>
    /// Unity entry point for:
    /// Unity -batchmode -quit -projectPath <project> \
    ///   -executeMethod ProductionStudio.Engine.BatchRenderRunner.RenderFromCommandLine \
    ///   -sceneJson <scene.json> -outputMp4 <clip.mp4>
    /// A GPU graphics device is required to render frames; do not pass -nographics.
    /// </summary>
    public static class BatchRenderRunner
    {
        public static void RenderFromCommandLine()
        {
            try
            {
                Render(ParseArguments(Environment.GetCommandLineArgs()));
                UnityEngine.Debug.Log("[Unity BatchRender] Render completed successfully.");
                Application.Quit(0);
            }
            catch (Exception exception)
            {
                UnityEngine.Debug.LogException(exception);
                Application.Quit(1);
            }
        }

        private static void Render(RenderArguments args)
        {
            if (string.IsNullOrWhiteSpace(args.SceneJsonPath) || string.IsNullOrWhiteSpace(args.OutputMp4Path))
                throw new ArgumentException("Required arguments: -sceneJson <scene.json> -outputMp4 <clip.mp4>");
            if (!File.Exists(args.SceneJsonPath))
                throw new FileNotFoundException("Scene DSL file not found", args.SceneJsonPath);

            SceneDSL dsl = SceneDSLParser.ParseFile(args.SceneJsonPath);
            int frameCount = Mathf.Max(1, Mathf.RoundToInt(dsl.timeline.duration * args.Fps));
            string outputDirectory = Path.GetDirectoryName(Path.GetFullPath(args.OutputMp4Path));
            Directory.CreateDirectory(outputDirectory);
            string frameDirectory = Path.Combine(outputDirectory, "frames_" + Path.GetFileNameWithoutExtension(args.OutputMp4Path));
            if (Directory.Exists(frameDirectory)) Directory.Delete(frameDirectory, true);
            Directory.CreateDirectory(frameDirectory);

            UnityEngine.Debug.Log($"[Unity BatchRender] Rendering {dsl.shot_id}: {frameCount} frames at {args.Width}x{args.Height} / {args.Fps}fps.");
            SemanticSceneBuilder builder = new SemanticSceneBuilder(dsl);
            Camera camera = builder.Build(args.Width, args.Height);
            RenderTexture target = new RenderTexture(args.Width, args.Height, 24, RenderTextureFormat.ARGB32);
            Texture2D readback = new Texture2D(args.Width, args.Height, TextureFormat.RGB24, false);
            camera.targetTexture = target;

            for (int frame = 0; frame < frameCount; frame++)
            {
                float time = frame / (float)args.Fps;
                builder.Evaluate(time);
                camera.Render();
                RenderTexture.active = target;
                readback.ReadPixels(new Rect(0, 0, args.Width, args.Height), 0, 0);
                readback.Apply(false, false);
                string framePath = Path.Combine(frameDirectory, $"frame_{frame + 1:D04}.png");
                File.WriteAllBytes(framePath, readback.EncodeToPNG());
            }

            RenderTexture.active = null;
            camera.targetTexture = null;
            UnityEngine.Object.DestroyImmediate(readback);
            UnityEngine.Object.DestroyImmediate(target);
            EncodeMp4(args, frameDirectory);
            if (!args.KeepFrames) Directory.Delete(frameDirectory, true);
        }

        private static void EncodeMp4(RenderArguments args, string frameDirectory)
        {
            ProcessStartInfo startInfo = new ProcessStartInfo
            {
                FileName = args.FfmpegPath,
                Arguments = $"-y -framerate {args.Fps} -i {Quote(Path.Combine(frameDirectory, "frame_%04d.png"))} -c:v libx264 -pix_fmt yuv420p -preset veryfast -crf 17 {Quote(args.OutputMp4Path)}",
                UseShellExecute = false,
                RedirectStandardError = true,
                RedirectStandardOutput = true,
                CreateNoWindow = true,
            };
            using (Process process = Process.Start(startInfo))
            {
                string stderr = process.StandardError.ReadToEnd();
                process.WaitForExit();
                if (process.ExitCode != 0)
                    throw new InvalidOperationException("FFmpeg failed while encoding Unity frames:\n" + stderr);
            }
        }

        private static RenderArguments ParseArguments(string[] commandLine)
        {
            RenderArguments result = new RenderArguments();
            for (int index = 0; index < commandLine.Length; index++)
            {
                if (commandLine[index] == "-keepFrames")
                {
                    result.KeepFrames = true;
                    continue;
                }
                if (index + 1 >= commandLine.Length) continue;
                string value = commandLine[index + 1];
                switch (commandLine[index])
                {
                    case "-sceneJson": result.SceneJsonPath = value; break;
                    case "-outputMp4": result.OutputMp4Path = value; break;
                    case "-width": result.Width = ParsePositive(value, "width"); break;
                    case "-height": result.Height = ParsePositive(value, "height"); break;
                    case "-fps": result.Fps = ParsePositive(value, "fps"); break;
                    case "-ffmpeg": result.FfmpegPath = value; break;
                }
            }
            return result;
        }

        private static int ParsePositive(string value, string name)
        {
            if (!int.TryParse(value, NumberStyles.Integer, CultureInfo.InvariantCulture, out int parsed) || parsed <= 0)
                throw new ArgumentException($"-{name} must be a positive integer.");
            return parsed;
        }

        private static string Quote(string value) => "\"" + value.Replace("\"", "\\\"") + "\"";

        private sealed class RenderArguments
        {
            public string SceneJsonPath;
            public string OutputMp4Path;
            public string FfmpegPath = "ffmpeg";
            public int Width = 1920;
            public int Height = 1080;
            public int Fps = 30;
            public bool KeepFrames;
        }
    }
}
