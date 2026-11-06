"""Interface offline para o primeiro caso de estudo."""

import argparse
import json
import random
from dataclasses import asdict

from algoritmos_estudos.fila_leads import FilaDeLeads, gerar_leads


def _nao_negativo(valor: str) -> int:
    try:
        numero = int(valor)
    except ValueError as erro:
        raise argparse.ArgumentTypeError("use um inteiro não negativo") from erro
    if numero < 0:
        raise argparse.ArgumentTypeError("use um inteiro não negativo")
    return numero


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Estudos com dados sintéticos, offline"
    )
    comandos = parser.add_subparsers(dest="comando", required=True)
    fila_parser = comandos.add_parser("fila-leads", help="fila de leads sintéticos")
    fila_parser.add_argument("--quantidade", type=_nao_negativo, default=20)
    fila_parser.add_argument("--seed", type=int, default=42)
    fila_parser.add_argument("--top", type=_nao_negativo, default=5)
    fila_parser.add_argument("--reavaliacoes", type=_nao_negativo, default=0)
    fila_parser.add_argument("--json", action="store_true", help="saída em JSON")
    args = parser.parse_args(argv)

    leads = gerar_leads(args.quantidade, args.seed)
    fila = FilaDeLeads()
    for lead in leads:
        fila.adicionar(lead)
    rng = random.Random(args.seed)
    aplicadas = args.reavaliacoes if leads else 0
    for _ in range(aplicadas):
        fila.reavaliar(rng.choice(leads).lead_id, rng.randrange(101))
    atendidos = [fila.proximo() for _ in range(min(args.top, len(fila)))]

    if args.json:
        print(
            json.dumps(
                {
                    "dados_sinteticos": True,
                    "quantidade": args.quantidade,
                    "seed": args.seed,
                    "reavaliacoes_solicitadas": args.reavaliacoes,
                    "reavaliacoes_aplicadas": aplicadas,
                    "atendidos": [asdict(lead) for lead in atendidos],
                    "restantes": len(fila),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print("Dados sintéticos: assessoria B3 fictícia.")
        print(
            f"Gerados: {args.quantidade} | Seed: {args.seed} | "
            f"Reavaliações aplicadas: {aplicadas}/{args.reavaliacoes}"
        )
        for lead in atendidos:
            print(
                f"{lead.lead_id} | score={lead.score} | "
                f"recebido_em={lead.recebido_em} min | ativo={lead.ativo_interesse}"
            )
        print(f"Atendidos: {len(atendidos)} | Restantes: {len(fila)}")
    return 0
