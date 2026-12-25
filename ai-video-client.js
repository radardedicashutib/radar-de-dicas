/**
 * Cliente do futuro motor generativo próprio.
 *
 * Contrato reservado para um backend do projeto no mesmo domínio.
 * Não chama SaaS/API de geração de terceiros e não substitui video-engine.js.
 * Enquanto o backend GPU não estiver implantado, as chamadas falham de forma
 * explícita: nenhuma animação Canvas é apresentada como vídeo generativo.
 */

const API_BASE = "/api/ai-video/v1";
const JOB_STATES = new Set([
  "queued", "preparing", "generating", "compositing", "completed", "failed", "cancelled"
]);

function configured() {
  return typeof window !== "undefined" &&
    window.ROBO_AI_VIDEO_CONFIG?.enabled === true;
}

function validateRequest(input) {
  if (!input || typeof input !== "object") throw new Error("Pedido de geração inválido.");
  if (!input.product || typeof input.product !== "object") throw new Error("Os dados do produto são obrigatórios.");
  if (!input.product.name || typeof input.product.name !== "string") throw new Error("O produto precisa ter um nome.");
  if (!Array.isArray(input.scenes) || input.scenes.length < 1 || input.scenes.length > 8) {
    throw new Error("Informe entre 1 e 8 cenas para a geração.");
  }
  for (const scene of input.scenes) {
    if (!scene || typeof scene.prompt !== "string" || !scene.prompt.trim()) {
      throw new Error("Cada cena precisa de uma descrição visual.");
    }
  }
}

async function request(path, options = {}) {
  if (!configured()) {
    throw new Error("O motor generativo próprio ainda não está conectado. A geração realista será habilitada quando o worker GPU do projeto estiver implantado.");
  }
  const response = await fetch(API_BASE + path, {
    ...options,
    credentials: "same-origin",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {})
    }
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.message || "O motor de IA não conseguiu processar a solicitação.");
  }
  return data;
}

/**
 * Cria trabalho de vídeo. Imagens devem ser referências temporárias autorizadas
 * pelo backend; não enviar credenciais ou URLs privadas de origem no prompt.
 */
export async function createAiVideoJob(input) {
  validateRequest(input);
  const data = await request("/jobs", {
    method: "POST",
    body: JSON.stringify({
      product: {
        name: input.product.name,
        imageUrl: input.product.imageUrl || null,
        notes: input.product.notes || ""
      },
      format: "9:16",
      style: input.style || "UGC",
      scenes: input.scenes.map(scene => ({
        prompt: scene.prompt.trim(),
        durationSeconds: Math.max(2, Math.min(10, Number(scene.durationSeconds) || 5)),
        referenceImageUrl: scene.referenceImageUrl || input.product.imageUrl || null
      }))
    })
  });
  if (!data.jobId || typeof data.jobId !== "string") {
    throw new Error("O servidor não retornou um identificador válido para a geração.");
  }
  return data;
}

export async function getAiVideoJob(jobId) {
  if (typeof jobId !== "string" || !jobId.trim()) throw new Error("Identificador de geração inválido.");
  const data = await request("/jobs/" + encodeURIComponent(jobId));
  if (!JOB_STATES.has(data.status)) throw new Error("O servidor retornou um estado de geração desconhecido.");
  return data;
}

export async function cancelAiVideoJob(jobId) {
  if (typeof jobId !== "string" || !jobId.trim()) throw new Error("Identificador de geração inválido.");
  return request("/jobs/" + encodeURIComponent(jobId) + "/cancel", { method: "POST", body: "{}" });
}
