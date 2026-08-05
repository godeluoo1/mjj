// VpsRelay Client Application Engine
document.addEventListener('DOMContentLoaded', () => {

  // Global State
  const state = {
    currentStep: 1,
    taskId: 'tk_' + Math.random().toString(36).substring(2, 9),
    ephemeralKey: 'ed25519_tmp_' + Math.random().toString(36).substring(2, 10),
    isConnected: false,
    line: 'p2p',
    progress: 0,
    intervalId: null
  };

  // DOM Elements
  const stepBtn1 = document.getElementById('step-btn-1');
  const stepBtn2 = document.getElementById('step-btn-2');
  const stepBtn3 = document.getElementById('step-btn-3');

  const stepContent1 = document.getElementById('step-content-1');
  const stepContent2 = document.getElementById('step-content-2');
  const stepContent3 = document.getElementById('step-content-3');

  const btnToStep2 = document.getElementById('btn-to-step2');
  const btnBackStep1 = document.getElementById('btn-back-step1');
  const btnStartMigration = document.getElementById('btn-start-migration');
  const btnResetTask = document.getElementById('btn-reset-task');

  const lineP2P = document.getElementById('line-p2p');
  const lineRelay = document.getElementById('line-relay');

  const cmdSrcText = document.getElementById('cmd-src-text');
  const cmdDstText = document.getElementById('cmd-dst-text');

  const copySrcCmd = document.getElementById('copy-src-cmd');
  const copyDstCmd = document.getElementById('copy-dst-cmd');

  const statusPulseDot = document.getElementById('status-pulse-dot');
  const statusTextTitle = document.getElementById('status-text-title');
  const statusTextDesc = document.getElementById('status-text-desc');

  const terminalLogBox = document.getElementById('terminal-log-box');
  const progressBarInner = document.getElementById('progress-bar-inner');
  const progressPercentLabel = document.getElementById('progress-percent-label');
  const progressStatusLabel = document.getElementById('progress-status-label');
  const transferSpeed = document.getElementById('transfer-speed');
  const securityAuditCard = document.getElementById('security-audit-card');

  // Core Step Switcher
  function goToStep(stepNum) {
    console.log('[STEP SWITCH] Switching to Step', stepNum);
    state.currentStep = stepNum;

    // Toggle Panel Visibility
    if (stepContent1) stepContent1.classList.toggle('hidden', stepNum !== 1);
    if (stepContent2) stepContent2.classList.toggle('hidden', stepNum !== 2);
    if (stepContent3) stepContent3.classList.toggle('hidden', stepNum !== 3);

    // Toggle Button Active Styles
    if (stepBtn1) stepBtn1.classList.toggle('active', stepNum === 1);
    if (stepBtn2) stepBtn2.classList.toggle('active', stepNum === 2);
    if (stepBtn3) stepBtn3.classList.toggle('active', stepNum === 3);

    if (stepNum === 2) {
      updateCommands();
      startRealHeartbeatCheck();
    }
  }

  // Update Commands
  function updateCommands() {
    const srcIpInput = document.getElementById('src-ip');
    const dstIpInput = document.getElementById('dst-ip');

    const srcIp = (srcIpInput && srcIpInput.value) ? srcIpInput.value : '154.21.32.108';
    const dstIp = (dstIpInput && dstIpInput.value) ? dstIpInput.value : '89.116.24.55';

    const netTypeRadio = document.querySelector('input[name="src-net-type"]:checked');
    const netType = netTypeRadio ? netTypeRadio.value : 'public';

    const labelSrcTitle = document.getElementById('lbl-cmd-src-title');
    const labelDstTitle = document.getElementById('lbl-cmd-dst-title');
    const keyId = state.ephemeralKey;

    const scopeRadio = document.querySelector('input[name="migration-scope"]:checked');
    const scopeMode = scopeRadio ? scopeRadio.value : 'full';
    const scopeFlag = (scopeMode === 'full') ? '--scope=full --exclude=docker-images' : '--scope=granular';

    const baseUrl = window.location.origin || `http://${window.location.host}`;

    if (netType === 'cf-tunnel') {
      if (labelSrcTitle) labelSrcTitle.innerText = `[1] 源 VPS / 家里云 NAS 终端执行命令 (无公网 IP · 发起穿透推送)`;
      if (labelDstTitle) labelDstTitle.innerText = `[2] 目标 VPS 终端执行命令 (${dstIp} · 开启接收通道)`;
      if (cmdSrcText) cmdSrcText.innerText = `curl -fsSL ${baseUrl}/init.sh | bash -s -- --task=${state.taskId} --role=source --mode=cf-tunnel --target=${dstIp} ${scopeFlag} --key=${keyId}`;
      if (cmdDstText) cmdDstText.innerText = `curl -fsSL ${baseUrl}/init.sh | bash -s -- --task=${state.taskId} --role=target --mode=cf-tunnel ${scopeFlag} --key=${keyId}`;
    } else {
      if (labelSrcTitle) labelSrcTitle.innerText = `[1] 源 VPS 终端执行命令 (${srcIp} · 待迁出端)`;
      if (labelDstTitle) labelDstTitle.innerText = `[2] 目标 VPS 终端执行命令 (${dstIp} · 新搬入端)`;
      if (cmdSrcText) cmdSrcText.innerText = `curl -fsSL ${baseUrl}/init.sh | bash -s -- --task=${state.taskId} --role=source --target=${dstIp} ${scopeFlag} --key=${keyId}`;
      if (cmdDstText) cmdDstText.innerText = `curl -fsSL ${baseUrl}/init.sh | bash -s -- --task=${state.taskId} --role=target --source=${srcIp} ${scopeFlag} --key=${keyId}`;
    }
  }

  // Migration Scope Radio Switch Event
  const scopeRadios = document.querySelectorAll('input[name="migration-scope"]');
  scopeRadios.forEach(radio => {
    radio.addEventListener('change', () => {
      updateCommands();
    });
  });

  // Network Type Listener
  document.querySelectorAll('input[name="src-net-type"]').forEach(radio => {
    radio.addEventListener('change', (e) => {
      const mode = e.target.value;
      const lblSrcIp = document.getElementById('lbl-src-ip');
      const inputSrcIp = document.getElementById('src-ip');
      const inputSrcPort = document.getElementById('src-port');
      const inputSrcUser = document.getElementById('src-user');

      if (mode === 'cf-tunnel') {
        if (lblSrcIp) lblSrcIp.innerText = '⚡ CF Tunnel 模式: 无需填写任何参数 (下一步命令在 NAS 终端粘贴后自动绑定)';
        if (inputSrcIp) {
          inputSrcIp.value = '无需填写公网 IP (系统自动建立内网穿透通道)';
          inputSrcIp.disabled = true;
          inputSrcIp.classList.add('opacity-40', 'cursor-not-allowed');
        }
        if (inputSrcPort) {
          inputSrcPort.value = '22';
          inputSrcPort.disabled = true;
          inputSrcPort.classList.add('opacity-40', 'cursor-not-allowed');
        }
        if (inputSrcUser) {
          inputSrcUser.value = 'root (自动)';
          inputSrcUser.disabled = true;
          inputSrcUser.classList.add('opacity-40', 'cursor-not-allowed');
        }
      } else if (mode === 'nat') {
        if (lblSrcIp) lblSrcIp.innerText = 'NAT 小鸡共享公网 IP';
        if (inputSrcIp) {
          inputSrcIp.value = '154.21.32.108';
          inputSrcIp.disabled = false;
          inputSrcIp.classList.remove('opacity-40', 'cursor-not-allowed');
        }
        if (inputSrcPort) {
          inputSrcPort.value = '10022';
          inputSrcPort.disabled = false;
          inputSrcPort.classList.remove('opacity-40', 'cursor-not-allowed');
        }
        if (inputSrcUser) {
          inputSrcUser.value = 'root';
          inputSrcUser.disabled = false;
          inputSrcUser.classList.remove('opacity-40', 'cursor-not-allowed');
        }
      } else {
        if (lblSrcIp) lblSrcIp.innerText = '源 VPS 公网 IP / 域名';
        if (inputSrcIp) {
          inputSrcIp.value = '154.21.32.108';
          inputSrcIp.disabled = false;
          inputSrcIp.classList.remove('opacity-40', 'cursor-not-allowed');
        }
        if (inputSrcPort) {
          inputSrcPort.value = '22';
          inputSrcPort.disabled = false;
          inputSrcPort.classList.remove('opacity-40', 'cursor-not-allowed');
        }
        if (inputSrcUser) {
          inputSrcUser.value = 'root';
          inputSrcUser.disabled = false;
          inputSrcUser.classList.remove('opacity-40', 'cursor-not-allowed');
        }
      }
    });
  });

  // Render Auto-Discovered Containers from Backend Scan
  function renderDiscoveredContainers(containers) {
    const grid = document.getElementById('docker-container-grid');
    const badge = document.getElementById('scan-status-badge');
    if (!grid || !containers || containers.length === 0) return;

    if (badge) badge.innerText = `🟢 物理已精准扫描到 ${containers.length} 个容器`;

    grid.innerHTML = containers.map(item => `
      <label class="flex items-center p-3 rounded-xl bg-slate-900/90 border border-slate-800 cursor-pointer hover:border-purple-500/50 transition-all">
        <input type="checkbox" checked class="rounded bg-slate-800 border-slate-700 text-purple-500 focus:ring-0">
        <div class="ml-3">
          <span class="text-xs font-bold text-slate-200 block">${item.name}</span>
          <span class="text-[10px] text-slate-400 font-mono">Volume ${item.volume} (${item.desc || '已就绪'})</span>
        </div>
      </label>
    `).join('');
  }

  // Heartbeat Check & Auto-Discovery Receiver
  let heartbeatTimer = null;
  function startRealHeartbeatCheck() {
    if (heartbeatTimer) clearInterval(heartbeatTimer);

    heartbeatTimer = setInterval(() => {
      fetch(`/api/status?task=${state.taskId}`)
        .then(res => res.json())
        .then(data => {
          if (data.containers && data.containers.length > 0) {
            renderDiscoveredContainers(data.containers);
          }

          if (data.sourceConnected || data.targetConnected) {
            if (statusTextTitle) statusTextTitle.innerText = `已检测到节点信号 (源机:${data.sourceConnected ? '✅' : '⏳'} 目标机:${data.targetConnected ? '✅' : '⏳'})`;
          }

          if (data.connected) {
            clearInterval(heartbeatTimer);
            if (statusPulseDot) statusPulseDot.className = 'w-3 h-3 rounded-full bg-emerald-400';
            if (statusTextTitle) {
              statusTextTitle.innerText = '两端真实 VPS 免密管道已成功握手！';
              statusTextTitle.className = 'text-xs font-bold text-emerald-400 block';
            }
            if (statusTextDesc) statusTextDesc.innerText = '零信任临时 Ed25519 密钥校验一致，可以随时启动数据搬迁';
            
            const connPill = document.getElementById('connection-status-pill');
            if (connPill) {
              connPill.className = 'flex items-center space-x-2 px-3.5 py-1.5 rounded-lg bg-emerald-500/20 border border-emerald-500/40 text-xs font-mono text-emerald-400';
              connPill.innerHTML = '<span>✅ 真实心跳连通成功</span>';
            }

            if (btnStartMigration) {
              btnStartMigration.disabled = false;
              btnStartMigration.className = 'px-8 py-3.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs shadow-lg shadow-blue-600/30 transition-all cursor-pointer flex items-center gap-2';
            }
          }
        })
        .catch(err => console.log('Heartbeat error:', err));
    }, 2000);
  }

  // Click Event Attachments
  if (stepBtn1) stepBtn1.addEventListener('click', () => goToStep(1));
  if (stepBtn2) stepBtn2.addEventListener('click', () => goToStep(2));
  if (stepBtn3) stepBtn3.addEventListener('click', () => goToStep(3));

  if (btnToStep2) btnToStep2.addEventListener('click', () => goToStep(2));
  if (btnBackStep1) btnBackStep1.addEventListener('click', () => goToStep(1));

  // Line Switches
  if (lineP2P) {
    lineP2P.addEventListener('click', () => {
      state.line = 'p2p';
      lineP2P.classList.add('active');
      if (lineRelay) lineRelay.classList.remove('active');
    });
  }

  if (lineRelay) {
    lineRelay.addEventListener('click', () => {
      state.line = 'relay';
      lineRelay.classList.add('active');
      if (lineP2P) lineP2P.classList.remove('active');
    });
  }

  // Universal Clipboard Copy with Fallback for non-HTTPS contexts
  function copyToClipboard(text, btnElement) {
    const originalText = btnElement ? btnElement.innerText : '复制指令';
    
    function showSuccess() {
      if (btnElement) {
        btnElement.innerText = '✅ 已复制！';
        btnElement.classList.add('bg-emerald-600', 'text-white');
        setTimeout(() => {
          btnElement.innerText = originalText;
          btnElement.classList.remove('bg-emerald-600', 'text-white');
        }, 1500);
      }
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(showSuccess).catch(() => fallbackCopy(text));
    } else {
      fallbackCopy(text);
    }

    function fallbackCopy(str) {
      const textarea = document.createElement('textarea');
      textarea.value = str;
      textarea.style.position = 'fixed';
      textarea.style.left = '-9999px';
      document.body.appendChild(textarea);
      textarea.select();
      try {
        document.execCommand('copy');
        showSuccess();
      } catch (err) {
        alert('复制失败，请手动选择复制');
      }
      document.body.removeChild(textarea);
    }
  }

  // Copy Buttons Event Delegation
  const copySrcBtn = document.getElementById('copy-src-cmd');
  const copyDstBtn = document.getElementById('copy-dst-cmd');

  if (copySrcBtn) {
    copySrcBtn.addEventListener('click', () => {
      const text = cmdSrcText ? cmdSrcText.innerText : '';
      copyToClipboard(text, copySrcBtn);
    });
  }

  if (copyDstBtn) {
    copyDstBtn.addEventListener('click', () => {
      const text = cmdDstText ? cmdDstText.innerText : '';
      copyToClipboard(text, copyDstBtn);
    });
  }

  // Start Migration Button
  if (btnStartMigration) {
    btnStartMigration.addEventListener('click', () => {
      goToStep(3);
      runMigrationPipeline();
    });
  }

  // Pipeline Simulation
  function appendLog(message, type = 'normal') {
    if (!terminalLogBox) return;
    const now = new Date().toTimeString().split(' ')[0];
    const line = document.createElement('div');
    if (type === 'success') line.className = 'text-emerald-400';
    else if (type === 'info') line.className = 'text-cyan-400';
    else if (type === 'warn') line.className = 'text-amber-400';
    else line.className = 'text-slate-400';
    line.innerText = `[${now}] ${message}`;
    terminalLogBox.appendChild(line);
    terminalLogBox.scrollTop = terminalLogBox.scrollHeight;
  }

  // Real WebSocket Realtime Log Pipeline Receiver
  function runMigrationPipeline() {
    state.progress = 0;
    if (securityAuditCard) securityAuditCard.classList.add('hidden');
    if (terminalLogBox) terminalLogBox.innerHTML = '';

    const srcIpInput = document.getElementById('src-ip');
    const dstIpInput = document.getElementById('dst-ip');
    const netTypeRadio = document.querySelector('input[name="src-net-type"]:checked');
    const netType = netTypeRadio ? netTypeRadio.value : 'public';

    const srcIp = (netType === 'cf-tunnel') ? 'CF Tunnel 穿透节点' : ((srcIpInput && srcIpInput.value) ? srcIpInput.value : '154.21.32.108');
    const dstIp = (dstIpInput && dstIpInput.value) ? dstIpInput.value : '89.116.24.55';

    const topoSubtitle = document.getElementById('topo-subtitle');
    if (topoSubtitle) {
      topoSubtitle.innerText = `${srcIp} (源机) ➔ ${dstIp} (目标机)`;
    }

    // Establish Real WebSocket Connection to Node Backend
    const wsProtocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${wsProtocol}//${location.host}/ws`;
    
    appendLog(`[WEBSOCKET] 正在连接后端真实流式日志推送服务 (${wsUrl})...`, 'info');
    const ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      appendLog(`[WEBSOCKET] 真实长连接通道建立成功，等待服务器发送流式对刷报文...`, 'success');
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.log) appendLog(data.log, data.type || 'normal');
        if (data.speed && transferSpeed) transferSpeed.innerText = data.speed;
        if (data.percent !== undefined) {
          state.progress = data.percent;
          if (progressBarInner) progressBarInner.style.width = `${data.percent}%`;
          if (progressPercentLabel) progressPercentLabel.innerText = `${data.percent}%`;
          if (progressStatusLabel) progressStatusLabel.innerText = data.log || '传输中...';
        }

        if (data.percent === 100) {
          if (transferSpeed) transferSpeed.innerText = '0.0 KB/s (传输完成)';
          if (progressStatusLabel) progressStatusLabel.innerText = '全流程真实迁移与安全销毁已圆满完成！';
          if (securityAuditCard) securityAuditCard.classList.remove('hidden');
          ws.close();
        }
      } catch (e) {
        console.error('WS parse error:', e);
      }
    };

    ws.onerror = (err) => {
      appendLog(`[WEBSOCKET ERROR] 无法连接真实推送服务`, 'warn');
    };
  }

  // Reset Task Button
  if (btnResetTask) {
    btnResetTask.addEventListener('click', () => {
      state.taskId = 'tk_' + Math.random().toString(36).substring(2, 9);
      state.ephemeralKey = 'ed25519_tmp_' + Math.random().toString(36).substring(2, 10);
      goToStep(1);
    });
  }

});
