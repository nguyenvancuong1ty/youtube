// Flow Studio - Canvas Node Graph Engine
let projectData = null;
let scale = 1.0;
let panX = 60;
let panY = 40;
let isDragging = false;
let startX = 0;
let startY = 0;
let currentFilter = 'all';

const viewport = document.getElementById('canvas-viewport');
const world = document.getElementById('canvas-world');
const nodesLayer = document.getElementById('nodes-layer');
const connectionsLayer = document.getElementById('connections-layer');

// Initialize
window.addEventListener('DOMContentLoaded', async () => {
  await fetchProjectData();
  setupCanvasNavigation();
  setupUIEventListeners();
  renderCanvas();
});

async function fetchProjectData() {
  try {
    const res = await fetch('/api/project');
    projectData = await res.json();
    updateHeaderStats();
  } catch (err) {
    console.error('Failed to load project data:', err);
  }
}

function updateHeaderStats() {
  if (!projectData) return;
  document.getElementById('project-title').textContent = `${projectData.title} (${projectData.total_duration.toFixed(1)}s)`;
  document.getElementById('progress-text').textContent = `${projectData.completed_shots} / ${projectData.total_shots} (${projectData.progress_pct}%)`;
  document.getElementById('progress-bar').style.width = `${projectData.progress_pct}%`;
  const summary = projectData.execution_summary || {};
  const summaryEl = document.getElementById('strategy-summary');
  if (summaryEl) {
    summaryEl.innerHTML = Object.entries(summary)
      .filter(([, count]) => count > 0)
      .map(([strategy, count]) => `<span class="summary-chip ${strategy}">${count} ${escapeHtml(getStrategyLabel(strategy))}</span>`)
      .join('');
  }
}

// -------------------------------------------------------------
// Canvas Pan & Zoom Navigation
// -------------------------------------------------------------
function setupCanvasNavigation() {
  viewport.addEventListener('mousedown', (e) => {
    if (e.target.closest('.shot-node') || e.target.closest('.canvas-controls') || e.target.closest('.anchor-sidebar')) {
      return;
    }
    isDragging = true;
    startX = e.clientX - panX;
    startY = e.clientY - panY;
    viewport.classList.add('is-dragging');
  });

  window.addEventListener('mousemove', (e) => {
    if (!isDragging) return;
    panX = e.clientX - startX;
    panY = e.clientY - startY;
    applyTransform();
  });

  window.addEventListener('mouseup', () => {
    if (isDragging) {
      isDragging = false;
      viewport.classList.remove('is-dragging');
    }
  });

  viewport.addEventListener('wheel', (e) => {
    e.preventDefault();
    const zoomFactor = e.deltaY < 0 ? 1.08 : 0.92;
    const newScale = Math.min(Math.max(0.2, scale * zoomFactor), 2.5);

    const rect = viewport.getBoundingClientRect();
    const mouseX = e.clientX - rect.left;
    const mouseY = e.clientY - rect.top;

    panX = mouseX - (mouseX - panX) * (newScale / scale);
    panY = mouseY - (mouseY - panY) * (newScale / scale);
    scale = newScale;

    applyTransform();
  }, { passive: false });

  document.getElementById('btn-zoom-in').addEventListener('click', () => {
    scale = Math.min(2.5, scale * 1.2);
    applyTransform();
  });

  document.getElementById('btn-zoom-out').addEventListener('click', () => {
    scale = Math.max(0.2, scale / 1.2);
    applyTransform();
  });

  document.getElementById('btn-zoom-fit').addEventListener('click', () => {
    panX = 60;
    panY = 60;
    scale = 0.65;
    applyTransform();
  });

  document.getElementById('btn-reset-view').addEventListener('click', () => {
    panX = 80;
    panY = 80;
    scale = 0.85;
    applyTransform();
  });
}

function applyTransform() {
  world.style.transform = `translate(${panX}px, ${panY}px) scale(${scale})`;
}

// -------------------------------------------------------------
// Render Connected Node Graph
// -------------------------------------------------------------
function renderCanvas() {
  if (!projectData || !projectData.shots) return;

  nodesLayer.innerHTML = '';
  connectionsLayer.innerHTML = '';

  const shots = projectData.shots;
  const colWidth = 580;       // 480px node width + 100px gap
  const rowHeight = 1460;     // Fits candidate preview and render controls without overlapping graph rows.
  const colsPerRow = 5;       // 5 nodes per row

  const visibleShots = shots.filter(shot => {
    if (currentFilter === 'pending') return shot.status !== 'completed';
    if (currentFilter === 'completed') return shot.status === 'completed';
    return true;
  });

  const nodePositions = [];

  visibleShots.forEach((shot, index) => {
    // Serpentine layout
    const row = Math.floor(index / colsPerRow);
    const colInRow = index % colsPerRow;
    const col = (row % 2 === 0) ? colInRow : (colsPerRow - 1 - colInRow);

    const x = col * colWidth + 80;
    const y = row * rowHeight + 80;

    nodePositions.push({
      id: shot.shot_id,
      x,
      y,
      width: 480,
      height: 1340,
      index,
      row,
      col,
      shot
    });

    const nodeEl = createNodeElement(shot, x, y, row, col, index, visibleShots.length);
    nodesLayer.appendChild(nodeEl);
  });

  // Render Master Output Node
  const finalIndex = visibleShots.length;
  const finalRow = Math.floor(finalIndex / colsPerRow);
  const finalColInRow = finalIndex % colsPerRow;
  const finalCol = (finalRow % 2 === 0) ? finalColInRow : (colsPerRow - 1 - finalColInRow);
  const finalX = finalCol * colWidth + 80;
  const finalY = finalRow * rowHeight + 80;

  const finalNode = createMasterOutputNode(projectData.final_video, finalX, finalY, finalRow, finalCol);
  nodesLayer.appendChild(finalNode);

  nodePositions.push({
    id: 'NODE_MASTER_FINAL',
    x: finalX,
    y: finalY,
    width: 520,
    height: 950,
    index: finalIndex,
    row: finalRow,
    col: finalCol
  });

  // Draw Bezier Curves immediately
  renderConnections(nodePositions);
}

function createNodeElement(shot, x, y, row, col, index, total) {
  const node = document.createElement('div');
  node.className = `shot-node ${shot.status}`;
  node.id = `node-${shot.shot_id}`;
  node.style.left = `${x}px`;
  node.style.top = `${y}px`;

  const isDone = (shot.status === 'completed');
  const isEvenRow = (row % 2 === 0);
  const isRowEnd = (col === 4 && isEvenRow) || (col === 0 && !isEvenRow && row > 0);

  node.innerHTML = `
    <!-- Glowing Connection Sockets -->
    <div class="node-port port-left ${shot.status}" title="Port Kết nối Trái"></div>
    <div class="node-port port-right ${shot.status}" title="Port Kết nối Phải"></div>
    ${isRowEnd ? `<div class="node-port port-bottom ${shot.status}" title="Port Chuyển Hàng Dưới"></div>` : ''}
    ${row > 0 ? `<div class="node-port port-top ${shot.status}" title="Port Nhận Dòng Trên"></div>` : ''}

    <div class="node-header">
      <div class="node-title-group">
        <span class="shot-id-badge">${shot.shot_id}</span>
        <span class="modality-badge ${shot.modality}">${getModalityLabel(shot.modality)}</span>
        <span class="strategy-badge ${shot.strategy}">${getStrategyLabel(shot.strategy)}</span>
        <span class="timecode-pill">${shot.start.toFixed(2)}s – ${shot.end.toFixed(2)}s (${shot.duration.toFixed(2)}s)</span>
      </div>
      <span class="status-badge ${shot.status}">
        ${isDone ? '✅ Hoàn thành' : '⏳ Chờ clip'}
      </span>
    </div>

    <div class="node-body">
      <!-- Voice Text -->
      <div class="voice-box">
        <div class="label">🎙️ Lời thoại Voice (Source of Truth):</div>
        <p>"${escapeHtml(shot.voice_text)}"</p>
      </div>

      <div class="execution-section">
        <div class="section-label-row">
          <span>⚙️ Execution Strategy</span>
          <span class="renderer-label">${escapeHtml(shot.execution.renderer)}</span>
        </div>
        <select class="execution-select" aria-label="Renderer cho ${shot.shot_id}" onchange="updateExecutionStrategy('${shot.shot_id}', this.value)">
          ${renderStrategyOptions(shot.strategy)}
        </select>
        ${shot.strategy === 'remotion_composition' ? `
          <select class="execution-select composition-select" aria-label="Composition mode cho ${shot.shot_id}" onchange="updateCompositionMode('${shot.shot_id}', this.value)">
            ${renderCompositionOptions(shot.execution.composition_mode)}
          </select>
        ` : ''}
        <div class="execution-details">
          <span><strong>Target</strong> ${shot.execution.target_duration.toFixed(3)}s</span>
          <span><strong>Source</strong> ${shot.execution.source_duration.toFixed(3)}s</span>
          <span><strong>Trim</strong> ${shot.execution.trim_out.toFixed(3)}s</span>
          <span><strong>Preset</strong> ${escapeHtml(shot.execution.motion_preset)}</span>
          <span class="execution-assets"><strong>Inputs</strong> ${escapeHtml((shot.execution.asset_requirements || []).join(', ') || 'none')}</span>
        </div>
        <p class="execution-reason">${escapeHtml(shot.execution.reason)}</p>
      </div>

      <!-- Flow Prompt -->
      ${shot.strategy === 'flow_video' ? `<div class="prompt-section">
        <div class="section-label-row">
          <span>✨ Prompt Google Flow (${shot.execution.source_duration.toFixed(0)}s):</span>
        </div>
        <textarea class="prompt-textarea" readonly id="prompt-${shot.shot_id}">${escapeHtml(shot.flow_prompt)}</textarea>
        <button class="copy-prompt-btn" onclick="copyFlowPrompt('${shot.shot_id}')">
          📋 Sao chép Prompt Google Flow
        </button>
      </div>` : ''}

      <!-- Reference Asset & Copy Image Section -->
      ${shouldShowRefImage(shot) ? `
        <div class="ref-image-section">
          <div class="section-label-row">
            <span>🖼️ Ảnh Reference liên quan:</span>
          </div>
          <div class="ref-image-card">
            <img src="${getRefImageUrl(shot)}" alt="Ref Image" class="ref-thumb-img" id="ref-img-${shot.shot_id}">
            <div class="ref-actions">
              <button class="copy-img-btn" onclick="copyImageToClipboard('${getRefImageUrl(shot)}', '${shot.shot_id}')">
                📋 Sao chép Ảnh Reference
              </button>
              <a href="${getRefImageUrl(shot)}" download="${shot.shot_id}_ref.jpg" class="download-img-link" title="Tải ảnh về máy">
                💾 Tải ảnh
              </a>
            </div>
          </div>
        </div>
      ` : ''}

      <!-- Metadata Chips -->
      <div class="meta-chips-grid">
        <div class="meta-chip">
          <span class="chip-title">📹 Camera Motion:</span>
          <span class="chip-value" title="${escapeHtml(shot.camera_motion)}">${escapeHtml(shot.camera_motion)}</span>
        </div>
        <div class="meta-chip">
          <span class="chip-title">🔄 Transition In/Out:</span>
          <span class="chip-value">${escapeHtml(shot.transition_in)} → ${escapeHtml(shot.transition_out)}</span>
        </div>
        <div class="meta-chip full-width">
          <span class="chip-title">📊 Fact-Checked HUD:</span>
          <span class="chip-value" style="color: var(--primary-cyan);" title="${escapeHtml(shot.hud_graphic)}">${escapeHtml(shot.hud_graphic)}</span>
        </div>
      </div>

      <!-- Video Dropzone / Player Area -->
      <div class="media-area" id="media-area-${shot.shot_id}">
        ${isDone && shot.clip_url ? `
          <div class="video-preview-wrapper dropzone-area-active" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event)" ondrop="handleDrop(event, '${shot.shot_id}')">
            <video src="${shot.clip_url}?t=${Date.now()}" controls preload="metadata"></video>
            <div class="last-frame-badge">✅ Clip OK (Kéo thả đè để thay thế)</div>
            <div class="replace-actions">
              <label class="replace-btn" title="Chọn file video khác để thay thế">
                🔄 Thay thế video mới
                <input type="file" accept="video/mp4,video/*" class="hidden-file-input" onchange="handleFileInput(event, '${shot.shot_id}')">
              </label>
            </div>
          </div>
        ` : `
          <div class="dropzone-area" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event)" ondrop="handleDrop(event, '${shot.shot_id}')">
            <div class="dropzone-icon">📥</div>
            <div class="dropzone-text">Kéo thả MP4 từ ${escapeHtml(shot.execution.renderer)} vào đây<br><small style="color: #cbd5e1;">(Tự động gán & trích xuất Last Frame)</small></div>
            <input type="file" accept="video/mp4,video/*" class="hidden-file-input" onchange="handleFileInput(event, '${shot.shot_id}')">
          </div>
        `}
      </div>

      ${shot.strategy === 'remotion_composition' ? `
        <div class="remotion-actions">
          <button class="render-remotion-btn" onclick="generateRemotionBasePlate('${shot.shot_id}')">${getRemotionAssetLabel(shot)}</button>
          ${shot.base_plate_url ? `<div class="candidate-label">${shot.execution.composition_mode === '2p5d_broll' ? '2.5D ASSETS READY' : 'BASE PLATE READY'}</div>` : ''}
          <button class="render-remotion-btn" onclick="renderRemotionShot('${shot.shot_id}')">▶ Render Remotion Candidate</button>
          ${shot.render_candidate_url ? `
            <div class="candidate-preview">
              <div class="candidate-label">REMOTION CANDIDATE</div>
              <video src="${shot.render_candidate_url}?t=${Date.now()}" controls preload="metadata"></video>
              <button class="promote-remotion-btn" onclick="promoteRemotionShot('${shot.shot_id}')">Promote to Timeline</button>
            </div>
          ` : ''}
        </div>
      ` : ''}
    </div>
  `;

  // Highlight wires on node hover
  node.addEventListener('mouseenter', () => highlightNodeWires(shot.shot_id));
  node.addEventListener('mouseleave', () => unhighlightNodeWires());

  return node;
}

function createMasterOutputNode(finalVideo, x, y, row, col) {
  const node = document.createElement('div');
  const hasVideo = finalVideo && finalVideo.exists;
  node.className = `shot-node master-node ${hasVideo ? 'completed' : 'pending'}`;
  node.id = 'node-master-final';
  node.style.left = `${x}px`;
  node.style.top = `${y}px`;

  const isVertical = hasVideo ? (finalVideo.aspect_ratio === 'vertical') : true;
  node.style.width = isVertical ? '480px' : '680px';

  node.innerHTML = `
    <!-- Master Input Socket -->
    <div class="node-port port-left ${hasVideo ? 'completed' : 'pending'} master-port" title="Master Input Port"></div>

    <div class="node-header master-header">
      <div class="node-title-group">
        <span class="shot-id-badge master-badge">🎬 FINAL MASTER MP4</span>
        <span class="modality-badge SPATIAL_SCALE">${isVertical ? '📱 Dọc (9:16 Shorts/Reels)' : '🖥️ Ngang (16:9 4K)'}</span>
      </div>
      <span class="status-badge ${hasVideo ? 'completed' : 'pending'}">
        ${hasVideo ? '🚀 Đã xuất bản' : '⏳ Chờ render'}
      </span>
    </div>

    <div class="node-body">
      ${hasVideo ? `
        <div class="master-video-wrapper ${isVertical ? 'vertical' : 'horizontal'}">
          <video src="${finalVideo.url}?t=${Date.now()}" controls preload="metadata" id="master-final-player"></video>
        </div>

        <div class="meta-chips-grid">
          <div class="meta-chip">
            <span class="chip-title">📐 Độ phân giải:</span>
            <span class="chip-value">${finalVideo.width} × ${finalVideo.height} (${finalVideo.aspect_ratio})</span>
          </div>
          <div class="meta-chip">
            <span class="chip-title">⏱️ Thời lượng & Dung lượng:</span>
            <span class="chip-value">${finalVideo.duration.toFixed(1)}s (${finalVideo.size_mb} MB)</span>
          </div>
        </div>

        <div class="master-actions">
          <a href="${finalVideo.url}" download="${finalVideo.filename}" class="action-btn primary" style="justify-content: center; width: 100%;">
            ⬇️ Tải xuống Master MP4 Hoàn Chỉnh
          </a>
          <button class="action-btn secondary" onclick="triggerReRenderFinal()" style="justify-content: center; width: 100%;">
            🔄 Render lại Master Video
          </button>
        </div>
      ` : `
        <div class="dropzone-area" style="min-height: 220px;">
          <div class="dropzone-icon" style="font-size: 36px;">🚀</div>
          <div class="dropzone-text">
            <strong>Khu vực Render Master Video</strong><br>
            <span style="color: var(--text-muted); font-size: 12px;">Khi bạn hoàn thành các shot, bấm nút <strong>Render Final MP4</strong> ở góc trên.<br>Video hoàn chỉnh sẽ tự động xuất hiện và phát trực tiếp tại đây!</span>
          </div>
          <button class="action-btn primary" onclick="triggerReRenderFinal()" style="margin-top: 10px;">
            🎬 Bắt đầu Render Master
          </button>
        </div>
      `}
    </div>
  `;

  return node;
}

window.triggerReRenderFinal = async function() {
  showToast('🚀 Đang render video hoàn chỉnh...');
  try {
    const res = await fetch('/api/render-final', { method: 'POST' });
    const result = await res.json();
    if (result.success) {
      showToast('🎉 Master MP4 đã render xong!');
      await fetchProjectData();
      renderCanvas();
    } else {
      alert(`Lỗi: ${result.error}`);
    }
  } catch (err) {
    alert(`Lỗi: ${err.message}`);
  }
};

// -------------------------------------------------------------
// Precise Serpentine Cable & Wire Renderer (Instant Calculation)
// -------------------------------------------------------------
function renderConnections(positions) {
  if (!positions || positions.length < 2) {
    connectionsLayer.innerHTML = '';
    return;
  }

  const svgDefs = `
    <defs>
      <!-- Glow Filters -->
      <filter id="neon-glow" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="4" result="blur" />
        <feMerge>
          <feMergeNode in="blur" />
          <feMergeNode in="SourceGraphic" />
        </feMerge>
      </filter>

      <!-- Gradients -->
      <linearGradient id="grad-completed" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#10b981" />
        <stop offset="100%" stop-color="#00f5d4" />
      </linearGradient>

      <linearGradient id="grad-pending" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#00f5d4" />
        <stop offset="100%" stop-color="#fbbf24" />
      </linearGradient>

      <linearGradient id="grad-master" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#00f5d4" />
        <stop offset="50%" stop-color="#fbbf24" />
        <stop offset="100%" stop-color="#ff7844" />
      </linearGradient>

      <!-- Arrow Markers -->
      <marker id="arrow-emerald" markerWidth="9" markerHeight="9" refX="6" refY="4.5" orient="auto-start-reverse">
        <path d="M 1 1.5 L 7 4.5 L 1 7.5 Z" fill="#10b981" />
      </marker>

      <marker id="arrow-cyan" markerWidth="9" markerHeight="9" refX="6" refY="4.5" orient="auto-start-reverse">
        <path d="M 1 1.5 L 7 4.5 L 1 7.5 Z" fill="#00f5d4" />
      </marker>

      <marker id="arrow-amber" markerWidth="9" markerHeight="9" refX="6" refY="4.5" orient="auto-start-reverse">
        <path d="M 1 1.5 L 7 4.5 L 1 7.5 Z" fill="#fbbf24" />
      </marker>

      <marker id="arrow-master" markerWidth="10" markerHeight="10" refX="7" refY="5" orient="auto-start-reverse">
        <path d="M 1 2 L 8 5 L 1 8 Z" fill="#ff7844" />
      </marker>
    </defs>
  `;

  let pathsHtml = '';
  const headerSocketOffsetY = 24;
  const nodeW = 480;

  for (let i = 0; i < positions.length - 1; i++) {
    const current = positions[i];
    const next = positions[i + 1];

    const isNextMaster = (next.id === 'NODE_MASTER_FINAL');
    const isNextSameRow = (next.row === current.row);
    const isEvenRow = (current.row % 2 === 0);

    let startX, startY, endX, endY, pathD, midX, midY;

    if (isNextSameRow) {
      if (isEvenRow) {
        // -------------------------------------------------------------
        // Case 1: Same row, Left to Right (0 -> 1 -> 2 -> 3 -> 4)
        // -------------------------------------------------------------
        startX = current.x + nodeW;
        startY = current.y + headerSocketOffsetY;
        endX = next.x;
        endY = next.y + headerSocketOffsetY;

        const dx = Math.max(60, (endX - startX) * 0.5);
        pathD = `M ${startX} ${startY} C ${startX + dx} ${startY}, ${endX - dx} ${endY}, ${endX} ${endY}`;
        midX = (startX + endX) / 2;
        midY = (startY + endY) / 2;
      } else {
        // -------------------------------------------------------------
        // Case 2: Same row, Right to Left (5 -> 6 -> 7 -> 8 -> 9)
        // -------------------------------------------------------------
        startX = current.x;
        startY = current.y + headerSocketOffsetY;
        endX = next.x + nodeW;
        endY = next.y + headerSocketOffsetY;

        const dx = Math.max(60, (startX - endX) * 0.5);
        pathD = `M ${startX} ${startY} C ${startX - dx} ${startY}, ${endX + dx} ${endY}, ${endX} ${endY}`;
        midX = (startX + endX) / 2;
        midY = (startY + endY) / 2;
      }
    } else {
      // -------------------------------------------------------------
      // Case 3: Row turnaround
      // -------------------------------------------------------------
      if (isEvenRow) {
        // Right-side turnaround (Row 0 -> Row 1 at right margin)
        startX = current.x + nodeW;
        startY = current.y + headerSocketOffsetY;
        endX = next.x + nodeW;
        endY = next.y + headerSocketOffsetY;

        const loopOffset = 110;
        pathD = `M ${startX} ${startY} C ${startX + loopOffset} ${startY}, ${endX + loopOffset} ${endY}, ${endX} ${endY}`;
        midX = Math.max(startX, endX) + loopOffset * 0.72;
        midY = (startY + endY) / 2;
      } else {
        // Left-side turnaround (Row 1 -> Row 2 at left margin)
        startX = current.x;
        startY = current.y + headerSocketOffsetY;
        endX = next.x;
        endY = next.y + headerSocketOffsetY;

        const loopOffset = 110;
        pathD = `M ${startX} ${startY} C ${startX - loopOffset} ${startY}, ${endX - loopOffset} ${endY}, ${endX} ${endY}`;
        midX = Math.min(startX, endX) - loopOffset * 0.72;
        midY = (startY + endY) / 2;
      }
    }

    // Determine status colors and markers
    const isCurrDone = (current.shot && current.shot.status === 'completed');
    const isNextDone = (next.shot && next.shot.status === 'completed') || (isNextMaster && projectData.final_video && projectData.final_video.exists);

    let glowColor, coreColor, pulseColor, markerUrl;
    if (isNextMaster) {
      glowColor = 'rgba(255, 120, 68, 0.28)';
      coreColor = 'url(#grad-master)';
      pulseColor = '#fbbf24';
      markerUrl = 'url(#arrow-master)';
    } else if (isCurrDone && isNextDone) {
      glowColor = 'rgba(16, 185, 129, 0.28)';
      coreColor = 'url(#grad-completed)';
      pulseColor = '#00f5d4';
      markerUrl = 'url(#arrow-emerald)';
    } else if (isCurrDone && !isNextDone) {
      glowColor = 'rgba(0, 245, 212, 0.28)';
      coreColor = 'url(#grad-pending)';
      pulseColor = '#fbbf24';
      markerUrl = 'url(#arrow-amber)';
    } else {
      glowColor = 'rgba(0, 245, 212, 0.12)';
      coreColor = 'rgba(0, 245, 212, 0.4)';
      pulseColor = '#00f5d4';
      markerUrl = 'url(#arrow-cyan)';
    }

    // Transition info badge text
    const transitionText = (current.shot && current.shot.transition_out) ? current.shot.transition_out : (isNextMaster ? 'FINAL 🎬' : 'CUT ⚡');
    const pillWidth = Math.min(140, Math.max(70, transitionText.length * 8 + 26));

    pathsHtml += `
      <g class="wire-group" id="wire-${current.id}-${next.id}" data-from="${current.id}" data-to="${next.id}" onclick="focusConnectedNodes('${current.id}', '${next.id}')">
        <!-- Wide Glowing Underlay -->
        <path class="wire-glow" d="${pathD}" stroke="${glowColor}" stroke-width="10" />
        
        <!-- Crisp Main Core Line -->
        <path class="wire-core" d="${pathD}" stroke="${coreColor}" stroke-width="3" />
        
        <!-- Flowing Animated Pulse Beam with Arrow -->
        <path class="wire-pulse" d="${pathD}" stroke="${pulseColor}" stroke-width="2.2" stroke-dasharray="8, 12" marker-end="${markerUrl}" />

        <!-- Midpoint HUD Transition Badge -->
        <g class="wire-hud-pill" transform="translate(${midX}, ${midY})">
          <rect class="wire-pill-bg" x="-${pillWidth / 2}" y="-11" width="${pillWidth}" height="22" rx="11" />
          <text class="wire-pill-text" x="0" y="3.5" text-anchor="middle">⚡ ${escapeHtml(transitionText)}</text>
        </g>
      </g>
    `;
  }

  connectionsLayer.innerHTML = svgDefs + pathsHtml;
}

window.focusConnectedNodes = function(fromId, toId) {
  const fromEl = document.getElementById(fromId === 'NODE_MASTER_FINAL' ? 'node-master-final' : `node-${fromId}`);
  const toEl = document.getElementById(toId === 'NODE_MASTER_FINAL' ? 'node-master-final' : `node-${toId}`);
  if (fromEl) {
    fromEl.classList.add('wire-focus');
    setTimeout(() => fromEl.classList.remove('wire-focus'), 1800);
  }
  if (toEl) {
    toEl.classList.add('wire-focus');
    setTimeout(() => toEl.classList.remove('wire-focus'), 1800);
  }
};

function highlightNodeWires(nodeId) {
  document.querySelectorAll(`.wire-group[data-from="${nodeId}"], .wire-group[data-to="${nodeId}"]`).forEach(wire => {
    wire.classList.add('active-highlight');
  });
}

function unhighlightNodeWires() {
  document.querySelectorAll('.wire-group.active-highlight').forEach(wire => {
    wire.classList.remove('active-highlight');
  });
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

// -------------------------------------------------------------
// Reference Image Routing & Smart Modality Labels
// -------------------------------------------------------------
function getModalityLabel(modality) {
  switch (modality) {
    case 'SPATIAL_SCALE': return '🌌 Không gian cực hạn';
    case 'CHARACTER_PERFORMANCE': return '🎭 Diễn xuất nhân vật';
    case 'BIO_MEDICAL_3D': return '🧬 Giải phẫu Y sinh 3D';
    case 'WILDLIFE_DOCUMENTARY': return '🦈 Cá mập hoang dã';
    case 'CARTOGRAPHIC_INFOGRAPHIC': return '📊 Bản đồ & Khoa học';
    default: return '🎬 Visual Action';
  }
}

function getStrategyLabel(strategy) {
  switch (strategy) {
    case 'flow_video': return 'Flow Video';
    case 'remotion_composition': return 'Remotion';
    default: return 'Unassigned';
  }
}

function renderStrategyOptions(selectedStrategy) {
  const strategies = [
    ['flow_video', 'Google Flow video'],
    ['remotion_composition', 'Remotion composition'],
  ];
  return strategies.map(([value, label]) => (
    `<option value="${value}"${value === selectedStrategy ? ' selected' : ''}>${label}</option>`
  )).join('');
}

function renderCompositionOptions(selectedMode) {
  const modes = [
    ['2p5d_broll', '2.5D B-roll'],
    ['infographic', 'Infographic / HUD'],
    ['still_motion', 'Still motion'],
  ];
  return modes.map(([value, label]) => (
    `<option value="${value}"${value === selectedMode ? ' selected' : ''}>${label}</option>`
  )).join('');
}

function getRemotionAssetLabel(shot) {
  return shot.execution.composition_mode === '2p5d_broll'
    ? '▣ Generate 2.5D Assets'
    : '▣ Generate Base Plate';
}

function shouldShowRefImage(shot) {
  return shot.anchor_type !== 'none';
}

function getRefImageUrl(shot) {
  if (shot.anchor_type === 'continuity_last_frame') {
    const num = parseInt(shot.shot_id.split('_')[1], 10);
    if (num > 1 && projectData && projectData.shots) {
      const prevShot = projectData.shots[num - 2];
      if (prevShot && prevShot.last_frame_url) {
        return prevShot.last_frame_url;
      }
    }
  }

  if (shot.anchor_type === 'shark') {
    return '/api/assets/oceanic_whitetip_shark_anchor.jpg';
  }

  // Default character anchor
  return '/api/assets/character_friend_anchor.jpg';
}

window.copyImageToClipboard = async function(imageUrl, shotId) {
  showToast(`⏳ Đang sao chép ảnh Reference của ${shotId}...`);
  try {
    const img = new Image();
    img.crossOrigin = 'anonymous';
    img.src = imageUrl;

    img.onload = async () => {
      const canvas = document.createElement('canvas');
      canvas.width = img.naturalWidth || img.width;
      canvas.height = img.naturalHeight || img.height;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0);

      canvas.toBlob(async (blob) => {
        if (!blob) {
          showToast('❌ Không thể chuyển đổi ảnh!');
          return;
        }
        try {
          await navigator.clipboard.write([
            new ClipboardItem({ 'image/png': blob })
          ]);
          showToast(`🖼️ Đã sao chép ảnh Reference của ${shotId} vào Clipboard! Bạn chỉ việc Ctrl + V sang Google Flow.`);
        } catch (err) {
          showToast(`🖼️ Đã mở liên kết ảnh! Bạn có thể lưu hoặc kéo ảnh vào Google Flow.`);
          window.open(imageUrl, '_blank');
        }
      }, 'image/png');
    };

    img.onerror = () => {
      showToast(`❌ Không thể tải ảnh: ${imageUrl}`);
    };
  } catch (err) {
    showToast(`❌ Lỗi: ${err.message}`);
  }
};

// -------------------------------------------------------------
// Interactive Actions & Copy Handlers
// -------------------------------------------------------------
window.copyFlowPrompt = function(shotId) {
  const textarea = document.getElementById(`prompt-${shotId}`);
  if (textarea) {
    navigator.clipboard.writeText(textarea.value).then(() => {
      showToast(`📋 Đã chép Prompt cho ${shotId}! Dán thẳng vào Google Flow nhé.`);
    });
  }
};

window.updateExecutionStrategy = async function(shotId, strategy) {
  showToast(`Đang chuyển ${shotId} sang ${getStrategyLabel(strategy)}...`);
  try {
    const res = await fetch('/api/execution-plan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        shot_id: shotId,
        strategy,
        composition_mode: strategy === 'remotion_composition' ? 'infographic' : null,
      })
    });
    if (!res.ok) {
      throw new Error(await res.text());
    }
    await fetchProjectData();
    renderCanvas();
    showToast(`${shotId} đã dùng ${getStrategyLabel(strategy)}.`);
  } catch (err) {
    showToast(`Không thể cập nhật ${shotId}: ${err.message}`);
    await fetchProjectData();
    renderCanvas();
  }
};

window.updateCompositionMode = async function(shotId, compositionMode) {
  showToast(`Đang đặt composition mode cho ${shotId}...`);
  try {
    const res = await fetch('/api/execution-plan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        shot_id: shotId,
        strategy: 'remotion_composition',
        composition_mode: compositionMode,
      })
    });
    if (!res.ok) {
      throw new Error(await res.text());
    }
    await fetchProjectData();
    renderCanvas();
    showToast(`${shotId} đã dùng ${compositionMode}.`);
  } catch (err) {
    showToast(`Không thể cập nhật ${shotId}: ${err.message}`);
  }
};

window.renderRemotionShot = async function(shotId) {
  showToast(`Đang render Remotion candidate cho ${shotId}...`);
  try {
    const res = await fetch('/api/render-remotion', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({shot_id: shotId})
    });
    const result = await res.json();
    if (!res.ok || !result.success) {
      throw new Error(result.error || 'Remotion render failed');
    }
    await fetchProjectData();
    renderCanvas();
    showToast(`${shotId} candidate đã render (${result.duration.toFixed(3)}s).`);
  } catch (err) {
    showToast(`Render ${shotId} thất bại: ${err.message}`);
  }
};

window.generateRemotionBasePlate = async function(shotId) {
  const shot = projectData?.shots?.find(item => item.shot_id === shotId);
  const isBroll = shot?.execution?.composition_mode === '2p5d_broll';
  showToast(isBroll ? `Đang tạo environment plate và character cutout cho ${shotId}...` : `Đang tạo base plate qua OpenRouter cho ${shotId}...`);
  try {
    const res = await fetch('/api/generate-remotion-asset', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({shot_id: shotId})
    });
    const result = await res.json();
    if (!res.ok || !result.success) {
      throw new Error(result.error || 'Base plate generation failed');
    }
    await fetchProjectData();
    renderCanvas();
    showToast(isBroll ? `${shotId} 2.5D assets đã sẵn sàng. Render candidate để xem parallax.` : `${shotId} base plate đã sẵn sàng. Render candidate để xem animation.`);
  } catch (err) {
    showToast(`Tạo base plate ${shotId} thất bại: ${err.message}`);
  }
};

window.promoteRemotionShot = async function(shotId) {
  if (!window.confirm(`Dùng Remotion candidate cho ${shotId}? Clip hiện có sẽ được sao lưu.`)) return;
  try {
    const res = await fetch('/api/promote-remotion', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({shot_id: shotId})
    });
    const result = await res.json();
    if (!res.ok || !result.success) {
      throw new Error(result.error || 'Promote failed');
    }
    await fetchProjectData();
    renderCanvas();
    showToast(`${shotId} đã vào timeline; clip trước được sao lưu.`);
  } catch (err) {
    showToast(`Không thể promote ${shotId}: ${err.message}`);
  }
};

function showToast(msg) {
  const toast = document.getElementById('toast-notification');
  if (!toast) return;
  toast.textContent = msg;
  toast.classList.add('show');
  setTimeout(() => {
    toast.classList.remove('show');
  }, 2800);
}

// -------------------------------------------------------------
// Video Upload & Auto-Rename Dropzone Handlers
// -------------------------------------------------------------
window.handleDragOver = function(e) {
  e.preventDefault();
  e.currentTarget.classList.add('drag-over');
};

window.handleDragLeave = function(e) {
  e.preventDefault();
  e.currentTarget.classList.remove('drag-over');
};

window.handleDrop = function(e, shotId) {
  e.preventDefault();
  e.currentTarget.classList.remove('drag-over');
  if (e.dataTransfer.files.length > 0) {
    uploadVideoFile(e.dataTransfer.files[0], shotId);
  }
};

window.handleFileInput = function(e, shotId) {
  if (e.target.files.length > 0) {
    uploadVideoFile(e.target.files[0], shotId);
  }
};

async function uploadVideoFile(file, shotId) {
  showToast(`⏳ Đang tải lên & trích xuất khung hình cuối cho ${shotId}...`);
  try {
    const res = await fetch(`/api/upload?shot_id=${shotId}`, {
      method: 'POST',
      body: file
    });
    const result = await res.json();
    if (result.success) {
      showToast(`🎉 ${shotId} đã tải lên thành công & sẵn sàng!`);
      await fetchProjectData();
      renderCanvas();
    }
  } catch (err) {
    alert(`Lỗi upload: ${err.message}`);
  }
}

// -------------------------------------------------------------
// UI Filters & Event Listeners
// -------------------------------------------------------------
function setupUIEventListeners() {
  document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      e.target.classList.add('active');
      currentFilter = e.target.dataset.filter;
      renderCanvas();
    });
  });

  // Toggle Anchor Sidebar
  const toggleBtn = document.getElementById('toggle-anchor-btn');
  const sidebar = document.getElementById('anchor-sidebar');
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('collapsed');
      toggleBtn.textContent = sidebar.classList.contains('collapsed') ? '▶' : '◀';
    });
  }

  // Final Render Trigger
  const renderBtn = document.getElementById('btn-render-final');
  if (renderBtn) {
    renderBtn.addEventListener('click', async () => {
      if (!projectData || projectData.completed_shots === 0) {
        alert('Chưa có shot nào hoàn thành để xuất video!');
        return;
      }
      showToast('🚀 Đang render video hoàn chỉnh từ các clips đã có...');
      try {
        const res = await fetch('/api/render-final', { method: 'POST' });
        const result = await res.json();
        if (result.success) {
          alert(`🎉 Render xuất bản thành công: ${result.output_path} (${result.total_clips} clips)`);
          await fetchProjectData();
          renderCanvas();
        } else {
          alert(`Lỗi render: ${result.error}`);
        }
      } catch (err) {
        alert(`Lỗi: ${err.message}`);
      }
    });
  }

  // Play Sequence Modal
  const modal = document.getElementById('sequence-modal');
  const closeModal = document.getElementById('close-sequence-modal');
  const seqVideo = document.getElementById('sequence-video');
  const playSeqBtn = document.getElementById('btn-play-sequence');

  if (playSeqBtn && modal && seqVideo) {
    playSeqBtn.addEventListener('click', () => {
      const doneShots = (projectData?.shots || []).filter(s => s.status === 'completed' && s.clip_url);
      if (doneShots.length === 0) {
        alert('Chưa có clip nào hoàn thành để phát thử!');
        return;
      }
      modal.classList.add('open');
      seqVideo.src = doneShots[0].clip_url;
      seqVideo.play();
    });
  }

  if (closeModal && modal && seqVideo) {
    closeModal.addEventListener('click', () => {
      modal.classList.remove('open');
      seqVideo.pause();
    });
  }
}
