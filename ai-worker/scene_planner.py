"""Deterministic scene briefs that preserve product-reference fidelity.

These briefs are inputs to a future project-controlled video model. They do
not generate images or videos themselves.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from worker import ALLOWED_STYLES, MAX_SCENES, MAX_SCENE_SECONDS, MIN_SCENE_SECONDS


@dataclass(frozen=True)
class SceneBrief:
    index: int
    role: str
    duration_seconds: int
    prompt: str


@dataclass(frozen=True)
class ScenePlan:
    style: str
    format: str
    product_name: str
    reference_image_url: str | None
    scenes: tuple[SceneBrief, ...]
    global_constraints: tuple[str, ...]


STYLE_BEATS = {
    "UGC": (
        ("Gancho natural", "Uma pessoa apresenta o item de forma espontânea, olhando para a câmera."),
        ("Demonstração", "Mostrar o produto em uso de maneira simples e plausível."),
        ("Detalhes", "Aproximar a câmera dos detalhes visíveis do produto."),
        ("Fechamento", "Pessoa conclui com uma recomendação genérica, sem inventar resultados."),
    ),
    "POV": (
        ("Gancho em primeira pessoa", "Câmera em primeira pessoa encontra o produto em contexto cotidiano."),
        ("Interação", "Mãos interagem naturalmente com o produto, sem alterar sua aparência."),
        ("Detalhe", "Mostrar textura, acabamento e componentes que estejam visíveis na referência."),
        ("Fechamento", "Encerrar com enquadramento limpo do produto."),
    ),
    "Review": (
        ("Abertura", "Apresentar o produto em enquadramento claro e estável."),
        ("Visão geral", "Mostrar os lados e componentes confirmados pela referência."),
        ("Detalhes", "Fazer aproximações dos recursos visualmente verificáveis."),
        ("Conclusão", "Concluir de forma neutra, sem afirmar desempenho não comprovado."),
    ),
    "Unboxing": (
        ("Pacote", "Mostrar uma embalagem genérica sem logotipos inventados."),
        ("Abertura", "Mãos abrem a embalagem com movimentos realistas."),
        ("Apresentação", "Retirar e mostrar o produto preservando todos os detalhes."),
        ("Close final", "Exibir o produto completo em fundo organizado."),
    ),
    "Viral": (
        ("Gancho visual", "Começar com movimento de câmera rápido, claro e visualmente curioso."),
        ("Revelação", "Revelar o produto sem deformar ou substituir seus componentes."),
        ("Demonstração", "Mostrar uma interação plausível com o item."),
        ("Fechamento", "Terminar com imagem marcante e produto bem visível."),
    ),
    "Ads": (
        ("Atenção", "Abrir com composição comercial forte e produto em destaque."),
        ("Contexto", "Mostrar uma situação cotidiana coerente com o tipo de produto."),
        ("Benefício visual", "Demonstrar somente uma função diretamente observável e confirmada."),
        ("Chamada", "Finalizar com produto centralizado e espaço visual para CTA genérica."),
    ),
    "Vendas": (
        ("Produto em destaque", "Apresentar o produto imediatamente em plano atraente."),
        ("Uso", "Mostrar uso plausível, sem promessas ou especificações não fornecidas."),
        ("Acabamento", "Destacar detalhes reais e manter a escala coerente."),
        ("Chamada", "Finalizar com enquadramento limpo e espaço para chamada genérica."),
    ),
    "Apresentador": (
        ("Apresentação", "Apresentador realista introduz o produto com linguagem corporal natural."),
        ("Demonstração", "Apresentador mostra o produto de forma clara, sem ocultar detalhes."),
        ("Close", "Câmera aproxima o produto mantendo a aparência de referência."),
        ("Encerramento", "Apresentador encerra com gesto natural e produto visível."),
    ),
}


FIDELITY_RULES = (
    "Usar a imagem de referência como fonte visual principal e preservar identidade do produto.",
    "Não alterar cor, formato, proporções, textura, marca, inscrições ou número de peças.",
    "Não adicionar acessórios, botões, cabos, funções ou componentes ausentes da referência.",
    "Não inventar preço, desconto, especificações, certificações, resultados ou depoimentos.",
    "Manter mãos, pessoas, sombras e reflexos anatomicamente e fisicamente plausíveis.",
    "Não inserir texto, logotipos ou marcas d'água na imagem gerada.",
    "Se um detalhe não estiver visível ou confirmado, não o inventar nem o enfatizar.",
)


def _durations(total_seconds: int, count: int) -> tuple[int, ...]:
    if not MIN_SCENE_SECONDS * count <= total_seconds <= MAX_SCENE_SECONDS * count:
        raise ValueError("A duração total não cabe no número de cenas escolhido.")
    base, remainder = divmod(total_seconds, count)
    return tuple(base + (1 if i < remainder else 0) for i in range(count))


def build_scene_plan(
    *,
    product_name: str,
    reference_image_url: str | None,
    style: str,
    total_seconds: int = 20,
    scene_count: int = 4,
    extra_notes: str = "",
) -> ScenePlan:
    if not isinstance(product_name, str) or not product_name.strip() or len(product_name) > 180:
        raise ValueError("Informe um nome de produto válido.")
    if style not in ALLOWED_STYLES:
        raise ValueError("Estilo de vídeo não permitido.")
    if not 1 <= scene_count <= MAX_SCENES:
        raise ValueError("Escolha de 1 a 8 cenas.")
    if not isinstance(total_seconds, int) or not (
        MIN_SCENE_SECONDS * scene_count <= total_seconds <= MAX_SCENE_SECONDS * scene_count
    ):
        raise ValueError("Duração incompatível com a quantidade de cenas.")
    if not isinstance(extra_notes, str) or len(extra_notes) > 1200:
        raise ValueError("Observações excedem o limite permitido.")
    beats = STYLE_BEATS[style]
    durations = _durations(total_seconds, scene_count)
    scenes = []
    for i in range(scene_count):
        role, action = beats[min(i, len(beats) - 1)]
        prompt = (
            f"Produto: {product_name.strip()}. Estilo: {style}. "
            f"Cena {i + 1}: {role}. {action} "
            "Vídeo vertical 9:16, aparência fotorealista, iluminação natural, "
            "movimento de câmera suave e composição profissional. "
            "A referência visual do produto deve permanecer consistente."
        )
        if extra_notes.strip():
            prompt += f" Contexto adicional autorizado: {extra_notes.strip()}"
        scenes.append(SceneBrief(i + 1, role, durations[i], prompt))
    return ScenePlan(
        style=style,
        format="9:16",
        product_name=product_name.strip(),
        reference_image_url=reference_image_url,
        scenes=tuple(scenes),
        global_constraints=FIDELITY_RULES,
    )
