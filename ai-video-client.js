/**
 * Cliente da Edge Function do motor generativo próprio.
 *
 * O cliente usa a sessão do Supabase já autenticada no navegador. Não guarda
 * service-role key e não chama serviços hospedados de geração de terceiros.
 * A chave de ativação permanece desligada até o worker GPU real ser validado.
 */

const FUNCTION_NAME = "ai-video-jobs";
const JOB_STATES = new Set([
  "queued", "preparing", "generating", "compositing", "completed", "failed", "cancelled"
]);

function configured() {
  return typeof window !== "undefined" &&
    window.ROBO_AI_VIDEO_CONFIG?.enabled === true;
}

function validateClient(client) {
  if (!client?.functions?.invoke) {
    throw new Error("A conexão autenticada do Supabase não está disponível.");
  }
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
    const duration = Number(scene.durationSeconds);
    if (!Number.isInteger(duration) || duration < 2 || duration > 10) {
      throw new Error("Cada cena deve ter duração entre 2 e 10 segundos.");
    }
  }
}

async function invoke(client, path, options = {}) {
  validateClient(client);
  if (!configured()) {
    throw new Error("O motor generativo próprio ainda não está conectado. A geração realista será habilitada quando o worker GPU do projeto estiver implantado e validado.");
  }
  const { data, error } = await client.functions.invoke(FUNCTION_NAME + path, {
    method: options.method || "GET",
    ...(options.body === undefined ? {} : { body: options.body })
  });
  if (error) {
    let detail = error.message || "O motor de IA não conseguiu processar a solicitação.";
    try {
      const payload = await error.context?.json?.();
      if (typeof payload?.error === "string") detail = payload.error;
      else if (typeof payload?.message === "string") detail = payload.message;
    } catch { /* Keep the safe SDK error message. */ }
    throw new Error(detail);
  }
  if (!data || typeof data !== "object") {
    throw new Error("O servidor retornou uma resposta inválida.");
  }
  return data;
}

/**
 * Cria trabalho. A Edge Function valida a sessão, plano e entrada no servidor.
 * A referência de imagem deve ser uma URL acessível ao worker e aprovada para uso.
 */
export async function createAiVideoJob(client, input) {
  validateRequest(input);
  const data = await invoke(client, "/jobs", {
    method: "POST",
    body: {
      product: {
        name: input.product.name,
        imageUrl: input.product.imageUrl || null,
        notes: input.product.notes || ""
      },
      format: "9:16",
      style: input.style || "UGC",
      scenes: input.scenes.map(scene => ({
        prompt: scene.prompt.trim(),
        durationSeconds: Number(scene.durationSeconds),
        referenceImageUrl: scene.referenceImageUrl || input.product.imageUrl || null
      }))
    }
  });
  if (!data.jobId || typeof data.jobId !== "string") {
    throw new Error("O servidor não retornou um identificador válido para a geração.");
  }
  return data;
}

export async function getAiVideoJob(client, jobId) {
  if (typeof jobId !== "string" || !jobId.trim()) throw new Error("Identificador de geração inválido.");
  const data = await invoke(client, "/jobs/" + encodeURIComponent(jobId));
  if (!JOB_STATES.has(data.status)) throw new Error("O servidor retornou um estado de geração desconhecido.");
  return data;
}

export async function cancelAiVideoJob(client, jobId) {
  if (typeof jobId !== "string" || !jobId.trim()) throw new Error("Identificador de geração inválido.");
  return invoke(client, "/jobs/" + encodeURIComponent(jobId) + "/cancel", {
    method: "POST",
    body: {}
  });
}
