# Contrato HTTP do motor generativo próprio

Este contrato é para o backend e worker GPU operados pelo projeto. O navegador fala somente com o backend do mesmo domínio. Não há integração com API SaaS de vídeo.

## Prefixo

`/api/ai-video/v1`

Todas as rotas exigem sessão autenticada e autorização de uso do plano. O backend deve verificar a propriedade do trabalho em cada leitura, cancelamento e download. Não confiar em IDs enviados pelo cliente como autorização.

## Criar trabalho

`POST /jobs`

Exemplo de corpo:

```json
{
  "product": {
    "name": "Nome obtido do anúncio",
    "imageUrl": "URL temporária autorizada",
    "notes": "Somente características confirmadas"
  },
  "format": "9:16",
  "style": "UGC",
  "scenes": [
    {
      "prompt": "Pessoa apresenta o produto em ambiente doméstico; manter o produto fiel à referência.",
      "durationSeconds": 5,
      "referenceImageUrl": "URL temporária autorizada"
    }
  ]
}
```

Resposta: `202 Accepted`

```json
{
  "jobId": "identificador-opaco",
  "status": "queued"
}
```

## Consultar trabalho

`GET /jobs/{jobId}`

Resposta:

```json
{
  "jobId": "identificador-opaco",
  "status": "queued | preparing | generating | compositing | completed | failed | cancelled",
  "progress": 0,
  "message": "Preparando as cenas",
  "result": null,
  "error": null
}
```

Quando concluído, `result` contém uma URL temporária de download do MP4 e metadados de formato/duração. Nunca devolver caminhos internos do servidor.

## Cancelar trabalho

`POST /jobs/{jobId}/cancel`

O backend marca o trabalho para cancelamento e confirma o estado. Um trabalho já concluído pode responder que não é mais cancelável.

## Regras do worker

- O backend valida tamanho, MIME type, domínio permitido e acesso das imagens de referência; bloquear SSRF e URLs locais/privadas.
- O worker GPU fica em rede privada; nunca expor porta de inferência diretamente ao navegador.
- A fila limita concorrência e aplica limites por usuário/plano.
- Os estados são persistidos; falhas incluem código interno e mensagem segura para o usuário.
- O worker produz clipes por cena; o compositor existente finaliza áudio, legendas, CTA e MP4.
- O worker não pode alterar intencionalmente marca, cor, geometria ou quantidade do produto. A fidelidade precisa ser avaliada antes de publicar.
- Arquivos temporários têm expiração e são isolados por usuário.
- Tokens e credenciais nunca ficam no JavaScript público.

## Configuração e estado atual

O cliente `ai-video-client.js` usa a flag `window.ROBO_AI_VIDEO_CONFIG.enabled`. Ela deve permanecer desativada ou ausente até que o backend próprio esteja implantado e protegido. Sem essa configuração, o cliente retorna uma mensagem clara de indisponibilidade; não finge gerar cenas.

## Critérios para ativar

1. Backend same-origin implantado com autenticação e autorização.
2. Worker GPU privado conectado à fila.
3. Armazenamento temporário e URLs de download testados.
4. Testes de cancelamento, falha, timeout, concorrência e isolamento de usuários.
5. Teste visual de fidelidade do produto e MP4 9:16 em Android.
