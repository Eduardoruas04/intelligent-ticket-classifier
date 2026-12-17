"""Cenários sintéticos agrupados por estrutura narrativa."""
import csv
from datetime import datetime, timedelta
from pathlib import Path
from random import Random

from triage.domain import LEVELS, TEAMS, normalize, priority

ASSETS = [
    "notebook|monitor|teclado|pc|bateria|dock|estação",
    "Excel|aplicativo|Office|navegador|editor|instalador|Teams",
    "wi-fi|internet|cabo|VPN|roteador|rede|DNS",
    "antivírus|link suspeito|anexo|alerta|conta|e-mail estranho|firewall",
    "login|senha|MFA|conta|token|VPN|portal",
    "impressora|scanner|fila de impressão|toner|multifuncional|papel|PDF",
    "Outlook|caixa de entrada|anexo|SMTP|e-mail|webmail|agenda",
    "ERP|portal|folha|sistema|nota fiscal|estoque|relatório",
    "consulta|SQL|base|Postgres|backup|relatório|servidor",
    "ramal|telefone|chamada|VoIP|Teams|áudio|PABX",
]
SIGNS = [
    "desliga do nada|não liga|tela preta", "fecha sozinho|não instala|erro de versão",
    "sem conexão|cai toda hora|latência alta", "pede resgate|acesso estranho|possível fraude",
    "acesso negado|código expirou|usuário bloqueado", "não imprime|sai em branco|fila travada",
    "não envia|mensagem voltou|não recebo nada", "pedido sumiu|não fatura|não salva cadastro",
    "timeout|erro de conexão|lock na tabela", "sem sinal|ligação cai|não escuto",
]
PATTERNS = [
    "{a} {s} {t}. {c}", "{t} reparei em {a}. {c} e agora {s}",
    "Podem verificar {a}? {s} desde {t}. {c}", "{c}. {t} deu problema em {a} ({s})",
    "Pessoal, {s}. É em {a}, começou {t}. {c}", "{a}: {c}. Continua assim: {s}, desde {t}",
    "Preciso usar {a} mas {s}. {c}, começou {t}", "{t} → {s}. Testei {a}. {c}",
    "Incidente em {a} desde {t}. Sintoma: {s}. {c}", "{c}, só que {a} ainda {s} desde {t}",
    "Alguém sabe pq {a} {s}? Foi {t}, {c}", "Desde {t} tá assim: {s} em {a}. {c}",
    "Urgente, {a} com falha ({s}). {c}. Notei {t}", "Ao conferir {a} vi que {s}. {t}. {c}",
    "{s}!! {c}. Uso {a}, aconteceu {t}", "Chamando por causa de {a}. {t} começou: {s}. {c}",
    "{t} aqui no setor: {a} {s}. {c}", "{c}. Será q tem relação com {a}? {s} desde {t}",
    "O suporte pediu detalhes: {a}, {s}, desde {t}. {c}", "Estou parado desde {t}. {c}. Em {a}, {s}",
]


def generate(seed: int = 71) -> list[dict]:
    rng = Random(seed)
    rows: list[dict] = []
    seen: set[str] = set()

    def pick(options: str) -> str:
        return rng.choice(options.split("|"))

    while len(rows) < 16000:
        index = rng.randrange(10)
        category = list(TEAMS)[index]
        group = rng.randrange(len(PATTERNS))
        asset = pick(ASSETS[index]) if rng.random() < .84 else pick("sistema|computador|serviço")
        sign = pick(SIGNS[index]) if rng.random() < .58 else pick("travou|não funciona|erro|fica lento|falha ao abrir")
        if rng.random() < .22 and len(asset) > 3:
            pos = rng.randrange(1, len(asset))
            asset = asset[:pos] + asset[pos+1:]
        context = pick("já reiniciei|ninguém consegue|só comigo|uso acesso remoto|tentei 3 vezes|após atualizar|no escritório|tem reunião agora|sem retorno|já abri chamado|")
        if rng.random() < .35:
            context += ". Também uso " + pick(rng.choice(ASSETS)) + " no trabalho"
        title = pick("Ajuda|Suporte|Problema|Falha|Dúvida|Verificar|Erro") + " " + rng.choice([asset, sign, "no setor"])
        description = PATTERNS[group].format(a=asset, s=sign, c=context,
            t=pick("ontem|hoje cedo|segunda|agora|de manhã|a volta do almoço|8h|sexta|dia 10"))
        key = normalize(description)
        if key in seen:
            continue
        seen.add(key)
        impact, urgency = rng.choices(LEVELS, k=2)
        rows.append(dict(ticket_id=len(rows)+1, title=title, description=description,
                         category=category, impact=impact, urgency=urgency,
                         priority=priority(impact, urgency), department=TEAMS[category],
                         opened_at=(datetime(2024, 1, 1)+timedelta(minutes=rng.randrange(1052640))).isoformat(),
                         status=pick("Aberto|Em atendimento|Resolvido|Encerrado"), family=group))
    return rows


if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    rows = generate()
    with open("data/tickets.csv", "w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
