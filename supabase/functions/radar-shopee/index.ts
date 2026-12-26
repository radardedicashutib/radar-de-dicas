import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { withSupabase } from "jsr:@supabase/server@^1";

const SHOPEE_ENDPOINT =
  "https://open-api.affiliate.shopee.com.br/graphql";

const corsHeaders = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers":
    "authorization, x-client-info, apikey, content-type, x-supabase-api-version",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Vary": "Origin",
};

const encoder = new TextEncoder();

function json(body: Record<string, unknown>, status = 200) {
  return Response.json(body, { status, headers: corsHeaders });
}

function toNumber(value: unknown): number | null {
  if (typeof value === "number" && Number.isFinite(value)) return value;
  if (typeof value === "string" && value.trim() !== "") {
    const result = Number(value);
    return Number.isFinite(result) ? result : null;
  }
  return null;
}

function toStringValue(value: unknown): string | null {
  return typeof value === "string" && value.length > 0 ? value : null;
}

async function createSignature(
  appId: string,
  timestamp: number,
  payload: string,
  secret: string,
): Promise<string> {
  const message = `${appId}${timestamp}${payload}${secret}`;
  const hash = await crypto.subtle.digest(
    "SHA-256",
    encoder.encode(message),
  );

  return Array.from(new Uint8Array(hash))
    .map((byte) => byte.toString(16).padStart(2, "0"))
    .join("");
}

function allowedShopeeHost(host: string): boolean {
  return (
    host === "shopee.com.br" ||
    host.endsWith(".shopee.com.br") ||
    host === "s.shopee.co" ||
    host === "s.shopee.com.br" ||
    host === "shope.ee" ||
    host === "shp.ee" ||
    host.endsWith(".shp.ee")
  );
}

async function resolveShopeeUrl(input: string): Promise<string> {
  let current = new URL(input);

  if (!["http:", "https:"].includes(current.protocol) ||
      !allowedShopeeHost(current.hostname)) {
    throw new Error("Link não reconhecido como link da Shopee.");
  }

  for (let i = 0; i < 6; i++) {
    const response = await fetch(current.toString(), {
      method: "GET",
      redirect: "manual",
      headers: { "User-Agent": "Mozilla/5.0" },
      signal: AbortSignal.timeout(10000),
    });

    if ([301, 302, 303, 307, 308].includes(response.status)) {
      const location = response.headers.get("location");
      if (!location) break;

      const next = new URL(location, current);

      if (!["http:", "https:"].includes(next.protocol) ||
          !allowedShopeeHost(next.hostname)) {
        throw new Error("Redirecionamento para endereço não permitido.");
      }

      current = next;
      continue;
    }

    break;
  }

  return current.toString();
}

function extractProductIds(url: string) {
  const parsed = new URL(url);

  const shopQuery = parsed.searchParams.get("shopid") ??
    parsed.searchParams.get("shopId");

  const itemQuery = parsed.searchParams.get("itemid") ??
    parsed.searchParams.get("itemId");

  if (shopQuery && itemQuery) {
    return { shopId: shopQuery, itemId: itemQuery };
  }

  const patterns = [
    /\/product\/(\d+)\/(\d+)/i,
    /-i\.(\d+)\.(\d+)/i,
    /\/opaanlp\/(\d+)\/(\d+)/i,
  ];

  for (const pattern of patterns) {
    const match = url.match(pattern);
    if (match) {
      return { shopId: match[1], itemId: match[2] };
    }
  }

  return null;
}

function normalizeProducts(nodes: Record<string, unknown>[]) {
  return nodes.map((item) => ({
    itemId: item.itemId ?? null,
    name: toStringValue(item.productName),
    productLink: toStringValue(item.productLink),
    affiliateLink: toStringValue(item.offerLink),
    image: toStringValue(item.imageUrl),
    priceMin: toNumber(item.priceMin),
    priceMax: toNumber(item.priceMax),
    discountRate: toNumber(item.priceDiscountRate),
    sales: toNumber(item.sales),
    rating: toNumber(item.ratingStar),
    commissionRate: toNumber(item.commissionRate),
    sellerCommissionRate: toNumber(item.sellerCommissionRate),
    shopeeCommissionRate: toNumber(item.shopeeCommissionRate),
    commission: toNumber(item.commission),
    shopId: item.shopId ?? null,
    shop: toStringValue(item.shopName),
    shopType: item.shopType ?? null,
  }));
}

const handleRequest = withSupabase(
    { auth: "user" },
    async (req, ctx) => {
      if (req.method !== "POST") {
        return json({ error: "Método não permitido." }, 405);
      }

      const appId = Deno.env.get("SHOPEE_APP_ID");
      const secret = Deno.env.get("SHOPEE_APP_SECRET");

      if (!appId || !secret) {
        return json({
          error: "Credenciais da Shopee não configuradas no servidor.",
        }, 500);
      }

      if (!(req.headers.get("Content-Type") ?? "")
        .toLowerCase().includes("application/json")) {
        return json({ error: "Envie os dados no formato JSON." }, 415);
      }

      let input: Record<string, unknown>;

      try {
        const body: unknown = await req.json();

        if (typeof body !== "object" || body === null ||
            Array.isArray(body)) {
          return json({ error: "Dados inválidos." }, 400);
        }

        input = body as Record<string, unknown>;
      } catch {
        return json({ error: "JSON inválido." }, 400);
      }

      const action = typeof input.action === "string"
        ? input.action.trim().toLowerCase()
        : typeof input.mode === "string"
        ? input.mode.trim().toLowerCase()
        : "";

      const detailActions = new Set([
        "product_detail",
        "product_details",
        "fetch_product",
      ]);

      let keyword = typeof input.keyword === "string"
        ? input.keyword.trim()
        : "";

      const rawProductUrl = [
        input.url,
        input.product_url,
        input.productUrl,
        input.link,
      ].find((value) => typeof value === "string" && value.trim()) as
        | string
        | undefined;

      let shopId: string | null = null;
      let itemId: string | null = null;
      let resolvedUrl: string | null = null;

      if (rawProductUrl) {
        try {
          resolvedUrl = await resolveShopeeUrl(rawProductUrl.trim());
          const ids = extractProductIds(resolvedUrl);

          if (!ids) {
            return json({
              error: "Não consegui identificar o código do produto nesse link.",
            }, 400);
          }

          shopId = ids.shopId;
          itemId = ids.itemId;
        } catch (error) {
          return json({
            error: error instanceof Error
              ? error.message
              : "Não foi possível interpretar o link.",
          }, 400);
        }
      }

      if (detailActions.has(action) && !rawProductUrl && !itemId) {
        return json({
          error: "A ação product_detail precisa receber a URL do produto da Shopee.",
        }, 400);
      }

      if (!keyword && !itemId) {
        return json({
          error: "Informe uma palavra-chave ou um link de produto da Shopee.",
        }, 400);
      }

      if (keyword.length > 100) {
        return json({ error: "Palavra-chave muito longa." }, 400);
      }

      const page = input.page === undefined ? 1 : input.page;
      const limit = input.limit === undefined ? 20 : input.limit;

      if (typeof page !== "number" || !Number.isInteger(page) ||
          page < 1 || page > 1000) {
        return json({ error: "Página inválida." }, 400);
      }

      if (typeof limit !== "number" || !Number.isInteger(limit) ||
          limit < 1 || limit > 50) {
        return json({ error: "Limite inválido. Use de 1 a 50." }, 400);
      }

      const query = `
        query ProductOffer(
          $keyword: String
          $shopId: Int64
          $itemId: Int64
          $listType: Int
          $sortType: Int
          $page: Int
          $limit: Int
        ) {
          productOfferV2(
            keyword: $keyword
            shopId: $shopId
            itemId: $itemId
            listType: $listType
            sortType: $sortType
            page: $page
            limit: $limit
          ) {
            nodes {
              itemId
              productName
              productLink
              offerLink
              imageUrl
              priceMin
              priceMax
              priceDiscountRate
              sales
              ratingStar
              commissionRate
              sellerCommissionRate
              shopeeCommissionRate
              commission
              shopId
              shopName
              shopType
            }
            pageInfo {
              page
              limit
              hasNextPage
            }
          }
        }
      `;

      const payload = JSON.stringify({
        query,
        variables: {
          keyword: keyword || null,
          shopId,
          itemId,
          listType: 1,
          sortType: 2,
          page,
          limit,
        },
      });

      const timestamp = Math.floor(Date.now() / 1000);

      try {
        const signature = await createSignature(
          appId,
          timestamp,
          payload,
          secret,
        );

        const authorization =
          `SHA256 Credential=${appId}, Timestamp=${timestamp}, Signature=${signature}`;

        const response = await fetch(SHOPEE_ENDPOINT, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": authorization,
          },
          body: payload,
          signal: AbortSignal.timeout(20000),
        });

        if (!response.ok) {
          return json({
            error: "Falha na comunicação com a Shopee.",
            status: response.status,
          }, 502);
        }

        const result = await response.json();

        if (result.errors?.length) {
          return json({
            error: "A Shopee retornou um erro na consulta.",
            details: result.errors.map(
              (item: { message?: string }) =>
                item.message ?? "Erro GraphQL",
            ),
          }, 502);
        }

        const offer = result.data?.productOfferV2;

        if (!offer || !Array.isArray(offer.nodes)) {
          return json({
            error: "Resposta da Shopee em formato inesperado.",
          }, 502);
        }

        const products = normalizeProducts(offer.nodes);

        if (itemId && products.length === 0) {
          return json({
            success: false,
            action: "product_detail",
            error: "A API de afiliados da Shopee não retornou detalhes para esse produto. Verifique se o link é válido e se o produto está disponível na API.",
            resolvedUrl,
            shopId,
            itemId,
            products: [],
          }, 404);
        }

        const product = itemId ? products[0] : null;

        return json({
          success: true,
          action: itemId ? "product_detail" : "search",
          source: "Shopee Affiliate API",
          searchType: itemId ? "product_url" : "keyword",
          keyword: keyword || null,
          resolvedUrl,
          shopId,
          itemId,
          page,
          limit,
          total: products.length,
          pageInfo: offer.pageInfo ?? null,
          // Compatibilidade: o cadastro por link lê `product`; a busca comum lê `products`.
          product,
          item: product,
          products,
        });
      } catch (error) {
        const timeoutError =
          error instanceof Error && error.name === "TimeoutError";

        return json({
          error: timeoutError
            ? "A Shopee demorou demais para responder."
            : "Erro interno ao consultar a Shopee.",
        }, timeoutError ? 504 : 500);
      }
    },
);

export default {
  async fetch(req: Request, ctx: Parameters<typeof handleRequest>[1]) {
    if (req.method === "OPTIONS") {
      return new Response("ok", { headers: corsHeaders });
    }

    try {
      const response = await handleRequest(req, ctx);
      const headers = new Headers(response.headers);
      for (const [name, value] of Object.entries(corsHeaders)) {
        headers.set(name, value);
      }
      return new Response(response.body, {
        status: response.status,
        statusText: response.statusText,
        headers,
      });
    } catch {
      return Response.json(
        { error: "Erro interno ao consultar a Shopee." },
        { status: 500, headers: corsHeaders },
      );
    }
  },
};

