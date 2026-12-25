import { FFmpeg } from "https://esm.sh/@ffmpeg/ffmpeg@0.12.10";
import { fetchFile, toBlobURL } from "https://esm.sh/@ffmpeg/util@0.12.1";

const W = 720, H = 1280;
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

async function withTimeout(task, ms, message) {
  let timer;
  try {
    return await Promise.race([
      Promise.resolve().then(task),
      new Promise((_, reject) => {
        timer = setTimeout(() => reject(new Error(message)), ms);
      })
    ]);
  } finally {
    if (timer) clearTimeout(timer);
  }
}

function wrap(ctx, text, maxWidth) {
  const words = String(text || "").trim().split(/\s+/).filter(Boolean);
  const lines = [];
  let line = "";
  for (const word of words) {
    let remaining = word;
    while (remaining && ctx.measureText(remaining).width > maxWidth) {
      const characters = Array.from(remaining);
      let splitAt = 1;
      let chunk = characters[0];
      for (let index = 1; index <= characters.length; index++) {
        const candidate = characters.slice(0, index).join("");
        if (ctx.measureText(candidate).width > maxWidth) break;
        splitAt = index;
        chunk = candidate;
      }
      if (line) {
        lines.push(line);
        line = "";
      }
      lines.push(chunk);
      remaining = characters.slice(splitAt).join("");
    }
    if (!remaining) continue;
    const next = line ? line + " " + remaining : remaining;
    if (line && ctx.measureText(next).width > maxWidth) {
      lines.push(line);
      line = remaining;
    } else {
      line = next;
    }
  }
  if (line) lines.push(line);
  return lines;
}

function limitWrappedLines(ctx, text, maxWidth, maxLines) {
  const lines = wrap(ctx, text, maxWidth);
  if (lines.length <= maxLines) return lines;
  const visible = lines.slice(0, maxLines);
  let last = visible[maxLines - 1];
  while (last && ctx.measureText(last + "…").width > maxWidth) {
    const characters = Array.from(last);
    characters.pop();
    last = characters.join("");
  }
  visible[maxLines - 1] = (last.trimEnd() || "") + "…";
  return visible;
}

function drawText(ctx, text, y, size = 48) {
  ctx.font = "800 " + size + "px Arial";
  const lines = limitWrappedLines(ctx, text, 620, 3);
  const lineHeight = size * 1.18;
  const boxH = lines.length * lineHeight + 44;
  ctx.fillStyle = "rgba(3,12,28,.82)";
  ctx.fillRect(28, y - 38, 664, boxH);
  ctx.fillStyle = "#ffffff";
  lines.forEach((line, i) => ctx.fillText(line, 50, y + i * lineHeight));
}

async function getAudioDuration(url) {
  const audio = document.createElement("audio");
  audio.preload = "metadata";
  let timeout;
  try {
    return await new Promise((resolve, reject) => {
      timeout = setTimeout(() => reject(new Error("Não foi possível identificar a duração do áudio. Tente outro arquivo de áudio.")), 12000);
      audio.onloadedmetadata = () => {
        if (!Number.isFinite(audio.duration) || audio.duration <= 0) reject(new Error("O arquivo de áudio não tem uma duração válida."));
        else resolve(audio.duration);
      };
      audio.onerror = () => reject(new Error("Não foi possível ler a duração do áudio. Use MP3, WAV ou M4A."));
      audio.src = url;
    });
  } finally {
    if (timeout) clearTimeout(timeout);
    audio.onloadedmetadata = null;
    audio.onerror = null;
    audio.removeAttribute("src");
    audio.load();
  }
}

async function loadImage(url) {
  if (!url) throw new Error("Este produto não trouxe imagem. Envie uma foto do produto para continuar.");
  const image = new Image();
  image.crossOrigin = "anonymous";
  await new Promise((resolve, reject) => {
    let settled = false;
    const finish = (callback, value) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      image.onload = null;
      image.onerror = null;
      if (callback === reject) image.src = "data:,";
      callback(value);
    };
    const timer = setTimeout(() => finish(reject, new Error("A imagem demorou demais para carregar. Verifique a conexão ou envie a foto salva no aparelho.")), 15000);
    image.onload = () => finish(resolve);
    image.onerror = () => finish(reject, new Error("Não foi possível carregar a imagem do anúncio. Envie a foto do produto salva no aparelho."));
    image.src = url;
  });
  if (!image.naturalWidth || !image.naturalHeight) throw new Error("A imagem do produto está vazia ou indisponível.");
  if (image.naturalWidth * image.naturalHeight > 40000000) {
    image.src = "data:,";
    throw new Error("Uma das fotos tem resolução muito alta para este aparelho. Reduza a imagem e tente novamente.");
  }
  return image;
}

export async function createProductVideo({ imageUrl, imageUrls = [], audioUrl = null, musicUrl = null, narrationVolume = 1, musicVolume = 0.18, quality = 'standard', style = 'UGC — demonstração natural', previewOnly = false, title, price, ctaText = 'Gostou? Aproveite agora!', brandColor = '#ffbd45', scriptScenes = [], sceneImageIndexes = [], onProgress = () => {} }) {
  if (typeof MediaRecorder === "undefined") {
    throw new Error("Este navegador não oferece gravação de vídeo compatível. Tente no Chrome atualizado.");
  }

  const progressCallback = typeof onProgress === "function" ? onProgress : null;
  const reportProgress = value => {
    const numericValue = Number(value);
    if (!progressCallback || !Number.isFinite(numericValue)) return;
    try {
      progressCallback(Math.max(0, Math.min(100, numericValue)));
    } catch {
      // A UI progress callback must never interrupt video generation.
    }
  };
  if (audioUrl != null && audioUrl !== "" && (typeof audioUrl !== "string" || !audioUrl.trim())) {
    throw new Error("O endereço da narração é inválido. Selecione novamente o arquivo de áudio.");
  }
  if (musicUrl != null && musicUrl !== "" && (typeof musicUrl !== "string" || !musicUrl.trim())) {
    throw new Error("O endereço da música é inválido. Selecione novamente o arquivo de áudio.");
  }
  const narrationSource = typeof audioUrl === "string" && audioUrl.trim() ? audioUrl : null;
  const musicSource = typeof musicUrl === "string" && musicUrl.trim() ? musicUrl : null;
  const normalizeVolume = value => {
    const numericValue = Number(value);
    return Number.isFinite(numericValue) ? Math.max(0, Math.min(1, numericValue)) : 0;
  };
  const safeNarrationVolume = normalizeVolume(narrationVolume);
  const safeMusicVolume = normalizeVolume(musicVolume);
  const suppliedImageUrls = Array.isArray(imageUrls) ? imageUrls : [];
  const sources = (suppliedImageUrls.length ? suppliedImageUrls : [imageUrl]).filter(url => typeof url === 'string' && url.trim()).slice(0, 8);
  const imageResults = await Promise.allSettled(sources.map(loadImage));
  const images = imageResults.filter(result => result.status === 'fulfilled').map(result => result.value);
  if (!images.length) throw new Error('Nenhuma foto do produto pôde ser carregada. Confira sua conexão ou envie fotos salvas no aparelho.');
  // Rank photos by usable resolution and a mild portrait/landscape balance.
  // Keep upload order as the tie-breaker; never infer product features from pixels.
  const imagePriority = images.map((image, index) => {
    const pixels = image.width * image.height;
    const ratio = image.width / image.height;
    const balance = ratio < 0.55 || ratio > 2.2 ? 0.88 : 1;
    return { index, score: pixels * balance };
  }).sort((a, b) => b.score - a.score || a.index - b.index);
  const preferredImages = imagePriority.slice(0, Math.min(4, images.length)).map(item => item.index);
  const defaultSceneImageIndexes = Array.from({ length: 4 }, (_, index) => preferredImages[index % preferredImages.length]);
  const suppliedSceneImageIndexes = Array.isArray(sceneImageIndexes) ? sceneImageIndexes : [];
  const selectedSceneImageIndexes = Array.from({ length: 4 }, (_, index) => {
    const requested = Number(suppliedSceneImageIndexes[index]);
    return Number.isInteger(requested) && requested >= 0 && requested < images.length ? requested : defaultSceneImageIndexes[index];
  });
  const audioEnabled = Boolean((narrationSource && safeNarrationVolume > 0) || (musicSource && safeMusicVolume > 0));
  const audioDuration = narrationSource && safeNarrationVolume > 0 ? await getAudioDuration(narrationSource) : 0;
  const duration = Math.max(16, Math.ceil(audioDuration * 10) / 10);
  if (duration > 90) throw new Error("O áudio tem mais de 90 segundos. Corte a gravação para até 1 minuto e meio e tente novamente.");
  const accent = /^#[0-9a-fA-F]{6}$/.test(brandColor) ? brandColor : "#ffbd45";
  const callToAction = String(ctaText || "Gostou? Aproveite agora!").trim().slice(0, 70);
  const canvas = document.createElement("canvas");
  canvas.width = W;
  canvas.height = H;
  const ctx = canvas.getContext("2d", { alpha: false });
  if (!ctx || !canvas.captureStream) throw new Error("Não foi possível iniciar o renderizador neste navegador.");

  const stream = canvas.captureStream(30);
  const mime = ["video/webm;codecs=vp9", "video/webm;codecs=vp8", "video/webm"].find(type => MediaRecorder.isTypeSupported(type));
  if (!mime) {
    stream.getTracks().forEach(track => track.stop());
    throw new Error("Este navegador não suporta o formato de gravação necessário.");
  }

  let audioContext = null, audioDestination = null;
  const pendingAudioSources = [];
  let recordingStream = stream;
  if (audioEnabled) {
    try {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (!AudioContextClass) throw new Error('Áudio não suportado neste navegador.');
      audioContext = new AudioContextClass();
      if (audioContext.state === "suspended") {
        await withTimeout(
          () => audioContext.resume(),
          10000,
          "O áudio não conseguiu iniciar. Toque novamente em gerar vídeo e confira as permissões de som do navegador."
        );
      }
      audioDestination = audioContext.createMediaStreamDestination();
      const addTrack = async (url, volume, loop) => {
        if (!url || volume <= 0) return;
        const controller = new AbortController();
        let fetchTimer;
        let buffer;
        try {
          const response = await Promise.race([
            fetch(url, { signal: controller.signal }),
            new Promise((_, reject) => {
              fetchTimer = setTimeout(() => {
                controller.abort();
                reject(new Error('O carregamento de um arquivo de áudio demorou demais. Verifique o arquivo e tente novamente.'));
              }, 20000);
            })
          ]);
          if (!response.ok) throw new Error('Não foi possível ler um dos arquivos de áudio.');
          const audioBytes = await response.arrayBuffer();
          if (!audioBytes.byteLength) throw new Error('Um dos arquivos de áudio está vazio.');
          if (audioBytes.byteLength > 50 * 1024 * 1024) throw new Error('Um dos arquivos de áudio ultrapassa 50 MB. Escolha um arquivo menor e tente novamente.');
          buffer = await withTimeout(
            () => audioContext.decodeAudioData(audioBytes),
            30000,
            'A preparação do áudio demorou demais. Tente um arquivo MP3, WAV ou M4A menor.'
          );
        } finally {
          if (fetchTimer) clearTimeout(fetchTimer);
        }
        if (!buffer || !Number.isFinite(buffer.duration) || buffer.duration <= 0) {
          throw new Error('Um dos arquivos de áudio não pôde ser preparado corretamente.');
        }
        const source = audioContext.createBufferSource();
        const gain = audioContext.createGain();
        source.buffer = buffer;
        source.loop = loop;
        gain.gain.value = Math.max(0, Math.min(1, volume));
        source.connect(gain);
        gain.connect(audioDestination);
        pendingAudioSources.push(source);
      };
      await addTrack(narrationSource, safeNarrationVolume, false);
      await addTrack(musicSource, safeMusicVolume, true);
      recordingStream = new MediaStream([...stream.getVideoTracks(), ...audioDestination.stream.getAudioTracks()]);
    } catch (error) {
      stream.getTracks().forEach(track => track.stop());
      if (audioContext) await audioContext.close().catch(() => {});
      throw new Error('Não foi possível preparar o áudio. Use MP3, WAV ou M4A. ' + (error?.message || ''));
    }
  }
  let recorder;
  try {
    recorder = new MediaRecorder(recordingStream, { mimeType: mime, videoBitsPerSecond: quality === 'light' ? 2500000 : 4500000 });
  } catch (error) {
    recordingStream.getTracks().forEach(track => track.stop());
    if (audioContext) await audioContext.close().catch(() => {});
    throw new Error('Não foi possível iniciar a gravação neste aparelho. Feche outros aplicativos e tente novamente. ' + (error?.message || ''));
  }
  const chunks = [];
  recorder.ondataavailable = event => { if (event.data?.size) chunks.push(event.data); };
  let stopTimer;
  const stopped = new Promise((resolve, reject) => {
    recorder.onstop = () => {
      if (stopTimer) clearTimeout(stopTimer);
      resolve();
    };
    recorder.onerror = () => {
      if (stopTimer) clearTimeout(stopTimer);
      reject(new Error("Falha ao gravar o vídeo no navegador."));
    };
  });
  const stopRecorder = () => {
    if (recorder.state === "inactive") return;
    stopTimer = setTimeout(() => rejectRecorderStop(), 15000);
    try {
      recorder.stop();
    } catch (error) {
      clearTimeout(stopTimer);
      stopTimer = null;
      throw new Error("O navegador não conseguiu finalizar a gravação. Tente gerar o vídeo novamente. " + (error?.message || ""));
    }
  };
  let rejectRecorderStop;
  const stopFailure = new Promise((_, reject) => { rejectRecorderStop = () => reject(new Error("A gravação não foi finalizada pelo navegador. Tente novamente e mantenha o aplicativo aberto.")); });
  const stoppedWithTimeout = Promise.race([stopped, stopFailure]);

  const fallbackScenes = [
    { headline: "OLHA SÓ!", sub: "Uma oportunidade para você conferir." },
    { headline: "CONFIRA OS DETALHES", sub: "Veja mais informações no anúncio." },
    { headline: "APROVEITE A OPORTUNIDADE", sub: "Consulte as condições atuais." },
    { headline: "GOSTOU?", sub: callToAction }
  ];
  const sceneDuration = duration / 4;
  const suppliedScriptScenes = Array.isArray(scriptScenes) ? scriptScenes : [];
  const scenes = Array.from({ length: 4 }, (_, index) => {
    const fallback = fallbackScenes[index];
    const custom = suppliedScriptScenes[index];
    let headline = fallback.headline;
    let sub = fallback.sub;
    try {
      if (custom && typeof custom === "object") {
        const candidateHeadline = custom.headline;
        const candidateSub = custom.sub;
        if (candidateHeadline != null && String(candidateHeadline).trim()) headline = String(candidateHeadline).trim().slice(0, 65);
        if (candidateSub != null && String(candidateSub).trim()) sub = String(candidateSub).trim().slice(0, 100);
      }
    } catch {
      // Invalid custom scene data falls back to safe built-in copy.
    }
    return { start: index * sceneDuration, end: (index + 1) * sceneDuration, headline, sub };
  });

  const styleBadges = {
    'UGC — demonstração natural': 'OLHA SÓ',
    'POV — experiência em primeira pessoa': 'POV • PRIMEIRA PESSOA',
    'Review — análise rápida': 'REVIEW RÁPIDO',
    'Unboxing — abertura e detalhes': 'UNBOXING • DETALHES',
    'Viral — gancho rápido': 'OLHA ISSO!',
    'Ads — anúncio comercial': 'OFERTA EM DESTAQUE',
    'Vendas — chamada direta': 'VALE CONFERIR',
    'Apresentador — oferta direta': 'APRESENTAÇÃO ESPECIAL'
  };
  const badgeText = styleBadges[style] || 'OFERTA EM DESTAQUE';
  try {
    recorder.start(250);
    const started = performance.now();
    if(audioContext&&pendingAudioSources.length){
      const audioStartAt=audioContext.currentTime+0.04;
      pendingAudioSources.forEach(source=>source.start(audioStartAt));
    }
    while ((performance.now() - started) / 1000 < duration) {
      const t = (performance.now() - started) / 1000;
      const sceneIndex = Math.max(0, scenes.findIndex(item => t >= item.start && t < item.end));
      const scene = scenes[sceneIndex] || scenes[3];
      const imageIndex = selectedSceneImageIndexes[sceneIndex] ?? selectedSceneImageIndexes[0];
      const previousImageIndex = selectedSceneImageIndexes[(sceneIndex - 1 + selectedSceneImageIndexes.length) % selectedSceneImageIndexes.length];
      const image = images[imageIndex];
      const local = (t - scene.start) / (scene.end - scene.start);
      ctx.fillStyle = "#07172d";
      ctx.fillRect(0, 0, W, H);
      const ease = local * local * (3 - 2 * local);
      const imageRatio = image.width / image.height;
      // Preserve the complete product artwork and its printed details.
      // Until multiple source photos or real footage are available, use restrained camera motion.
      const maxZoom = imageRatio < 0.82 ? 0.045 : imageRatio > 1.35 ? 0.06 : 0.07;
      // Distinct, gentle camera moves keep repeated photos from feeling like duplicated scenes.
      const motionByStyle = {
        'UGC — demonstração natural': [
          { from: 1.01, to: 1.01 + maxZoom * 1.8, x: -1, y: 0.5 },
          { from: 1.01 + maxZoom * 1.8, to: 1.01, x: 1, y: -0.5 },
          { from: 1.02, to: 1.02 + maxZoom * 1.5, x: 0.5, y: 1 },
          { from: 1.02 + maxZoom * 1.5, to: 1.02, x: -0.5, y: -1 }
        ],
        'POV — experiência em primeira pessoa': [
          { from: 1.015, to: 1.015 + maxZoom * 2, x: 0.7, y: 0.3 },
          { from: 1.015 + maxZoom * 2, to: 1.015, x: -0.7, y: -0.3 },
          { from: 1.02, to: 1.02 + maxZoom * 1.7, x: -0.8, y: 0.4 },
          { from: 1.02 + maxZoom * 1.7, to: 1.02, x: 0.8, y: -0.4 }
        ],
        'Review — análise rápida': [
          { from: 1.025, to: 1.025 + maxZoom * 1.2, x: 0, y: 0 },
          { from: 1.04, to: 1.04 + maxZoom, x: 0.6, y: 0 },
          { from: 1.025 + maxZoom, to: 1.025, x: -0.6, y: 0 },
          { from: 1.03, to: 1.03 + maxZoom, x: 0, y: 0.5 }
        ],
        'Unboxing — abertura e detalhes': [
          { from: 1.015 + maxZoom, to: 1.015, x: 0, y: 0.8 },
          { from: 1.015, to: 1.015 + maxZoom * 1.8, x: -0.8, y: 0 },
          { from: 1.02 + maxZoom, to: 1.02, x: 0.8, y: -0.3 },
          { from: 1.02, to: 1.02 + maxZoom * 1.7, x: 0, y: -0.8 }
        ],
        'Viral — gancho rápido': [
          { from: 1.02, to: 1.02 + maxZoom * 2.2, x: -1, y: 0.4 },
          { from: 1.02 + maxZoom * 2.2, to: 1.02, x: 1, y: -0.4 },
          { from: 1.025, to: 1.025 + maxZoom * 2, x: 0.7, y: 0.7 },
          { from: 1.025 + maxZoom * 2, to: 1.025, x: -0.7, y: -0.7 }
        ],
        'Ads — anúncio comercial': [
          { from: 1.025, to: 1.025 + maxZoom * 1.4, x: 0, y: 0 },
          { from: 1.035, to: 1.035 + maxZoom * 1.1, x: -0.3, y: 0 },
          { from: 1.025 + maxZoom, to: 1.025, x: 0.3, y: 0 },
          { from: 1.03, to: 1.03 + maxZoom * 1.2, x: 0, y: 0.3 }
        ],
        'Vendas — chamada direta': [
          { from: 1.02, to: 1.02 + maxZoom * 1.7, x: -0.5, y: 0 },
          { from: 1.02 + maxZoom * 1.7, to: 1.02, x: 0.5, y: 0 },
          { from: 1.025, to: 1.025 + maxZoom * 1.6, x: 0, y: 0.6 },
          { from: 1.025 + maxZoom * 1.6, to: 1.025, x: 0, y: -0.6 }
        ],
        'Apresentador — oferta direta': [
          { from: 1.015, to: 1.015 + maxZoom * 1.8, x: -0.4, y: 0.3 },
          { from: 1.015 + maxZoom * 1.8, to: 1.015, x: 0.4, y: -0.3 },
          { from: 1.02, to: 1.02 + maxZoom * 1.5, x: 0.4, y: 0.4 },
          { from: 1.02 + maxZoom * 1.5, to: 1.02, x: -0.4, y: -0.4 }
        ]
      };
      const motionPresets = motionByStyle[style] || [
        { from: 1.015, to: 1.015 + maxZoom * 1.7, x: -0.8, y: 0.4 },
        { from: 1.015 + maxZoom * 1.7, to: 1.015, x: 0.8, y: -0.4 },
        { from: 1.02, to: 1.02 + maxZoom * 1.5, x: 0.4, y: 0.8 },
        { from: 1.02 + maxZoom * 1.5, to: 1.02, x: -0.4, y: -0.8 }
      ];
      const motion = motionPresets[sceneIndex] || motionPresets[0];
      const scale = motion.from + (motion.to - motion.from) * ease;
      const imageFrame = { x: 18, y: 160, width: 684, height: 900 };
      // Cover the portrait stage instead of leaving the product as a small square over blurred bars.
      // Contain the entire source image: Shopee artwork often includes product details inside the photo.
      const fit = Math.min(imageFrame.width / image.width, imageFrame.height / image.height);
      const dw = image.width * fit * scale, dh = image.height * fit * scale;
      const panX = Math.sin(local * Math.PI) * Math.min(12, dw * 0.012) * motion.x;
      const panY = Math.sin(local * Math.PI) * Math.min(10, dh * 0.012) * motion.y;
      // Deliberately vary the visible crop between scenes, even when only one product photo exists.
      const sceneAnchorsByStyle = {
        'UGC — demonstração natural': [[0.32,0.48],[0.68,0.52],[0.5,0.36],[0.5,0.64]],
        'POV — experiência em primeira pessoa': [[0.28,0.56],[0.72,0.44],[0.42,0.68],[0.62,0.34]],
        'Review — análise rápida': [[0.5,0.5],[0.28,0.5],[0.72,0.48],[0.5,0.62]],
        'Unboxing — abertura e detalhes': [[0.5,0.35],[0.28,0.5],[0.72,0.5],[0.5,0.68]],
        'Viral — gancho rápido': [[0.28,0.42],[0.72,0.58],[0.38,0.68],[0.64,0.34]],
        'Ads — anúncio comercial': [[0.5,0.5],[0.32,0.48],[0.68,0.52],[0.5,0.5]],
        'Vendas — chamada direta': [[0.38,0.5],[0.62,0.5],[0.5,0.36],[0.5,0.64]],
        'Apresentador — oferta direta': [[0.42,0.48],[0.58,0.52],[0.34,0.62],[0.66,0.38]]
      };
      const sceneAnchors = sceneAnchorsByStyle[style] || sceneAnchorsByStyle['UGC — demonstração natural'];
      const [anchorX, anchorY] = sceneAnchors[sceneIndex] || sceneAnchors[0];
      // Keep the complete product image centered; scene-specific camera motion stays subtle.
      const dx = imageFrame.x + (imageFrame.width - dw) / 2 + panX;
      const dy = imageFrame.y + (imageFrame.height - dh) / 2 + panY;
      const hasDifferentSceneImage = imageIndex !== previousImageIndex;

      const stageGradient = ctx.createLinearGradient(imageFrame.x, imageFrame.y, imageFrame.x + imageFrame.width, imageFrame.y + imageFrame.height);
      stageGradient.addColorStop(0, "#0a1930");
      stageGradient.addColorStop(0.5, "#17395d");
      stageGradient.addColorStop(1, "#071326");
      ctx.fillStyle = stageGradient;
      ctx.fillRect(imageFrame.x, imageFrame.y, imageFrame.width, imageFrame.height);
      // Animated graphic set dressing creates a distinct commercial stage behind the untouched product photo.
      const styleAccents = {
        'UGC — demonstração natural': { shape: 'soft', label: 'CONHEÇA DE PERTO' },
        'POV — experiência em primeira pessoa': { shape: 'orbit', label: 'NA PRÁTICA' },
        'Review — análise rápida': { shape: 'grid', label: 'ANÁLISE VISUAL' },
        'Unboxing — abertura e detalhes': { shape: 'rays', label: 'CADA DETALHE' },
        'Viral — gancho rápido': { shape: 'burst', label: 'OLHA ISSO' },
        'Ads — anúncio comercial': { shape: 'premium', label: 'DESTAQUE' },
        'Vendas — chamada direta': { shape: 'bars', label: 'ESCOLHA INTELIGENTE' },
        'Apresentador — oferta direta': { shape: 'host', label: 'APRESENTAÇÃO' }
      };
      const stageStyle = styleAccents[style] || styleAccents['UGC — demonstração natural'];
      const decorPhase = local * Math.PI * 2 + sceneIndex * 0.8;
      ctx.save();
      ctx.globalAlpha = 0.18;
      ctx.strokeStyle = accent;
      ctx.lineWidth = 3;
      if (stageStyle.shape === 'orbit' || stageStyle.shape === 'premium') {
        for (let ring = 0; ring < 3; ring++) {
          ctx.beginPath();
          ctx.ellipse(360, 610, 220 + ring * 42, 300 + ring * 35, decorPhase * 0.08, 0, Math.PI * 2);
          ctx.stroke();
        }
      } else if (stageStyle.shape === 'grid') {
        for (let x = 58; x < 700; x += 54) {
          ctx.beginPath(); ctx.moveTo(x, 170); ctx.lineTo(x, 1050); ctx.stroke();
        }
        for (let y = 190; y < 1050; y += 54) {
          ctx.beginPath(); ctx.moveTo(22, y); ctx.lineTo(698, y); ctx.stroke();
        }
      } else if (stageStyle.shape === 'rays' || stageStyle.shape === 'burst') {
        for (let ray = 0; ray < 12; ray++) {
          const angle = ray * Math.PI / 6 + decorPhase * 0.12;
          ctx.beginPath();
          ctx.moveTo(360 + Math.cos(angle) * 240, 610 + Math.sin(angle) * 240);
          ctx.lineTo(360 + Math.cos(angle) * 390, 610 + Math.sin(angle) * 390);
          ctx.stroke();
        }
      } else if (stageStyle.shape === 'bars') {
        for (let bar = 0; bar < 13; bar++) {
          const x = 62 + bar * 50;
          const pulse = 0.5 + (Math.sin(decorPhase * 1.35 + bar * 0.62) + 1) * 0.25;
          const height = 100 + pulse * 230;
          ctx.beginPath();
          ctx.moveTo(x, 610 - height / 2);
          ctx.lineTo(x, 610 + height / 2);
          ctx.stroke();
        }
        ctx.globalAlpha = 0.28;
        ctx.lineWidth = 7;
        ctx.beginPath();
        ctx.moveTo(50, 610);
        ctx.lineTo(670, 610);
        ctx.stroke();
      } else if (stageStyle.shape === 'host') {
        const bracketPulse = 0.72 + (Math.sin(decorPhase * 1.2) + 1) * 0.14;
        ctx.globalAlpha = bracketPulse;
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.moveTo(58, 250); ctx.lineTo(58, 410); ctx.lineTo(118, 410);
        ctx.moveTo(662, 250); ctx.lineTo(662, 410); ctx.lineTo(602, 410);
        ctx.moveTo(58, 970); ctx.lineTo(58, 810); ctx.lineTo(118, 810);
        ctx.moveTo(662, 970); ctx.lineTo(662, 810); ctx.lineTo(602, 810);
        ctx.stroke();
        ctx.globalAlpha = 0.22;
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.ellipse(360, 610, 255, 340, 0, 0, Math.PI * 2);
        ctx.stroke();
      } else {
        const drift = Math.sin(decorPhase) * 32;
        ctx.beginPath(); ctx.ellipse(360 + drift, 610, 290, 390, decorPhase * 0.05, 0, Math.PI * 2); ctx.stroke();
      }
      ctx.restore();
      // Animated studio spotlights stay behind the product, preserving its real colors and details.
      const lightPhase = local * Math.PI * 2 + sceneIndex * 0.72;
      const glowX = imageFrame.x + imageFrame.width * (0.5 + Math.sin(lightPhase) * 0.22);
      const glowY = imageFrame.y + imageFrame.height * (0.48 + Math.cos(lightPhase * 0.7) * 0.12);
      const studioGlow = ctx.createRadialGradient(glowX, glowY, 8, glowX, glowY, imageFrame.width * 0.72);
      studioGlow.addColorStop(0, "rgba(86,164,255,0.22)");
      studioGlow.addColorStop(0.48, "rgba(55,112,190,0.09)");
      studioGlow.addColorStop(1, "rgba(7,19,38,0)");
      ctx.fillStyle = studioGlow;
      ctx.fillRect(imageFrame.x, imageFrame.y, imageFrame.width, imageFrame.height);
      const edgePulse = 0.45 + (Math.sin(lightPhase * 1.4) + 1) * 0.16;
      ctx.globalAlpha = edgePulse;
      ctx.fillStyle = accent;
      ctx.fillRect(imageFrame.x, imageFrame.y, 4, imageFrame.height);
      ctx.fillRect(imageFrame.x + imageFrame.width - 4, imageFrame.y, 4, imageFrame.height);
      ctx.globalAlpha = 1;
      ctx.save();
      ctx.beginPath(); ctx.rect(imageFrame.x, imageFrame.y, imageFrame.width, imageFrame.height); ctx.clip();
      const transitionProgress = sceneIndex === 0 || !hasDifferentSceneImage ? 1 : Math.min(1, local / 0.34);
      // Crossfade only when there is a genuinely different source image; avoid ghosting the same photo.
      const transition = transitionProgress * transitionProgress * (3 - 2 * transitionProgress);
      const drawSoftBackdrop = (source, alpha) => {
        const cover = Math.max(imageFrame.width / source.width, imageFrame.height / source.height);
        const bw = source.width * cover * 1.12;
        const bh = source.height * cover * 1.12;
        ctx.globalAlpha = alpha;
        ctx.filter = "blur(24px) brightness(0.48)";
        ctx.drawImage(source, 360 - bw / 2, 610 - bh / 2, bw, bh);
        ctx.filter = "none";
      };
      if (sceneIndex > 0 && transition < 1 && hasDifferentSceneImage) {
        const previous = images[previousImageIndex];
        drawSoftBackdrop(previous, 1 - transition);
      }
      drawSoftBackdrop(image, hasDifferentSceneImage ? transition : 1);
      if (sceneIndex > 0 && transition < 1 && images.length > 1) {
        const previous = images[previousImageIndex];
        const previousFit = Math.max(imageFrame.width / previous.width, imageFrame.height / previous.height);
        const previousScale = 1.04 + (1 - transition) * 0.06;
        const pw = previous.width * previousFit * previousScale;
        const ph = previous.height * previousFit * previousScale;
        ctx.globalAlpha = 1 - transition;
        ctx.drawImage(previous, imageFrame.x + (imageFrame.width - pw) / 2, imageFrame.y + (imageFrame.height - ph) / 2, pw, ph);
      }
      ctx.globalAlpha = 1;
      // Present the source photo as a premium floating product card with subtle 2.5D motion.
      const entrance = Math.min(1, Math.max(0, local / 0.62));
      const entranceEase = entrance * entrance * (3 - 2 * entrance);
      const sceneDirection = sceneIndex % 2 === 0 ? 1 : -1;
      const cardFloat = Math.sin(local * Math.PI * 2) * 11;
      const cardTilt = sceneDirection * (1 - entranceEase) * 0.035 + Math.sin(local * Math.PI * 2) * 0.012;
      const cardScale = 0.86 + entranceEase * 0.14;
      const cardSlideX = sceneDirection * (1 - entranceEase) * 110;
      const cardSlideY = (1 - entranceEase) * 42;
      const cardCx = dx + dw / 2 + cardSlideX;
      const cardCy = dy + dh / 2 + cardFloat + cardSlideY;
      ctx.save();
      ctx.translate(cardCx, cardCy);
      ctx.rotate(cardTilt);
      ctx.scale(cardScale, cardScale);
      ctx.translate(-cardCx, -cardCy);
      ctx.shadowColor = "rgba(0,0,0,0.42)";
      ctx.shadowBlur = 30;
      ctx.shadowOffsetY = 18;
      ctx.fillStyle = "#f8fbff";
      ctx.beginPath();
      ctx.roundRect(dx, dy, dw, dh, 22);
      ctx.fill();
      ctx.shadowColor = "transparent";
      ctx.shadowBlur = 0;
      ctx.shadowOffsetY = 0;
      ctx.save();
      ctx.beginPath();
      ctx.roundRect(dx, dy, dw, dh, 22);
      ctx.clip();
      // Directional reveal gives each still-photo scene a clear commercial entrance.
      const revealWidth = dw * (0.18 + entranceEase * 0.82);
      const revealX = sceneDirection > 0 ? dx : dx + dw - revealWidth;
      ctx.beginPath();
      ctx.rect(revealX, dy, revealWidth, dh);
      ctx.clip();
      ctx.globalAlpha = 0.88 + entranceEase * 0.12;
      ctx.drawImage(image, dx, dy, dw, dh);
      ctx.restore();
      ctx.restore();
      // A moving studio highlight travels across the product card, not across the whole canvas.
      const sweepX = dx - 180 + ((local * 1.8 + sceneIndex * 0.19) % 1) * (dw + 360);
      const sweep = ctx.createLinearGradient(sweepX - 110, 0, sweepX + 110, 0);
      sweep.addColorStop(0, "rgba(255,255,255,0)");
      sweep.addColorStop(0.5, "rgba(255,255,255,0.13)");
      sweep.addColorStop(1, "rgba(255,255,255,0)");
      ctx.save();
      ctx.beginPath();
      ctx.roundRect(dx, dy, dw, dh, 22);
      ctx.clip();
      ctx.globalCompositeOperation = "screen";
      ctx.fillStyle = sweep;
      ctx.fillRect(dx, dy, dw, dh);
      ctx.globalCompositeOperation = "source-over";
      ctx.restore();
      ctx.restore();
      // Thin frame and animated accent line complete the commercial composition.
      ctx.strokeStyle = "rgba(255,255,255,0.22)";
      ctx.lineWidth = 2;
      ctx.strokeRect(imageFrame.x + 1, imageFrame.y + 1, imageFrame.width - 2, imageFrame.height - 2);
      const accentPulse = 0.65 + Math.sin(local * Math.PI * 2) * 0.18;
      ctx.globalAlpha = accentPulse;
      ctx.fillStyle = accent;
      ctx.fillRect(imageFrame.x, imageFrame.y + imageFrame.height - 5, imageFrame.width * (0.22 + local * 0.78), 5);
      ctx.globalAlpha = 1;
      // Short diagonal light-wipe marks each new scene, including videos made from one photo.
      if (sceneIndex > 0 && local < 0.24) {
        const wipeProgress = Math.min(1, Math.max(0, local / 0.24));
        const wipeX = imageFrame.x - 150 + wipeProgress * (imageFrame.width + 300);
        ctx.save();
        ctx.beginPath();
        ctx.rect(imageFrame.x, imageFrame.y, imageFrame.width, imageFrame.height);
        ctx.clip();
        ctx.globalAlpha = (1 - wipeProgress) * 0.42;
        const wipe = ctx.createLinearGradient(wipeX - 72, imageFrame.y, wipeX + 72, imageFrame.y);
        wipe.addColorStop(0, 'rgba(255,255,255,0)');
        wipe.addColorStop(0.5, accent);
        wipe.addColorStop(1, 'rgba(255,255,255,0)');
        ctx.fillStyle = wipe;
        ctx.beginPath();
        ctx.moveTo(wipeX - 70, imageFrame.y);
        ctx.lineTo(wipeX + 70, imageFrame.y);
        ctx.lineTo(wipeX - 90, imageFrame.y + imageFrame.height);
        ctx.lineTo(wipeX - 230, imageFrame.y + imageFrame.height);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }
      const visualLayouts = {
        'UGC — demonstração natural': { top: 'clean', bottom: 'soft', marker: 'UGC' },
        'POV — experiência em primeira pessoa': { top: 'pill', bottom: 'caption', marker: 'POV' },
        'Review — análise rápida': { top: 'review', bottom: 'spec', marker: 'REVIEW' },
        'Unboxing — abertura e detalhes': { top: 'unbox', bottom: 'caption', marker: 'UNBOX' },
        'Viral — gancho rápido': { top: 'viral', bottom: 'viral', marker: 'VIRAL' },
        'Ads — anúncio comercial': { top: 'ad', bottom: 'ad', marker: 'ADS' },
        'Vendas — chamada direta': { top: 'sales', bottom: 'sales', marker: 'OFERTA' },
        'Apresentador — oferta direta': { top: 'host', bottom: 'soft', marker: 'APRESENTA' }
      };
      const layout = visualLayouts[style] || visualLayouts['UGC — demonstração natural'];
      const sceneNumber = String(sceneIndex + 1).padStart(2, '0');
      // Small style-specific kicker adds hierarchy without inventing product specifications.
      ctx.save();
      ctx.globalAlpha = 0.82;
      ctx.fillStyle = accent;
      ctx.font = '800 17px Arial';
      ctx.textAlign = 'center';
      ctx.fillText(stageStyle.label, W / 2, 178);
      // Four-step scene indicator makes the commercial sequence easy to follow.
      const indicatorWidth = 92;
      const indicatorGap = 9;
      const indicatorStart = (W - (indicatorWidth * 4 + indicatorGap * 3)) / 2;
      for (let step = 0; step < 4; step++) {
        const active = step === sceneIndex;
        const completed = step < sceneIndex;
        ctx.globalAlpha = active ? 1 : completed ? 0.78 : 0.32;
        ctx.fillStyle = active || completed ? accent : '#ffffff';
        ctx.beginPath();
        ctx.roundRect(indicatorStart + step * (indicatorWidth + indicatorGap), 190, indicatorWidth, active ? 7 : 5, 3);
        ctx.fill();
      }
      ctx.globalAlpha = 1;
      ctx.textAlign = 'start';
      ctx.restore();
      if (layout.top === 'viral') {
        ctx.fillStyle = accent;
        ctx.fillRect(0, 0, W, 150);
        ctx.fillStyle = '#07172d';
        ctx.font = '900 25px Arial';
        ctx.fillText(layout.marker + '  •  ' + sceneNumber + '/04', 36, 42);
        ctx.fillStyle = '#07172d';
        drawText(ctx, scene.headline, 960, 43);
      } else if (layout.top === 'ad') {
        ctx.fillStyle = '#f4f7fb';
        ctx.fillRect(20, 42, 680, 112);
        ctx.fillStyle = accent;
        ctx.fillRect(20, 42, 12, 112);
        ctx.fillStyle = '#07172d';
        ctx.font = '900 22px Arial';
        ctx.fillText(layout.marker + '  /  ' + sceneNumber, 54, 78);
        drawText(ctx, scene.headline, 960, 43);
      } else if (layout.top === 'review') {
        ctx.fillStyle = '#07172d';
        ctx.fillRect(20, 38, 680, 124);
        ctx.strokeStyle = accent;
        ctx.lineWidth = 3;
        ctx.strokeRect(20, 38, 680, 124);
        ctx.fillStyle = accent;
        ctx.font = '800 20px Arial';
        ctx.fillText('ANÁLISE  ' + sceneNumber + '/04', 48, 72);
        drawText(ctx, scene.headline, 960, 43);
      } else if (layout.top === 'unbox') {
        ctx.fillStyle = accent;
        ctx.beginPath();
        ctx.moveTo(0, 42); ctx.lineTo(700, 42); ctx.lineTo(650, 156); ctx.lineTo(0, 156); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#07172d';
        ctx.font = '900 20px Arial';
        ctx.fillText('UNBOXING  •  ' + sceneNumber, 34, 75);
        drawText(ctx, scene.headline, 960, 43);
      } else if (layout.top === 'sales') {
        ctx.fillStyle = '#07172d';
        ctx.fillRect(0, 36, W, 126);
        ctx.fillStyle = accent;
        ctx.fillRect(0, 36, 18, 126);
        ctx.fillStyle = '#ffffff';
        ctx.font = '900 20px Arial';
        ctx.fillText('CHAMADA DE VENDAS  •  ' + sceneNumber, 44, 70);
        drawText(ctx, scene.headline, 960, 43);
      } else if (layout.top === 'pill') {
        ctx.fillStyle = 'rgba(3,12,28,.9)';
        ctx.beginPath(); ctx.roundRect(28, 48, 664, 92, 24); ctx.fill();
        ctx.fillStyle = accent;
        ctx.font = '900 19px Arial';
        ctx.fillText('PERSPECTIVA  •  ' + sceneNumber, 52, 78);
        drawText(ctx, scene.headline, 960, 43);
      } else {
        ctx.fillStyle = 'rgba(3,12,28,.9)';
        ctx.fillRect(28, 48, 664, 92);
        ctx.fillStyle = accent;
        ctx.fillRect(28, 48, 9, 92);
        ctx.font = '900 20px Arial';
        ctx.fillStyle = accent;
        ctx.fillText(layout.marker + '  •  ' + sceneNumber, 54, 78);
        drawText(ctx, scene.headline, 960, 43);
      }

      const textFade = Math.min(1, Math.max(0, (local - 0.04) / 0.34));
      const textEase = textFade * textFade * (3 - 2 * textFade);
      ctx.save();
      ctx.globalAlpha = textEase;
      ctx.translate(0, (1 - textEase) * 30);
      ctx.translate(W / 2, 0);
      ctx.scale(0.94 + textEase * 0.06, 1);
      ctx.translate(-W / 2, 0);
      ctx.fillStyle = layout.bottom === 'viral' ? accent : 'rgba(3,12,28,.9)';
      if (layout.bottom === 'viral') {
        ctx.fillRect(0, 1118, W, 112);
        ctx.fillStyle = '#07172d';
      } else if (layout.bottom === 'ad') {
        ctx.fillStyle = '#f4f7fb';
        ctx.fillRect(20, 1118, 680, 112);
        ctx.fillStyle = '#07172d';
      } else if (layout.bottom === 'sales') {
        ctx.fillStyle = accent;
        ctx.fillRect(0, 1110, W, 120);
        ctx.fillStyle = '#07172d';
      } else if (layout.bottom === 'spec') {
        ctx.fillStyle = 'rgba(3,12,28,.94)';
        ctx.fillRect(28, 1110, 664, 120);
        ctx.strokeStyle = accent;
        ctx.lineWidth = 2;
        ctx.strokeRect(28, 1110, 664, 120);
        ctx.fillStyle = '#ffffff';
      } else if (layout.bottom === 'caption') {
        ctx.fillStyle = 'rgba(3,12,28,.82)';
        ctx.fillRect(28, 1110, 664, 120);
        ctx.fillStyle = '#ffffff';
      } else {
        ctx.fillStyle = 'rgba(3,12,28,.84)';
        ctx.fillRect(28, 1138, 664, 76);
        ctx.fillStyle = '#dcecff';
      }
      ctx.font = '600 25px Arial';
      const captionLines = limitWrappedLines(ctx, scene.sub, 620, 2);
      const captionText = captionLines.join(' ');
      // Reveal supporting copy progressively, like timed on-screen captions.
      const captionProgress = Math.min(1, Math.max(0, (local - 0.12) / 0.68));
      const visibleChars = Math.max(1, Math.ceil(captionText.length * captionProgress));
      let remainingChars = visibleChars;
      captionLines.forEach((line, i) => {
        const shown = line.slice(0, Math.max(0, Math.min(line.length, remainingChars)));
        if (shown) ctx.fillText(shown, 50, (layout.bottom === 'soft' ? 1170 : 1160) + i * 34);
        remainingChars -= line.length + 1;
      });
      ctx.restore();
      const ctaProgress = Math.min(1, Math.max(0, (local - 0.12) / 0.7));
      // Give the closing call-to-action a polished animated progress rail.
      ctx.save();
      ctx.globalAlpha = 0.38;
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.roundRect(28, 1218, 664, 10, 5);
      ctx.fill();
      ctx.globalAlpha = 0.72 + ctaProgress * 0.28;
      ctx.fillStyle = accent;
      ctx.beginPath();
      ctx.roundRect(28, 1218, Math.max(8, 664 * ctaProgress), 10, 5);
      ctx.fill();
      if (ctaProgress > 0.02) {
        const pulse = 0.72 + (Math.sin(local * Math.PI * 8) + 1) * 0.14;
        ctx.globalAlpha = pulse;
        ctx.shadowColor = accent;
        ctx.shadowBlur = 16;
        ctx.beginPath();
        ctx.arc(28 + 664 * ctaProgress, 1223, 7, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
      reportProgress(Math.min(65, Math.round(t / duration * 65)));
      await wait(33);
    }
    stopRecorder();
    await stoppedWithTimeout;
  } catch (error) {
    if (recorder.state !== "inactive") {
      try {
        stopRecorder();
        // Wait for the recorder to settle before releasing its stream and audio context.
        await stoppedWithTimeout.catch(() => {});
      } catch {}
    }
    recordingStream.getTracks().forEach(track => track.stop());
    if (audioContext) await audioContext.close().catch(() => {});
    pendingAudioSources.forEach(source => { try { source.buffer = null; } catch {} });
    pendingAudioSources.length = 0;
    images.length = 0;
    chunks.length = 0;
    throw error;
  }
  recordingStream.getTracks().forEach(track => track.stop());
  if (audioContext) await audioContext.close().catch(() => {});
  // Release decoded audio and source image references before MP4 encoding,
  // which can otherwise overlap large media buffers on mobile devices.
  pendingAudioSources.forEach(source => { try { source.buffer = null; } catch {} });
  pendingAudioSources.length = 0;
  images.length = 0;

  let webm = new Blob(chunks, { type: "video/webm" });
  chunks.length = 0;
  if (!webm.size) throw new Error("O navegador não gerou o arquivo de vídeo.");

  if (previewOnly) { reportProgress(100); return webm; }

  reportProgress(66);
  const ffmpeg = new FFmpeg();
  let loaded = false;
  let outputData = null;
  let workerBlobURL = null;
  try {
    ffmpeg.on("progress", ({ progress }) => reportProgress(68 + Math.round(Math.max(0, Math.min(1, progress)) * 30)));
    const packageBase = "https://cdn.jsdelivr.net/npm/@ffmpeg/ffmpeg@0.12.10/dist/esm";
    const coreBase = "https://cdn.jsdelivr.net/npm/@ffmpeg/core@0.12.6/dist/esm";
    try {
      await withTimeout(async () => {
        const workerModuleURL = packageBase + "/worker.js";
        const workerResponse = await fetch(workerModuleURL, { mode: "cors", cache: "force-cache" });
        if (!workerResponse.ok) throw new Error("Não foi possível baixar o módulo de conversão (HTTP " + workerResponse.status + ").");
        let workerSource = await workerResponse.text();
        if (!workerSource.trim()) throw new Error("O módulo de conversão veio vazio.");
        // A module worker created from a Blob cannot resolve relative imports.
        // Rewrite the FFmpeg package's relative module paths to its pinned CDN URLs.
        workerSource = workerSource.replace(/(["'])(\.\.?\/[^"']+)\1/g, (_, quote, specifier) => quote + new URL(specifier, workerModuleURL).href + quote);
        workerBlobURL = URL.createObjectURL(new Blob([workerSource], { type: "text/javascript" }));
        await ffmpeg.load({
          classWorkerURL: workerBlobURL,
          coreURL: await toBlobURL(coreBase + "/ffmpeg-core.js", "text/javascript"),
          wasmURL: await toBlobURL(coreBase + "/ffmpeg-core.wasm", "application/wasm")
        });
      }, 180000, "O motor MP4 demorou mais de 3 minutos para carregar. Verifique a conexão e tente novamente.");
      loaded = true;
      if (workerBlobURL) { URL.revokeObjectURL(workerBlobURL); workerBlobURL = null; }
      reportProgress(68);
    } catch (error) {
      throw new Error("O motor MP4 não conseguiu carregar. Verifique a conexão e tente novamente. Detalhe: " + (error?.message || "falha ao iniciar FFmpeg"));
    }

    let inputBytes = await fetchFile(webm);
    if (!inputBytes?.length) throw new Error("Não foi possível preparar o vídeo para conversão. Gere a gravação novamente.");
    await ffmpeg.writeFile("input.webm", inputBytes);
    inputBytes = null;
    webm = null;
    const hasAudio = audioEnabled;
    const args = ["-i", "input.webm", "-map", "0:v:0", "-map", "0:a:0?", "-c:v", "libx264", "-preset", "superfast", "-profile:v", "baseline", "-level", "3.1", "-pix_fmt", "yuv420p", "-tag:v", "avc1", "-r", "30", "-movflags", "+faststart"];
    if (quality === "light") args.push("-vf", "scale=540:960:flags=lanczos", "-crf", "28"); else args.push("-crf", "22");
    if (hasAudio) args.push("-c:a", "aac", "-b:a", quality === "light" ? "96k" : "128k", "-t", duration.toFixed(2)); else args.push("-an");
    args.push("output.mp4");
    const exitCode = await withTimeout(
      () => ffmpeg.exec(args),
      180000,
      "A conversão do MP4 demorou demais. Tente novamente com vídeo mais curto ou qualidade leve."
    );
    if (exitCode !== 0) throw new Error("A conversão para MP4 falhou. Tente novamente com uma imagem menor.");
    outputData = await withTimeout(
      () => ffmpeg.readFile("output.mp4"),
      30000,
      "A leitura do MP4 final demorou demais. Tente gerar o vídeo novamente."
    );
    if (!outputData?.length || outputData.length < 1024) throw new Error("A conversão terminou sem gerar um arquivo MP4 válido ou completo.");
    const isMp4 = outputData.length >= 12 && outputData[4] === 0x66 && outputData[5] === 0x74 && outputData[6] === 0x79 && outputData[7] === 0x70;
    if (!isMp4) throw new Error("O arquivo exportado não passou na verificação MP4. Tente gerar novamente.");
    const output = new Blob([outputData], { type: "video/mp4" });
    outputData = null;
    reportProgress(100);
    return output;
  } catch (error) {
    if (error instanceof Error) throw error;
    throw new Error("Não foi possível concluir a conversão para MP4.");
  } finally {
    // Drop the source Blob and recorder chunks on every success or failure path.
    webm = null;
    outputData = null;
    chunks.length = 0;
    if (loaded) {
      try { await ffmpeg.deleteFile("input.webm"); } catch {}
      try { await ffmpeg.deleteFile("output.mp4"); } catch {}
    }
    try { ffmpeg.terminate(); } catch {}
    if (workerBlobURL) URL.revokeObjectURL(workerBlobURL);
  }
}
