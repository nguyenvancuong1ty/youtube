#!/usr/bin/env node
/**
 * Agent 3: BullMQ Queue & Worker Orchestrator
 * Coordinates distributed 3D render jobs across local GPU workers.
 */
const { Queue, Worker, QueueEvents } = require('bullmq');
const IORedis = require('ioredis');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const connection = new IORedis({
  host: '127.0.0.1',
  port: 6379,
  maxRetriesPerRequest: null,
});

const QUEUE_NAME = '3d_render_queue';
const renderQueue = new Queue(QUEUE_NAME, { connection });
const queueEvents = new QueueEvents(QUEUE_NAME, { connection });

function executeBlenderRender(sceneJsonPath, outputMp4Path) {
  return new Promise((resolve, reject) => {
    const blenderScript = path.resolve(__dirname, '../renderers/blender/blender_headless_renderer.py');
    const args = [
      '--background',
      '--python',
      blenderScript,
      '--',
      '--scene',
      sceneJsonPath,
      '--output',
      outputMp4Path,
    ];

    console.log(`🚀 [BullMQ Worker] Spawning Blender GPU render for: ${path.basename(sceneJsonPath)}`);
    const proc = spawn('blender', args);

    proc.stdout.on('data', (data) => {
      const line = data.toString().trim();
      if (line.includes('Rendered') || line.includes('Frame')) {
        process.stdout.write(`\r[GPU Render Progress] ${line}`);
      }
    });

    proc.stderr.on('data', (data) => {
      // Ignore info warnings from OpenGL
    });

    proc.on('close', (code) => {
      if (code === 0) {
        console.log(`\n✅ [BullMQ Worker] Render completed: ${outputMp4Path}`);
        resolve(outputMp4Path);
      } else {
        reject(new Error(`Blender process exited with code ${code}`));
      }
    });
  });
}

function executeUnityRender(sceneJsonPath, outputMp4Path) {
  const unityExecutable = process.env.UNITY_EXECUTABLE;
  const unityProjectPath = process.env.UNITY_PROJECT_PATH || path.resolve(__dirname, '../unity_preview');
  if (!unityExecutable) {
    return Promise.reject(new Error('UNITY_EXECUTABLE is required for renderer=unity.'));
  }
  return new Promise((resolve, reject) => {
    const args = [
      '-batchmode',
      '-quit',
      '-projectPath', unityProjectPath,
      '-executeMethod', 'ProductionStudio.Engine.BatchRenderRunner.RenderFromCommandLine',
      '-sceneJson', sceneJsonPath,
      '-outputMp4', outputMp4Path,
    ];
    console.log(`🚀 [BullMQ Worker] Spawning Unity batch render for: ${path.basename(sceneJsonPath)}`);
    const proc = spawn(unityExecutable, args);
    proc.stdout.on('data', (data) => process.stdout.write(data.toString()));
    proc.stderr.on('data', (data) => process.stderr.write(data.toString()));
    proc.on('close', (code) => {
      if (code === 0) resolve(outputMp4Path);
      else reject(new Error(`Unity batch process exited with code ${code}`));
    });
  });
}

function startWorker() {
  console.log('👷 [BullMQ] Starting 3D GPU Render Worker on RTX 5060 Ti...');

  const worker = new Worker(
    QUEUE_NAME,
    async (job) => {
      console.log(`\n📥 [BullMQ Job Received] ${job.data.shotId} (Job ID: ${job.id})`);
      const { scenePath, outputPath, renderer = 'blender' } = job.data;

      if (renderer === 'blender') {
        return await executeBlenderRender(scenePath, outputPath);
      } else if (renderer === 'unity') {
        return await executeUnityRender(scenePath, outputPath);
      } else {
        throw new Error(`Renderer ${renderer} not implemented yet`);
      }
    },
    {
      connection,
      concurrency: 1, // Unity Editor processes must own the graphics device one at a time.
    }
  );

  worker.on('completed', (job, returnvalue) => {
    console.log(`🎯 [Job ${job.id} Succeeded] Shot: ${job.data.shotId} -> ${returnvalue}`);
  });

  worker.on('failed', (job, err) => {
    console.error(`❌ [Job ${job.id} Failed] Shot: ${job.data.shotId}:`, err.message);
  });

  return worker;
}

async function enqueueShots(scenesDir, outputClipsDir) {
  const files = fs.readdirSync(scenesDir).filter((f) => f.endsWith('.scene.json'));
  console.log(`📋 [BullMQ Orchestrator] Enqueuing ${files.length} shot(s)...`);

  const jobPromises = files.map((file) => {
    const shotId = file.replace('.scene.json', '').toUpperCase();
    const scenePath = path.resolve(scenesDir, file);
    const outputPath = path.resolve(outputClipsDir, `${shotId.toLowerCase()}.mp4`);

    return renderQueue.add(
      'render_shot',
      {
        shotId,
        scenePath,
        outputPath,
        renderer: process.env.RENDERER || 'blender',
      },
      {
        removeOnComplete: true,
        removeOnFail: false,
      }
    );
  });

  const jobs = await Promise.all(jobPromises);
  console.log(`✅ [BullMQ] ${jobs.length} jobs successfully scheduled in queue!`);
  return jobs;
}

// CLI entry point
const args = process.argv.slice(2);
const command = args[0];

if (command === 'worker') {
  startWorker();
} else if (command === 'enqueue') {
  const scenesDir = args[1] || './scenes';
  const outDir = args[2] || './clips';
  enqueueShots(scenesDir, outDir).then(() => process.exit(0));
} else {
  // Run all mode (Orchestrate: Enqueue + Process + Wait until complete)
  const scenesDir = args[0] || './scenes';
  const outDir = args[1] || './clips';

  (async () => {
    fs.mkdirSync(outDir, { recursive: true });
    const worker = startWorker();
    const jobs = await enqueueShots(scenesDir, outDir);

    let completedCount = 0;
    const totalJobs = jobs.length;

    await new Promise((resolve) => {
      queueEvents.on('completed', ({ jobId }) => {
        completedCount++;
        console.log(`📊 [Queue Progress] ${completedCount}/${totalJobs} shots rendered.`);
        if (completedCount >= totalJobs) {
          resolve();
        }
      });
    });

    console.log(`\n🎉 [BullMQ] All ${totalJobs} shots successfully rendered!`);
    await worker.close();
    await renderQueue.close();
    await queueEvents.close();
    await connection.quit();
    process.exit(0);
  })();
}
