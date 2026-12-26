import "jsr:@supabase/functions-js/edge-runtime.d.ts";

const corsHeaders = {
  "Access-Control-Allow-Origin": "https://genivalelias326-hue.github.io",
  "Access-Control-Allow-Headers":
    "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Vary": "Origin",
};

type JsonObject = Record<string, unknown>;

function json(body: JsonObject, status = 200): Response {
  return Response.json(body, { status, headers: corsHeaders });
}

function isObject(value: unknown): value is JsonObject {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function errorMessage(value: unknown): string {
  return value instanceof Error ? value.message : "Erro interno.";
}

async function safeJob(row: JsonObject, supabaseUrl: string, serviceKey: string): Promise<JsonObject> {
  let result: JsonObject | null = null;
  if (row.status === "completed" && typeof row.result_storage_path === "string") {
    const path = row.result_storage_path.split("/").map(encodeURIComponent).join("/");
    const signedResponse = await fetch(`${supabaseUrl}/storage/v1/object/sign/ai-video-results/${path}`, {
      method: "POST",
      headers: { apikey: serviceKey, authorization: `Bearer ${serviceKey}`, "content-type": "application/json" },
      body: JSON.stringify({ expiresIn: 300 }),
      signal: AbortSignal.timeout(10000),
    });
    if (signedResponse.ok) {
      const signed = await signedResponse.json();
      if (typeof signed?.signedURL === "string") {
        result = { downloadUrl: new URL(signed.signedURL, supabaseUrl).toString(), expiresIn: 300 };
      }
    }
  }
  return {
    jobId: row.id, status: row.status, progress: row.progress,
    message: row.message, result, error: row.error_code,
    createdAt: row.created_at, updatedAt: row.updated_at,
  };
}

async function handle(req: Request): Promise<Response> {
  if (req.method === "OPTIONS") return new Response("ok", { headers: corsHeaders });

  const supabaseUrl = Deno.env.get("SUPABASE_URL");
  const anonKey = Deno.env.get("SUPABASE_ANON_KEY");
  const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  if (!supabaseUrl || !anonKey || !serviceKey) {
    return json({ error: "Configuração do Supabase incompleta no servidor." }, 500);
  }

  const authorization = req.headers.get("authorization") ?? "";
  const token = authorization.match(/^Bearer\s+(.+)$/i)?.[1];
  if (!token) return json({ error: "Faça login para continuar." }, 401);

  // Resolve the caller from Supabase Auth. Never trust a user ID from the body.
  const authResponse = await fetch(`${supabaseUrl}/auth/v1/user`, {
    headers: { apikey: anonKey, authorization: `Bearer ${token}` },
    signal: AbortSignal.timeout(10000),
  });
  if (!authResponse.ok) return json({ error: "Sessão inválida ou expirada." }, 401);
  const user = await authResponse.json();
  if (typeof user?.id !== "string") return json({ error: "Sessão inválida." }, 401);

  // Revalidate the existing plan rules on the server; browser state is not authorization.
  let hasAccess = user.id === "df77bfd4-2f65-4026-9b79-26224bc128ea";
  const rpcHeaders = {
    apikey: anonKey,
    authorization: `Bearer ${token}`,
    "content-type": "application/json",
  };
  if (!hasAccess) {
    try {
      const paid = await fetch(`${supabaseUrl}/rest/v1/rpc/radar_is_paid_member`, {
        method: "POST", headers: rpcHeaders,
        body: JSON.stringify({ p_user: user.id }),
        signal: AbortSignal.timeout(10000),
      });
      if (paid.ok) hasAccess = (await paid.json()) === true;
    } catch { /* Continue to the trial check. */ }
  }
  if (!hasAccess) {
    try {
      const trial = await fetch(`${supabaseUrl}/rest/v1/rpc/radar_verificar_teste_cpf`, {
        method: "POST", headers: rpcHeaders, body: "{}",
        signal: AbortSignal.timeout(10000),
      });
      if (trial.ok) {
        const value = await trial.json();
        hasAccess = value?.ativo === true;
      }
    } catch { /* Access remains denied. */ }
  }
  if (!hasAccess) {
    return json({ error: "Seu plano não está ativo. Escolha um plano para liberar a criação de vídeos." }, 403);
  }

  const restHeaders = {
    apikey: serviceKey,
    authorization: `Bearer ${serviceKey}`,
    "content-type": "application/json",
  };
  const url = new URL(req.url);
  const segments = url.pathname.split("/").filter(Boolean);
  const jobsIndex = segments.lastIndexOf("jobs");
  const jobId = jobsIndex >= 0 ? segments[jobsIndex + 1] : undefined;
  const isJobsCollection = jobsIndex === segments.length - 1;
  const isJobResource = jobsIndex >= 0 && segments.length === jobsIndex + 2 &&
    typeof jobId === "string" && jobId.length > 0;
  const isCancelResource = jobsIndex >= 0 && segments.length === jobsIndex + 3 &&
    typeof jobId === "string" && jobId.length > 0 && segments.at(-1) === "cancel";

  if (req.method === "POST" && isJobsCollection) {
    if (!(req.headers.get("content-type") ?? "").toLowerCase().includes("application/json")) {
      return json({ error: "Envie os dados no formato JSON." }, 415);
    }
    let body: unknown;
    try { body = await req.json(); } catch { return json({ error: "JSON inválido." }, 400); }
    if (!isObject(body) || !isObject(body.product) || !Array.isArray(body.scenes)) {
      return json({ error: "Informe produto e cenas para criar o vídeo." }, 400);
    }
    const styles = new Set(["UGC", "POV", "Review", "Unboxing", "Viral", "Ads", "Vendas", "Apresentador"]);
    if (body.format !== "9:16" || typeof body.style !== "string" || !styles.has(body.style)) {
      return json({ error: "Formato ou estilo inválido." }, 400);
    }
    if (body.scenes.length < 1 || body.scenes.length > 8) {
      return json({ error: "O vídeo deve ter de 1 a 8 cenas." }, 400);
    }
    const productName = body.product.name;
    if (typeof productName !== "string" || !productName.trim() || productName.length > 180) {
      return json({ error: "Nome do produto inválido." }, 400);
    }
    for (const scene of body.scenes) {
      if (!isObject(scene) || typeof scene.prompt !== "string" ||
          !scene.prompt.trim() || scene.prompt.length > 2000 ||
          typeof scene.durationSeconds !== "number" ||
          !Number.isInteger(scene.durationSeconds) ||
          scene.durationSeconds < 2 || scene.durationSeconds > 10) {
        return json({ error: "Há uma cena com descrição ou duração inválida." }, 400);
      }
    }

    // Persist the exact snake_case contract consumed by ai-worker/scene_generator.py.
    const payload = {
      product: {
        name: productName.trim(),
        image_url: typeof body.product.imageUrl === "string" ? body.product.imageUrl : null,
        notes: typeof body.product.notes === "string" ? body.product.notes.slice(0, 1000) : "",
      },
      format: "9:16",
      style: body.style,
      scenes: body.scenes.map((scene: JsonObject) => ({
        prompt: (scene.prompt as string).trim(),
        duration_seconds: scene.durationSeconds,
        reference_image_url: typeof scene.referenceImageUrl === "string"
          ? scene.referenceImageUrl
          : null,
      })),
    };

    const insertResponse = await fetch(`${supabaseUrl}/rest/v1/ai_video_jobs?select=id,status,progress,message,created_at,updated_at`, {
      method: "POST",
      headers: { ...restHeaders, Prefer: "return=representation" },
      body: JSON.stringify({
        user_id: user.id,
        format: "9:16",
        style: body.style,
        scene_count: payload.scenes.length,
        input_payload: payload,
      }),
      signal: AbortSignal.timeout(15000),
    });
    if (!insertResponse.ok) {
      return json({ error: "Não foi possível registrar o trabalho de vídeo." }, 502);
    }
    const rows = await insertResponse.json();
    const row = rows?.[0];
    if (!row) return json({ error: "O trabalho não foi confirmado pelo banco." }, 502);
    return json({ jobId: row.id, status: row.status }, 202);
  }

  if (req.method === "GET" && isJobResource) {
    const response = await fetch(
      `${supabaseUrl}/rest/v1/ai_video_jobs?id=eq.${encodeURIComponent(jobId)}&user_id=eq.${encodeURIComponent(user.id)}&select=id,status,progress,message,result_storage_path,error_code,created_at,updated_at`,
      { headers: restHeaders, signal: AbortSignal.timeout(10000) },
    );
    if (!response.ok) return json({ error: "Falha ao consultar o trabalho." }, 502);
    const rows = await response.json();
    if (!rows?.[0]) return json({ error: "Trabalho não encontrado." }, 404);
    return json(await safeJob(rows[0], supabaseUrl, serviceKey));
  }

  if (req.method === "POST" && isCancelResource) {
    const response = await fetch(
      `${supabaseUrl}/rest/v1/ai_video_jobs?id=eq.${encodeURIComponent(jobId)}&user_id=eq.${encodeURIComponent(user.id)}&status=in.(queued,preparing)&select=id,status`,
      {
        method: "PATCH",
        headers: { ...restHeaders, Prefer: "return=representation" },
        body: JSON.stringify({
          status: "cancelled",
          message: "Trabalho cancelado pelo usuário.",
          finished_at: new Date().toISOString(),
        }),
        signal: AbortSignal.timeout(10000),
      },
    );
    if (!response.ok) return json({ error: "Falha ao cancelar o trabalho." }, 502);
    const rows = await response.json();
    if (!rows?.[0]) {
      return json({ error: "Trabalho não encontrado ou já está em processamento/concluído." }, 409);
    }
    return json({ jobId: rows[0].id, status: rows[0].status });
  }

  return json({ error: "Rota ou método não permitido." }, 405);
}

Deno.serve(async (req: Request) => {
  try {
    return await handle(req);
  } catch (error) {
    console.error("ai-video-jobs request failed:", errorMessage(error));
    return json({ error: "Erro interno ao processar a solicitação." }, 500);
  }
});
