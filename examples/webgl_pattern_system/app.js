const elements = {
  caseList: document.getElementById("caseList"),
  customForm: document.getElementById("customForm"),
  nameInput: document.getElementById("nameInput"),
  dayInput: document.getElementById("dayInput"),
  monthInput: document.getElementById("monthInput"),
  yearInput: document.getElementById("yearInput"),
  subjectLine: document.getElementById("subjectLine"),
  patternLabel: document.getElementById("patternLabel"),
  harmonyLine: document.getElementById("harmonyLine"),
  harmonySeal: document.getElementById("harmonySeal"),
  resonanceValue: document.getElementById("resonanceValue"),
  structureValue: document.getElementById("structureValue"),
  livingValue: document.getElementById("livingValue"),
  momentumValue: document.getElementById("momentumValue"),
  harmonyGroupValue: document.getElementById("harmonyGroupValue"),
  dominantNodesDetail: document.getElementById("dominantNodesDetail"),
  generatedAt: document.getElementById("generatedAt"),
  circleModel: document.getElementById("circleModel"),
  dominantNodes: document.getElementById("dominantNodes"),
  patternState: document.getElementById("patternState"),
  themeTitle: document.getElementById("themeTitle"),
  appBy: document.getElementById("appBy"),
  modeBadge: document.getElementById("modeBadge"),
  triadBadge: document.getElementById("triadBadge"),
  modeTabs: Array.from(document.querySelectorAll("[data-mode-tab]")),
  coreNumberCards: document.getElementById("coreNumberCards"),
  recommendations: document.getElementById("recommendations"),
  cycleBar: document.getElementById("cycleBar"),
  ninePointCircle: document.getElementById("ninePointCircle"),
  pdfDownloadButton: document.getElementById("pdfDownloadButton"),
  gifDownloadButton: document.getElementById("gifDownloadButton"),
  gifProgress: document.getElementById("gifProgress"),
  gifProgressStage: document.getElementById("gifProgressStage"),
  gifProgressPercent: document.getElementById("gifProgressPercent"),
  gifProgressFill: document.getElementById("gifProgressFill"),
  gifProgressDetail: document.getElementById("gifProgressDetail"),
  gifQualitySelect: document.getElementById("gifQualitySelect"),
  gifQualityHint: document.getElementById("gifQualityHint"),
  fpsValue: document.getElementById("fpsValue"),
  resolutionValue: document.getElementById("resolutionValue"),
  seedValue: document.getElementById("seedValue"),
  exportStatusValue: document.getElementById("exportStatusValue"),
  serverStatusValue: document.getElementById("serverStatusValue"),
  bookPdfFloatingButton: document.getElementById("bookPdfFloatingButton"),
  canvas: document.getElementById("patternCanvas"),
};

const state = {
  cases: [],
  theme: null,
  activeCaseId: null,
  activeAnalysis: null,
  uiMode: "field",
  exportStatus: "Idle",
  serverStatus: "Checking...",
};

const GIF_BUTTON_READY_TEXT = "Capture Canvas GIF";
const GIF_BUTTON_WORKING_TEXT = "Capturing Canvas GIF...";
const GIF_CAPTURE_ENDPOINT = "/api/visualization-gif-capture";
const GIF_FALLBACK_ENDPOINT = "/api/visualization-gif";
const GIF_QUALITY_DEFAULT = "balanced";
const GIF_QUALITY_PRESETS = {
  fast: {
    id: "fast",
    label: "Fast",
    frameCount: 14,
    frameDelayMs: 54,
    maxWidth: 480,
    durationMs: 100,
    jpegQuality: 0.72,
    hint: "Fast: smallest upload and quickest export.",
  },
  balanced: {
    id: "balanced",
    label: "Balanced",
    frameCount: 20,
    frameDelayMs: 56,
    maxWidth: 640,
    durationMs: 90,
    jpegQuality: 0.82,
    hint: "Balanced: medium upload size and render time.",
  },
  high: {
    id: "high",
    label: "High",
    frameCount: 30,
    frameDelayMs: 58,
    maxWidth: 840,
    durationMs: 80,
    jpegQuality: 0.9,
    hint: "High: smoother output with larger upload size.",
  },
};

const MODE_LABELS = {
  field: "FIELD",
  circle: "CIRCLE",
  timeline: "TIMELINE",
  artifacts: "ARTIFACTS",
};

class PatternRenderer {
  constructor(canvas) {
    this.canvas = canvas;
    this.gl = canvas.getContext("webgl", {
      alpha: false,
      antialias: true,
      depth: false,
      stencil: false,
    });

    if (!this.gl) {
      throw new Error("WebGL is unavailable in this browser.");
    }

    this.currentSeed = new Float32Array([0.18, 0.33, 0.36, 0.22, 0.28, 0.4, 0.45, 0.6]);
    this.targetSeed = new Float32Array(this.currentSeed);
    this.energy = 0.6;
    this.startTime = performance.now();
    this.frameCounter = 0;
    this.lastFpsSampleTime = performance.now();
    this.fps = 0;

    this.program = this.#createProgram();
    this.locations = {
      aPosition: this.gl.getAttribLocation(this.program, "aPosition"),
      uResolution: this.gl.getUniformLocation(this.program, "uResolution"),
      uTime: this.gl.getUniformLocation(this.program, "uTime"),
      uPatternA: this.gl.getUniformLocation(this.program, "uPatternA"),
      uPatternB: this.gl.getUniformLocation(this.program, "uPatternB"),
      uEnergy: this.gl.getUniformLocation(this.program, "uEnergy"),
    };

    this.buffer = this.gl.createBuffer();
    this.gl.bindBuffer(this.gl.ARRAY_BUFFER, this.buffer);
    this.gl.bufferData(
      this.gl.ARRAY_BUFFER,
      new Float32Array([
        -1, -1,
         1, -1,
        -1, 1,
         1, 1,
      ]),
      this.gl.STATIC_DRAW
    );

    window.addEventListener("resize", () => this.resize());
    this.resize();
    this.#renderLoop();
  }

  setPattern(seed, resonanceValue, momentumValue) {
    if (!Array.isArray(seed) || seed.length < 8) {
      return;
    }
    this.targetSeed = new Float32Array(seed.slice(0, 8));
    const resonanceEnergy = Math.max(0.06, Math.min(1, Number(resonanceValue || 0) / 100));
    const momentumEnergy = Math.max(0.04, Math.min(1, Number(momentumValue || 0) / 100));
    this.energy = Math.max(0.08, Math.min(1, resonanceEnergy * 0.72 + momentumEnergy * 0.28));
  }

  resize() {
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    const width = Math.floor(this.canvas.clientWidth * ratio);
    const height = Math.floor(this.canvas.clientHeight * ratio);
    if (this.canvas.width === width && this.canvas.height === height) {
      return;
    }
    this.canvas.width = width;
    this.canvas.height = height;
    this.gl.viewport(0, 0, width, height);
  }

  getFps() {
    return this.fps;
  }

  getResolution() {
    return `${this.canvas.width}x${this.canvas.height}`;
  }

  #createShader(type, source) {
    const shader = this.gl.createShader(type);
    this.gl.shaderSource(shader, source);
    this.gl.compileShader(shader);
    const ok = this.gl.getShaderParameter(shader, this.gl.COMPILE_STATUS);
    if (!ok) {
      const message = this.gl.getShaderInfoLog(shader);
      this.gl.deleteShader(shader);
      throw new Error(`Shader compile failure: ${message}`);
    }
    return shader;
  }

  #createProgram() {
    const vertexSource = `
      attribute vec2 aPosition;
      void main() {
        gl_Position = vec4(aPosition, 0.0, 1.0);
      }
    `;

    const fragmentSource = `
      precision highp float;

      uniform vec2 uResolution;
      uniform float uTime;
      uniform vec4 uPatternA;
      uniform vec4 uPatternB;
      uniform float uEnergy;

      mat2 rotate2d(float angle) {
        float s = sin(angle);
        float c = cos(angle);
        return mat2(c, -s, s, c);
      }

      float field(vec2 p) {
        float t = uTime * (0.18 + uPatternA.x * 0.35);
        float outVal = 0.0;
        vec2 q = p * (1.4 + uPatternA.y * 3.2);
        for (int i = 0; i < 5; i++) {
          float fi = float(i);
          q = rotate2d(0.53 + fi * 0.27 + uPatternB.z * 1.4) * q;
          q += vec2(sin(q.y * 1.6 + t + fi), cos(q.x * 1.8 - t + fi)) * (0.21 + 0.11 * uPatternA.z);
          outVal += sin(q.x * (2.4 + uPatternA.w * 3.2) + t);
          outVal += cos(q.y * (2.1 + uPatternB.x * 2.6) - t * 1.2);
          q *= 1.07 + uPatternB.y * 0.24;
        }
        return outVal / 10.0;
      }

      vec3 palette(float n) {
        vec3 a = vec3(0.08, 0.05, 0.03);
        vec3 b = vec3(0.32, 0.2, 0.08);
        vec3 c = vec3(0.11, 0.48, 0.43);
        vec3 d = vec3(0.72, 0.58, 0.3);
        return a + b * cos(6.28318 * (n + c)) + 0.22 * d;
      }

      void main() {
        vec2 uv = (gl_FragCoord.xy / uResolution.xy) * 2.0 - 1.0;
        uv.x *= uResolution.x / uResolution.y;

        float t = uTime * 0.43;
        vec2 p = uv;
        p += vec2(sin(uv.y * 2.0 + t), cos(uv.x * 1.45 - t * 1.15)) * (0.05 + uPatternA.z * 0.12);

        float wave = field(p);
        float rings = sin(length(uv) * (8.0 + uPatternB.w * 16.0) - t * 2.2);
        float lattice = cos((uv.x - uv.y) * (7.0 + uPatternA.w * 10.0) + t * 1.6);
        float signal = wave * 0.57 + rings * 0.27 + lattice * 0.16;

        float band = smoothstep(-0.95, 0.95, signal);
        float pulse = 0.5 + 0.5 * sin(t * 5.4 + uEnergy * 7.0 + length(uv) * 11.8);

        vec3 color = palette(band + pulse * 0.17);
        color *= 0.72 + uEnergy * 0.54;

        float vignette = smoothstep(1.22, 0.21, length(uv));
        color *= vignette;
        color += vec3(0.04, 0.03, 0.02) * (1.0 - vignette);

        gl_FragColor = vec4(color, 1.0);
      }
    `;

    const vertex = this.#createShader(this.gl.VERTEX_SHADER, vertexSource);
    const fragment = this.#createShader(this.gl.FRAGMENT_SHADER, fragmentSource);
    const program = this.gl.createProgram();

    this.gl.attachShader(program, vertex);
    this.gl.attachShader(program, fragment);
    this.gl.linkProgram(program);

    const ok = this.gl.getProgramParameter(program, this.gl.LINK_STATUS);
    if (!ok) {
      const message = this.gl.getProgramInfoLog(program);
      this.gl.deleteProgram(program);
      throw new Error(`Program link failure: ${message}`);
    }

    this.gl.deleteShader(vertex);
    this.gl.deleteShader(fragment);
    return program;
  }

  #renderLoop = () => {
    const elapsed = (performance.now() - this.startTime) * 0.001;
    this.resize();
    this.frameCounter += 1;
    const now = performance.now();
    if (now - this.lastFpsSampleTime >= 500) {
      const elapsedSample = now - this.lastFpsSampleTime;
      this.fps = Math.round((this.frameCounter * 1000) / elapsedSample);
      this.frameCounter = 0;
      this.lastFpsSampleTime = now;
    }

    for (let i = 0; i < this.currentSeed.length; i += 1) {
      this.currentSeed[i] += (this.targetSeed[i] - this.currentSeed[i]) * 0.05;
    }

    this.gl.useProgram(this.program);
    this.gl.bindBuffer(this.gl.ARRAY_BUFFER, this.buffer);
    this.gl.enableVertexAttribArray(this.locations.aPosition);
    this.gl.vertexAttribPointer(this.locations.aPosition, 2, this.gl.FLOAT, false, 0, 0);

    this.gl.uniform2f(this.locations.uResolution, this.canvas.width, this.canvas.height);
    this.gl.uniform1f(this.locations.uTime, elapsed);
    this.gl.uniform4f(
      this.locations.uPatternA,
      this.currentSeed[0],
      this.currentSeed[1],
      this.currentSeed[2],
      this.currentSeed[3]
    );
    this.gl.uniform4f(
      this.locations.uPatternB,
      this.currentSeed[4],
      this.currentSeed[5],
      this.currentSeed[6],
      this.currentSeed[7]
    );
    this.gl.uniform1f(this.locations.uEnergy, this.energy);

    this.gl.drawArrays(this.gl.TRIANGLE_STRIP, 0, 4);
    requestAnimationFrame(this.#renderLoop);
  };
}

function triadLabel(groupId) {
  if (groupId === 1) {
    return "Group 1 (1-5-7)";
  }
  if (groupId === 2) {
    return "Group 2 (2-4-8)";
  }
  if (groupId === 3) {
    return "Group 3 (3-6-9)";
  }
  return "Unknown";
}

function compactTriadLabel(groupId) {
  if (groupId === 1) {
    return "1-5-7";
  }
  if (groupId === 2) {
    return "2-4-8";
  }
  if (groupId === 3) {
    return "3-6-9";
  }
  return "-";
}

function classifyPattern(analysis) {
  const pattern = analysis.pattern;
  const core = analysis.core_numbers;
  let className = pattern.label;
  let confidence = pattern.resonance_index;
  const notes = [];

  if (pattern.in_harmony && pattern.is_perfect_structure) {
    className = "Stable Nine-Point Alignment";
    notes.push("Your name and birth numbers are structurally aligned.");
    notes.push("Core letter points reinforce each other across the circle.");
  } else if (core.name_number === core.birth_number) {
    className = "Mirror Node Match";
    notes.push("Your name and birth resolve to the same number.");
  } else if (core.name_number > 9 || core.birth_number > 9) {
    className = "Master Node Compression";
    notes.push("Your profile includes master-number pressure before reduction.");
  } else if (!pattern.in_harmony) {
    className = "Cross-Circle Variation";
    notes.push("Your core vectors span different harmony groups.");
    confidence = Math.max(18, confidence - 22);
  } else {
    className = "Balanced Circle Flow";
    notes.push("Your profile shows partial harmony with stable structure.");
  }

  if (pattern.living_ratio >= 0.35) {
    notes.push("Living-letter density is elevated, suggesting faster shifts.");
  } else {
    notes.push("Living-letter density is moderate, suggesting steadier movement.");
  }

  return {
    className,
    confidence: Math.round(confidence),
    notes,
  };
}

function sanitizeDateValue(value) {
  if (value === null || value === undefined || value === "") {
    return null;
  }
  const parsed = Number(value);
  if (!Number.isFinite(parsed)) {
    return null;
  }
  return String(Math.trunc(parsed));
}

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function formatByteSize(bytes) {
  const safe = Math.max(0, Number(bytes || 0));
  if (safe < 1024 * 1024) {
    return `${(safe / 1024).toFixed(0)} KB`;
  }
  return `${(safe / (1024 * 1024)).toFixed(2)} MB`;
}

function getGifQualityPreset(qualityKey) {
  return GIF_QUALITY_PRESETS[qualityKey] || GIF_QUALITY_PRESETS[GIF_QUALITY_DEFAULT];
}

function readSelectedGifQuality() {
  const selected = elements.gifQualitySelect?.value || GIF_QUALITY_DEFAULT;
  if (!GIF_QUALITY_PRESETS[selected]) {
    return GIF_QUALITY_DEFAULT;
  }
  return selected;
}

function applyGifQualityHint() {
  if (!elements.gifQualityHint) {
    return;
  }
  const preset = getGifQualityPreset(readSelectedGifQuality());
  elements.gifQualityHint.textContent = preset.hint;
}

function attachGifQualitySelector() {
  if (!elements.gifQualitySelect) {
    return;
  }
  if (!GIF_QUALITY_PRESETS[elements.gifQualitySelect.value]) {
    elements.gifQualitySelect.value = GIF_QUALITY_DEFAULT;
  }
  applyGifQualityHint();
  elements.gifQualitySelect.addEventListener("change", () => {
    applyGifQualityHint();
  });
}

function setMode(mode) {
  const normalized = MODE_LABELS[mode] ? mode : "field";
  state.uiMode = normalized;
  document.body.dataset.mode = normalized;
  elements.modeTabs.forEach((button) => {
    button.classList.toggle("is-active", button.dataset.modeTab === normalized);
  });
  if (elements.modeBadge) {
    elements.modeBadge.textContent = `MODE: ${MODE_LABELS[normalized]}`;
  }
}

function attachModeTabs() {
  if (!elements.modeTabs.length) {
    return;
  }
  elements.modeTabs.forEach((button) => {
    button.addEventListener("click", () => {
      const mode = button.dataset.modeTab || "field";
      setMode(mode);
    });
  });
  setMode(state.uiMode);
}

function setServerStatus(text) {
  state.serverStatus = text;
  if (elements.serverStatusValue) {
    elements.serverStatusValue.textContent = text;
  }
}

function setExportStatus(text) {
  state.exportStatus = text;
  if (elements.exportStatusValue) {
    elements.exportStatusValue.textContent = text;
  }
}

function configureBookPdfButton(theme) {
  const link = elements.bookPdfFloatingButton;
  if (!link) {
    return;
  }
  const href = theme?.book_pdf_url;
  const available = Boolean(theme?.book_pdf_available && href);
  if (available) {
    link.href = href;
    link.classList.remove("is-disabled");
    link.setAttribute("aria-disabled", "false");
    link.title = "Download the original Ancient Science of Numbers PDF.";
  } else {
    link.href = "#";
    link.classList.add("is-disabled");
    link.setAttribute("aria-disabled", "true");
    link.title = "Original book PDF is not configured on this server.";
  }
}

async function refreshServerHealth() {
  try {
    const response = await fetch("/api/health");
    if (!response.ok) {
      throw new Error(`Server ${response.status}`);
    }
    const body = await response.json();
    if (body?.status === "ok") {
      setServerStatus("OK");
      return;
    }
    setServerStatus("Degraded");
  } catch {
    setServerStatus("Unavailable");
  }
}

function formatSeedDigest(pattern) {
  const seed = Array.isArray(pattern?.shader_seed) ? pattern.shader_seed : [];
  if (!seed.length) {
    return "-";
  }
  return seed.slice(0, 4).map((value) => Number(value).toFixed(2)).join(" | ");
}

function startStatusTicker(renderer) {
  const tick = () => {
    if (elements.fpsValue) {
      elements.fpsValue.textContent = String(renderer.getFps() || 0);
    }
    if (elements.resolutionValue) {
      elements.resolutionValue.textContent = renderer.getResolution();
    }
    if (elements.seedValue) {
      elements.seedValue.textContent = formatSeedDigest(state.activeAnalysis?.pattern);
    }
    if (elements.exportStatusValue) {
      elements.exportStatusValue.textContent = state.exportStatus;
    }
    if (elements.serverStatusValue) {
      elements.serverStatusValue.textContent = state.serverStatus;
    }
  };

  tick();
  setInterval(tick, 650);
}

async function registerServiceWorker() {
  if (!("serviceWorker" in navigator)) {
    return;
  }
  try {
    const registration = await navigator.serviceWorker.register("/sw.js", { scope: "/" });
    if (registration.waiting) {
      registration.waiting.postMessage({ type: "SKIP_WAITING" });
    }
    registration.addEventListener("updatefound", () => {
      const installing = registration.installing;
      if (!installing) {
        return;
      }
      installing.addEventListener("statechange", () => {
        if (installing.state === "installed" && navigator.serviceWorker.controller) {
          installing.postMessage({ type: "SKIP_WAITING" });
        }
      });
    });
  } catch {
    // Ignore registration failures to keep the dashboard functional.
  }
}

function reduceSingleDigit(number) {
  let reduced = Number(number || 0);
  if (!Number.isFinite(reduced) || reduced <= 0) {
    return 1;
  }
  while (reduced > 9) {
    reduced = String(reduced).split("").reduce((acc, item) => acc + Number(item), 0);
  }
  return Math.max(1, Math.min(9, reduced));
}

function getTriadGroupForNode(node) {
  if ([1, 5, 7].includes(node)) {
    return 1;
  }
  if ([2, 4, 8].includes(node)) {
    return 2;
  }
  if ([3, 6, 9].includes(node)) {
    return 3;
  }
  return 0;
}

function getNodeState(core) {
  const nameNode = reduceSingleDigit(core.name_number);
  const birthNode = reduceSingleDigit(core.birth_number);
  const nameTriad = getTriadGroupForNode(nameNode);
  const birthTriad = getTriadGroupForNode(birthNode);
  const sameNode = nameNode === birthNode;
  const sameTriad = nameTriad !== 0 && nameTriad === birthTriad;

  let state = "Mixed";
  if (sameNode) {
    state = "Resonant";
  } else if (sameTriad) {
    state = "Aligned";
  }

  return {
    nameNode,
    birthNode,
    nameTriad,
    birthTriad,
    sameNode,
    sameTriad,
    state,
  };
}

function formatDateTime(isoValue) {
  if (!isoValue) {
    return "-";
  }
  const parsed = new Date(isoValue);
  if (Number.isNaN(parsed.getTime())) {
    return isoValue;
  }
  return parsed.toLocaleString();
}

function computeSignalMomentum(pattern) {
  const signature = Array.isArray(pattern.cycle_signature) ? pattern.cycle_signature : [];
  if (signature.length < 2) {
    return 0;
  }

  let totalDelta = 0;
  for (let i = 1; i < signature.length; i += 1) {
    totalDelta += Math.abs(signature[i] - signature[i - 1]);
  }
  const avgDelta = totalDelta / (signature.length - 1);
  const variability = clamp(avgDelta / 8, 0, 1);
  const harmonyBoost = pattern.in_harmony ? 0.2 : 0.08;
  const momentum = ((1 - variability) * 0.5 + pattern.living_ratio * 0.3 + harmonyBoost) * 100;
  return Math.round(clamp(momentum, 0, 100));
}

function setActiveCaseButton(caseId) {
  document.querySelectorAll(".case-btn").forEach((button) => {
    const matches = button.dataset.caseId === caseId;
    button.classList.toggle("is-active", matches);
  });
}

function setDownloadLink(linkEl, href) {
  linkEl.href = href;
  linkEl.classList.remove("is-disabled");
  linkEl.setAttribute("aria-disabled", "false");
}

function disableDownloadLink(linkEl) {
  linkEl.href = "#";
  linkEl.classList.add("is-disabled");
  linkEl.setAttribute("aria-disabled", "true");
}

function showGifProgress() {
  elements.gifProgress.classList.remove("is-hidden");
}

function hideGifProgress() {
  elements.gifProgress.classList.add("is-hidden");
}

function updateGifProgress(percent, stage, detail) {
  const clamped = clamp(Math.round(percent), 0, 100);
  showGifProgress();
  elements.gifProgressFill.style.width = `${clamped}%`;
  elements.gifProgressPercent.textContent = `${clamped}%`;
  elements.gifProgressStage.textContent = stage;
  elements.gifProgressDetail.textContent = detail;
  setExportStatus(`${stage} ${clamped}%`);
}

function updateDownloadLinks(analysis) {
  elements.gifProgressFill.style.width = "0%";
  elements.gifProgressPercent.textContent = "0%";
  elements.gifProgressStage.textContent = "Idle";
  elements.gifProgressDetail.textContent = "Ready";
  setExportStatus("Idle");

  const subject = analysis.subject;
  if (!subject || !subject.name || !subject.day) {
    disableDownloadLink(elements.pdfDownloadButton);
    disableDownloadLink(elements.gifDownloadButton);
    elements.gifDownloadButton.textContent = GIF_BUTTON_READY_TEXT;
    delete elements.gifDownloadButton.dataset.payload;
    return;
  }

  const params = new URLSearchParams({
    name: subject.name,
    day: String(subject.day),
  });
  if (subject.month) {
    params.set("month", String(subject.month));
  }
  if (subject.year) {
    params.set("year", String(subject.year));
  }

  setDownloadLink(elements.pdfDownloadButton, `/api/report?${params.toString()}`);
  setDownloadLink(elements.gifDownloadButton, "#");
  elements.gifDownloadButton.textContent = GIF_BUTTON_READY_TEXT;
  elements.gifDownloadButton.dataset.payload = JSON.stringify({
    name: subject.name,
    day: subject.day,
    month: subject.month,
    year: subject.year,
  });
}

function slugify(value) {
  return String(value || "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "") || "visualization";
}

async function captureWebGLFramesForGif(qualityKey, onProgress) {
  const sourceCanvas = elements.canvas;
  if (!sourceCanvas || !sourceCanvas.width || !sourceCanvas.height) {
    throw new Error("WebGL canvas is not ready.");
  }

  const preset = getGifQualityPreset(qualityKey);
  const frameCount = preset.frameCount;
  const frameDelayMs = preset.frameDelayMs;
  const maxWidth = preset.maxWidth;
  const ratio = sourceCanvas.width / sourceCanvas.height;
  const targetWidth = Math.min(maxWidth, sourceCanvas.width);
  const targetHeight = Math.max(120, Math.round(targetWidth / ratio));

  const captureCanvas = document.createElement("canvas");
  captureCanvas.width = targetWidth;
  captureCanvas.height = targetHeight;
  const ctx = captureCanvas.getContext("2d");
  if (!ctx) {
    throw new Error("Capture canvas context is unavailable.");
  }

  const frames = [];
  let encodedBytes = 0;
  for (let i = 0; i < frameCount; i += 1) {
    await new Promise((resolve) => requestAnimationFrame(resolve));
    ctx.drawImage(sourceCanvas, 0, 0, targetWidth, targetHeight);
    const frame = captureCanvas.toDataURL("image/jpeg", preset.jpegQuality);
    frames.push(frame);
    const encoded = frame.includes(",") ? frame.split(",", 2)[1] : "";
    encodedBytes += Math.floor(encoded.length * 0.75);
    if (typeof onProgress === "function") {
      const ratioDone = (i + 1) / frameCount;
      const percent = 6 + ratioDone * 42;
      onProgress(
        percent,
        "Capturing Frames",
        `Captured frame ${i + 1} of ${frameCount} (${formatByteSize(encodedBytes)} payload).`
      );
    }
    await new Promise((resolve) => setTimeout(resolve, frameDelayMs));
  }
  return {
    frames,
    duration_ms: preset.durationMs,
    width: targetWidth,
    height: targetHeight,
    quality: preset.id,
    frame_count: frameCount,
    estimated_bytes: encodedBytes,
  };
}

function postCapturedGifWithProgress(payload, onProgress) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", GIF_CAPTURE_ENDPOINT);
    xhr.responseType = "blob";
    xhr.setRequestHeader("Content-Type", "application/json");

    xhr.upload.onprogress = (event) => {
      if (!event.lengthComputable) {
        if (typeof onProgress === "function") {
          onProgress(66, "Uploading", "Uploading captured frames...");
        }
        return;
      }
      const ratioDone = event.total > 0 ? event.loaded / event.total : 0;
      const percent = 50 + ratioDone * 38;
      if (typeof onProgress === "function") {
        onProgress(percent, "Uploading", `Uploaded ${Math.round(ratioDone * 100)}%`);
      }
    };

    xhr.onprogress = (event) => {
      if (xhr.readyState < 3) {
        return;
      }
      if (!event.lengthComputable) {
        if (typeof onProgress === "function") {
          onProgress(93, "Processing", "Server is finalizing the GIF...");
        }
        return;
      }
      const ratioDone = event.total > 0 ? event.loaded / event.total : 0;
      const percent = 90 + ratioDone * 9;
      if (typeof onProgress === "function") {
        onProgress(percent, "Downloading", `Downloading ${Math.round(ratioDone * 100)}%`);
      }
    };

    xhr.onload = async () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        resolve(xhr.response);
        return;
      }
      let text = "";
      try {
        text = await xhr.response.text();
      } catch {
        text = "";
      }
      let parsed;
      try {
        parsed = JSON.parse(text);
      } catch {
        parsed = null;
      }
      let message = (parsed && parsed.error) || text || `GIF export failed (${xhr.status}).`;
      if (
        xhr.status === 501
        || /unsupported method\s*\('POST'\)/i.test(message)
      ) {
        message = "Live GIF capture POST is unavailable on the running server.";
      }
      const error = new Error(message);
      error.status = xhr.status;
      error.rawBody = text;
      reject(error);
    };

    xhr.onerror = () => {
      const error = new Error("Network error while exporting GIF.");
      error.status = 0;
      reject(error);
    };
    xhr.send(JSON.stringify(payload));
  });
}

function buildGifFallbackUrl(payload) {
  const params = new URLSearchParams({
    name: String(payload.name),
    day: String(payload.day),
  });
  if (payload.month) {
    params.set("month", String(payload.month));
  }
  if (payload.year) {
    params.set("year", String(payload.year));
  }
  return `${GIF_FALLBACK_ENDPOINT}?${params.toString()}`;
}

async function requestFallbackGif(payload, onProgress) {
  if (typeof onProgress === "function") {
    onProgress(92, "Fallback Export", "Live capture unsupported. Requesting server-rendered GIF...");
  }
  setServerStatus("Fallback GET GIF");
  const response = await fetch(buildGifFallbackUrl(payload));
  if (!response.ok) {
    let bodyText = "";
    try {
      bodyText = await response.text();
    } catch {
      bodyText = "";
    }
    let parsed;
    try {
      parsed = JSON.parse(bodyText);
    } catch {
      parsed = null;
    }
    throw new Error((parsed && parsed.error) || bodyText || `Fallback GIF export failed (${response.status}).`);
  }
  if (typeof onProgress === "function") {
    onProgress(98, "Fallback Export", "Fallback GIF received from server.");
  }
  return response.blob();
}

function triggerBlobDownload(blob, filename) {
  const objectUrl = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = objectUrl;
  anchor.download = filename;
  anchor.style.display = "none";
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  setTimeout(() => URL.revokeObjectURL(objectUrl), 2500);
}

function attachGifDownloadHandler() {
  elements.gifDownloadButton.addEventListener("click", async (event) => {
    event.preventDefault();

    if (elements.gifDownloadButton.classList.contains("is-disabled")) {
      return;
    }

    let payload;
    try {
      payload = JSON.parse(elements.gifDownloadButton.dataset.payload || "{}");
    } catch {
      payload = {};
    }
    if (!payload.name || !payload.day) {
      return;
    }

    const selectedQuality = readSelectedGifQuality();
    const qualityPreset = getGifQualityPreset(selectedQuality);

    elements.gifDownloadButton.textContent = GIF_BUTTON_WORKING_TEXT;
    elements.gifDownloadButton.classList.add("is-disabled");
    elements.gifDownloadButton.setAttribute("aria-disabled", "true");
    if (elements.gifQualitySelect) {
      elements.gifQualitySelect.disabled = true;
    }
    updateGifProgress(
      2,
      "Preparing",
      `Quality ${qualityPreset.label}: ${qualityPreset.frameCount} frames at max ${qualityPreset.maxWidth}px width.`
    );

    try {
      const capture = await captureWebGLFramesForGif(selectedQuality, updateGifProgress);
      const body = {
        ...payload,
        ...capture,
      };
      updateGifProgress(
        50,
        "Uploading",
        `Uploading ${capture.frame_count} frames (${formatByteSize(capture.estimated_bytes)}).`
      );
      let blob;
      try {
        blob = await postCapturedGifWithProgress(body, updateGifProgress);
        setServerStatus("OK");
      } catch (error) {
        if (Number(error.status || 0) === 501) {
          blob = await requestFallbackGif(payload, updateGifProgress);
          elements.harmonyLine.textContent = "Live capture is unavailable on the current server process. Downloaded server-rendered GIF instead.";
        } else {
          throw error;
        }
      }
      updateGifProgress(100, "Complete", "GIF is ready. Starting download...");
      setExportStatus("Downloaded");
      const fileName = `${slugify(payload.name)}-webgl-float-visualization.gif`;
      triggerBlobDownload(blob, fileName);
    } catch (error) {
      elements.harmonyLine.textContent = `GIF export error: ${String(error.message || error)}`;
      setExportStatus("Failed");
    } finally {
      setTimeout(() => hideGifProgress(), 900);
      elements.gifDownloadButton.classList.remove("is-disabled");
      elements.gifDownloadButton.textContent = GIF_BUTTON_READY_TEXT;
      elements.gifDownloadButton.setAttribute("aria-disabled", "false");
      if (elements.gifQualitySelect) {
        elements.gifQualitySelect.disabled = false;
      }
    }
  });
}

function renderCaseList(renderer) {
  elements.caseList.innerHTML = "";
  state.cases.forEach((item) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "case-btn";
    button.dataset.caseId = item.id;

    const core = item.analysis.core_numbers;
    button.innerHTML = `
      <p class="id">${item.label}</p>
      <p class="name">${item.input.name}</p>
      <p>${item.input.day}/${item.input.month}/${item.input.year}</p>
      <p>${triadLabel(core.name_harmony_group)}</p>
    `;

    button.addEventListener("click", () => {
      state.activeCaseId = item.id;
      setActiveCaseButton(item.id);
      applyAnalysis(item.analysis, renderer);
    });
    elements.caseList.appendChild(button);
  });
}

function renderCycleSignature(signature) {
  elements.cycleBar.innerHTML = "";
  const entries = Array.isArray(signature) ? signature.slice(0, 16) : [];
  if (!entries.length) {
    return;
  }

  entries.forEach((value) => {
    const cell = document.createElement("div");
    cell.className = "cycle-cell";
    const hue = 38 - value * 2;
    const sat = 42 + value * 2;
    const light = 58 - value * 1.8;
    cell.style.background = `linear-gradient(180deg, hsl(${hue} ${sat}% ${light + 14}%), hsl(${hue} ${sat}% ${light}%))`;
    cell.textContent = String(value);
    elements.cycleBar.appendChild(cell);
  });
}

function renderCoreNumberCards(analysis) {
  const core = analysis.core_numbers;
  const info = [
    { label: "Name Number", value: core.name_number },
    { label: "Birth Number", value: core.birth_number },
    { label: "Cornerstone", value: core.cornerstone ?? "-" },
    { label: "Keystone", value: core.keystone ?? "-" },
    { label: "Capstone", value: core.capstone ?? "-" },
    { label: "Dominant Node", value: analysis.pattern.dominant_nodes?.[0] ?? "-" },
  ];

  elements.coreNumberCards.innerHTML = "";
  info.forEach((entry) => {
    const card = document.createElement("article");
    card.className = "core-card";
    card.innerHTML = `<p>${entry.label}</p><strong>${entry.value}</strong>`;
    elements.coreNumberCards.appendChild(card);
  });
}

function renderRecommendations(baseRecommendations, classification) {
  elements.recommendations.innerHTML = "";
  const messages = [...baseRecommendations, ...classification.notes];
  messages.forEach((message) => {
    const li = document.createElement("li");
    li.textContent = message;
    elements.recommendations.appendChild(li);
  });
}

const NODE_CLOCK_ORDER = [9, 1, 2, 3, 4, 5, 6, 7, 8];

function nodePosition(centerX, centerY, radius, node) {
  const slot = NODE_CLOCK_ORDER.indexOf(node);
  const normalizedSlot = slot >= 0 ? slot : 0;
  const angle = (-Math.PI / 2) + (2 * Math.PI * (normalizedSlot / 9));
  return {
    x: centerX + Math.cos(angle) * radius,
    y: centerY + Math.sin(angle) * radius,
  };
}

function drawMarker(ctx, ratio, x, y, label, fillColor) {
  ctx.beginPath();
  ctx.fillStyle = fillColor;
  ctx.arc(x, y, 7 * ratio, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "rgba(246, 228, 191, 0.9)";
  ctx.lineWidth = 1.2 * ratio;
  ctx.stroke();

  ctx.fillStyle = "#f4e8d0";
  ctx.font = `${10 * ratio}px 'Space Grotesk', sans-serif`;
  ctx.fillText(label, x + 8 * ratio, y + 4 * ratio);
}

function drawMasterBadge(ctx, ratio, x, y, text, color) {
  const badgeText = String(text);
  const width = (badgeText.length * 6 + 10) * ratio;
  const height = 13 * ratio;
  const startX = x + 10 * ratio;
  const startY = y - 16 * ratio;
  ctx.fillStyle = "rgba(24, 16, 10, 0.94)";
  ctx.fillRect(startX, startY, width, height);
  ctx.strokeStyle = color;
  ctx.lineWidth = 1 * ratio;
  ctx.strokeRect(startX, startY, width, height);
  ctx.fillStyle = "#f6e4bf";
  ctx.font = `${9 * ratio}px 'Space Grotesk', sans-serif`;
  ctx.fillText(badgeText, startX + 4 * ratio, startY + 9.5 * ratio);
}

function drawNinePointCircle(analysis) {
  const canvas = elements.ninePointCircle;
  if (!canvas) {
    return;
  }
  const ctx = canvas.getContext("2d");
  if (!ctx) {
    return;
  }

  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  const width = Math.floor(canvas.clientWidth * ratio);
  const height = Math.floor(canvas.clientHeight * ratio);
  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width;
    canvas.height = height;
  }

  const centerX = width / 2;
  const centerY = height / 2 + 6 * ratio;
  const outerRadius = Math.min(width, height) * 0.34;
  const innerRadius = outerRadius * 0.64;
  const weights = analysis.pattern.nine_point_weights || [];
  const dominantNodes = analysis.pattern.dominant_nodes || [];
  const core = analysis.core_numbers;
  const nodeState = getNodeState(core);

  ctx.clearRect(0, 0, width, height);
  ctx.fillStyle = "rgba(21, 14, 9, 0.9)";
  ctx.fillRect(0, 0, width, height);

  const triadSectors = [
    { id: 1, color: "214, 164, 82" },
    { id: 2, color: "123, 183, 206" },
    { id: 3, color: "139, 119, 203" },
  ];
  triadSectors.forEach((sector, index) => {
    const start = (-Math.PI / 2) + index * ((2 * Math.PI) / 3);
    const end = start + (2 * Math.PI) / 3;
    let alpha = 0.07;
    if (sector.id === nodeState.nameTriad || sector.id === nodeState.birthTriad) {
      alpha = nodeState.sameTriad ? 0.2 : 0.13;
    }
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.arc(centerX, centerY, outerRadius, start, end);
    ctx.closePath();
    ctx.fillStyle = `rgba(${sector.color}, ${alpha})`;
    ctx.fill();
  });

  ctx.strokeStyle = "rgba(241, 215, 165, 0.35)";
  ctx.lineWidth = 1.4 * ratio;
  ctx.beginPath();
  ctx.arc(centerX, centerY, outerRadius, 0, Math.PI * 2);
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(centerX, centerY, innerRadius, 0, Math.PI * 2);
  ctx.stroke();

  for (let node = 1; node <= 9; node += 1) {
    const outer = nodePosition(centerX, centerY, outerRadius, node);
    const inner = nodePosition(centerX, centerY, innerRadius, node);
    ctx.strokeStyle = "rgba(182, 141, 88, 0.45)";
    ctx.lineWidth = ratio;
    ctx.beginPath();
    ctx.moveTo(outer.x, outer.y);
    ctx.lineTo(inner.x, inner.y);
    ctx.stroke();
  }

  if (dominantNodes.length >= 2) {
    ctx.strokeStyle = "rgba(232, 191, 114, 0.6)";
    ctx.lineWidth = 2 * ratio;
    ctx.beginPath();
    dominantNodes.forEach((node, idx) => {
      const p = nodePosition(centerX, centerY, innerRadius, node);
      if (idx === 0) {
        ctx.moveTo(p.x, p.y);
      } else {
        ctx.lineTo(p.x, p.y);
      }
    });
    const first = nodePosition(centerX, centerY, innerRadius, dominantNodes[0]);
    ctx.lineTo(first.x, first.y);
    ctx.stroke();
  }

  for (let node = 1; node <= 9; node += 1) {
    const p = nodePosition(centerX, centerY, outerRadius, node);
    const weight = Number(weights[node - 1] || 0);
    const radius = (10 + 26 * weight) * ratio;
    const fill = `hsl(${36 - node} 52% ${52 + Math.round(weight * 20)}%)`;
    ctx.beginPath();
    ctx.fillStyle = fill;
    ctx.arc(p.x, p.y, radius, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = "rgba(240, 220, 180, 0.8)";
    ctx.lineWidth = 1.4 * ratio;
    ctx.stroke();

    ctx.fillStyle = "#1c130a";
    ctx.font = `${11 * ratio}px 'Space Grotesk', sans-serif`;
    ctx.fillText(String(node), p.x - 3 * ratio, p.y + 4 * ratio);
  }

  const namePos = nodePosition(centerX, centerY, innerRadius * 0.72, nodeState.nameNode);
  const birthPos = nodePosition(centerX, centerY, innerRadius * 0.9, nodeState.birthNode);

  if (nodeState.sameNode) {
    const merged = nodePosition(centerX, centerY, innerRadius * 0.81, nodeState.nameNode);
    ctx.beginPath();
    ctx.strokeStyle = "rgba(236, 198, 130, 0.48)";
    ctx.lineWidth = 2.1 * ratio;
    ctx.arc(merged.x, merged.y, 14 * ratio, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.strokeStyle = "rgba(143, 213, 194, 0.45)";
    ctx.lineWidth = 1.5 * ratio;
    ctx.arc(merged.x, merged.y, 20 * ratio, 0, Math.PI * 2);
    ctx.stroke();
    drawMarker(ctx, ratio, merged.x, merged.y, "N/B", "#f0bb60");

    if (Number(core.name_number) > 9 || Number(core.birth_number) > 9) {
      const badge =
        Number(core.name_number) === Number(core.birth_number)
          ? String(core.name_number)
          : `${core.name_number}/${core.birth_number}`;
      drawMasterBadge(ctx, ratio, merged.x, merged.y, badge, "rgba(224, 180, 104, 0.9)");
    }
  } else {
    ctx.beginPath();
    ctx.strokeStyle = nodeState.sameTriad ? "rgba(126, 214, 192, 0.75)" : "rgba(224, 141, 88, 0.74)";
    ctx.lineWidth = 2.2 * ratio;
    ctx.moveTo(namePos.x, namePos.y);
    ctx.lineTo(birthPos.x, birthPos.y);
    ctx.stroke();

    drawMarker(ctx, ratio, namePos.x, namePos.y, "N", "#f0bb60");
    drawMarker(ctx, ratio, birthPos.x, birthPos.y, "B", "#8ed5be");

    if (Number(core.name_number) > 9) {
      drawMasterBadge(ctx, ratio, namePos.x, namePos.y, core.name_number, "rgba(232, 191, 114, 0.92)");
    }
    if (Number(core.birth_number) > 9) {
      drawMasterBadge(ctx, ratio, birthPos.x, birthPos.y, core.birth_number, "rgba(142, 212, 193, 0.92)");
    }
  }

  const cornerstoneNode = reduceSingleDigit(core.cornerstone || 0);
  const cornerstonePos = nodePosition(centerX, centerY, innerRadius * 0.58, cornerstoneNode);
  drawMarker(ctx, ratio, cornerstonePos.x, cornerstonePos.y, "C", "#d98958");

  ctx.fillStyle = "rgba(236, 220, 190, 0.95)";
  ctx.font = `${10 * ratio}px 'Space Grotesk', sans-serif`;
  ctx.fillText(
    `State: ${nodeState.state} | N:${nodeState.nameNode} B:${nodeState.birthNode}`,
    12 * ratio,
    18 * ratio
  );
}

function applyThemeMetadata(payload) {
  const theme = payload.theme || null;
  state.theme = theme;
  if (!theme) {
    configureBookPdfButton(null);
    return;
  }

  elements.themeTitle.textContent = theme.title || "Pattern Observatory Console";
  elements.appBy.textContent = theme.application_by || "Zyga Zyga";
  elements.circleModel.textContent = theme.circle_model || "Nine-Point Circle";
  configureBookPdfButton(theme);
}

function applyAnalysis(analysis, renderer) {
  state.activeAnalysis = analysis;
  const subject = analysis.subject;
  const core = analysis.core_numbers;
  const pattern = analysis.pattern;
  const classification = classifyPattern(analysis);
  const momentum = computeSignalMomentum(pattern);
  const nodeText = (pattern.dominant_nodes || []).join(", ");
  const nodeState = getNodeState(core);

  elements.subjectLine.textContent = `${subject.name} | ${subject.day}/${subject.month || "-"}${subject.year ? `/${subject.year}` : ""}`;
  elements.patternLabel.textContent = classification.className;
  if (nodeState.state === "Resonant") {
    elements.harmonyLine.textContent = "Your Name and Birth numbers share the same node.";
    elements.harmonySeal.textContent = "Resonant";
  } else if (nodeState.state === "Aligned") {
    elements.harmonyLine.textContent = "Your Name and Birth numbers sit within the same triad.";
    elements.harmonySeal.textContent = "Aligned";
  } else {
    elements.harmonyLine.textContent = "Your Name and Birth numbers are distributed across different triads.";
    elements.harmonySeal.textContent = "Mixed";
  }

  elements.resonanceValue.textContent = `${classification.confidence}%`;
  elements.structureValue.textContent = `${Math.round(pattern.structure_score * 100)}%`;
  elements.livingValue.textContent = `${Math.round(pattern.living_ratio * 100)}%`;
  elements.momentumValue.textContent = `${momentum}%`;
  elements.harmonyGroupValue.textContent = `${triadLabel(core.name_harmony_group)} / ${triadLabel(core.birth_harmony_group)}`;
  elements.dominantNodesDetail.textContent = nodeText || "-";
  if (elements.triadBadge) {
    elements.triadBadge.textContent = `TRIAD: ${compactTriadLabel(core.name_harmony_group)} / ${compactTriadLabel(core.birth_harmony_group)}`;
  }

  elements.patternState.textContent = nodeState.state;
  elements.dominantNodes.textContent = nodeText || "-";
  elements.generatedAt.textContent = formatDateTime(analysis.generated_at);

  renderCycleSignature(pattern.cycle_signature);
  renderCoreNumberCards(analysis);
  renderRecommendations(analysis.recommendations, classification);
  drawNinePointCircle(analysis);
  updateDownloadLinks(analysis);

  renderer.setPattern(pattern.shader_seed, pattern.resonance_index, momentum);
}

async function loadCaseStudies() {
  const response = await fetch("/api/case-studies");
  if (!response.ok) {
    throw new Error(`Failed to load starter profiles: ${response.status}`);
  }
  return response.json();
}

async function requestCustomAnalysis(payload) {
  const params = new URLSearchParams({
    name: payload.name,
    day: payload.day,
  });
  if (payload.month) {
    params.set("month", payload.month);
  }
  if (payload.year) {
    params.set("year", payload.year);
  }

  const response = await fetch(`/api/analyze?${params.toString()}`);
  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.error || "Analysis request failed.");
  }
  return body;
}

function attachCustomForm(renderer) {
  elements.customForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    try {
      const payload = {
        name: elements.nameInput.value.trim(),
        day: sanitizeDateValue(elements.dayInput.value),
        month: sanitizeDateValue(elements.monthInput.value),
        year: sanitizeDateValue(elements.yearInput.value),
      };
      if (!payload.name || !payload.day) {
        throw new Error("Please provide at least your name and day.");
      }

      const analysis = await requestCustomAnalysis(payload);
      state.activeCaseId = null;
      setActiveCaseButton("__none__");
      applyAnalysis(analysis, renderer);
    } catch (error) {
      elements.patternLabel.textContent = "Analysis Input Required";
      elements.harmonyLine.textContent = String(error.message || error);
      disableDownloadLink(elements.pdfDownloadButton);
      disableDownloadLink(elements.gifDownloadButton);
      hideGifProgress();
      setExportStatus("Idle");
    }
  });
}

async function bootstrap() {
  void registerServiceWorker();
  disableDownloadLink(elements.pdfDownloadButton);
  disableDownloadLink(elements.gifDownloadButton);
  elements.gifDownloadButton.textContent = GIF_BUTTON_READY_TEXT;
  hideGifProgress();
  configureBookPdfButton(null);
  setExportStatus("Idle");
  setServerStatus("Checking...");
  attachModeTabs();

  let renderer;
  try {
    renderer = new PatternRenderer(elements.canvas);
  } catch (error) {
    elements.patternLabel.textContent = "WebGL Renderer Unavailable";
    elements.harmonyLine.textContent = String(error.message || error);
    setServerStatus("Renderer Unavailable");
    return;
  }

  attachCustomForm(renderer);
  attachGifQualitySelector();
  attachGifDownloadHandler();
  startStatusTicker(renderer);
  await refreshServerHealth();

  try {
    const payload = await loadCaseStudies();
    state.cases = payload.cases || [];
    applyThemeMetadata(payload);
    renderCaseList(renderer);

    if (state.cases.length) {
      const preferred = state.cases[0];
      state.activeCaseId = preferred.id;
      setActiveCaseButton(preferred.id);
      applyAnalysis(preferred.analysis, renderer);
    }
  } catch (error) {
    elements.patternLabel.textContent = "Analysis Service Unavailable";
    elements.harmonyLine.textContent = String(error.message || error);
    setServerStatus("Unavailable");
  }
}

window.addEventListener("resize", () => {
  if (state.activeAnalysis) {
    drawNinePointCircle(state.activeAnalysis);
  }
});

bootstrap();
