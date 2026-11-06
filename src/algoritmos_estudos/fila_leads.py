"""Fila prioritária de leads sintéticos de uma assessoria fictícia."""

import heapq
import random
import re
from dataclasses import dataclass, replace
from itertools import count


def _validar_score(score: int) -> None:
    if type(score) is not int or not 0 <= score <= 100:
        raise ValueError("score deve ser inteiro entre 0 e 100")


@dataclass(frozen=True, slots=True)
class Lead:
    lead_id: str
    score: int
    recebido_em: int
    ativo_interesse: str

    def __post_init__(self) -> None:
        if not isinstance(self.lead_id, str) or not self.lead_id.strip():
            raise ValueError("lead_id deve ser texto não vazio")
        _validar_score(self.score)
        if type(self.recebido_em) is not int or self.recebido_em < 0:
            raise ValueError("recebido_em deve ser inteiro não negativo")
        if not isinstance(self.ativo_interesse, str) or not re.fullmatch(
            r"[A-Z]{5}[0-9]{1,2}", self.ativo_interesse
        ):
            raise ValueError(
                "ativo_interesse deve ter cinco letras e um ou dois dígitos"
            )


def _prioridade(lead: Lead) -> tuple[int, int, str]:
    return -lead.score, lead.recebido_em, lead.lead_id


class FilaDeLeads:
    """Heap com versões de entrada e invalidação preguiçosa."""

    def __init__(self) -> None:
        self._ativos: dict[str, tuple[int, Lead]] = {}
        self._heap: list[tuple[int, int, str, int]] = []
        self._versoes = count()

    def _inserir(self, lead: Lead) -> None:
        versao = next(self._versoes)
        self._ativos[lead.lead_id] = versao, lead
        heapq.heappush(self._heap, (*_prioridade(lead), versao))

    def adicionar(self, lead: Lead) -> None:
        if lead.lead_id in self:
            raise ValueError(f"lead_id repetido: {lead.lead_id}")
        self._inserir(lead)

    def reavaliar(self, lead_id: str, novo_score: int) -> None:
        _, lead = self._ativos[lead_id]
        self._inserir(replace(lead, score=novo_score))

    def remover(self, lead_id: str) -> None:
        del self._ativos[lead_id]

    def espiar(self) -> Lead:
        # shortcut: entradas obsoletas acumulam; compactar se houver pressão de memória.
        while self._heap:
            _, _, lead_id, versao = self._heap[0]
            atual = self._ativos.get(lead_id)
            if atual is not None and atual[0] == versao:
                return atual[1]
            heapq.heappop(self._heap)
        raise IndexError("fila vazia")

    def proximo(self) -> Lead:
        lead = self.espiar()
        heapq.heappop(self._heap)
        del self._ativos[lead.lead_id]
        return lead

    def __len__(self) -> int:
        return len(self._ativos)

    def __contains__(self, lead_id: str) -> bool:
        return lead_id in self._ativos


class FilaSimples:
    """Referência com varredura dos leads ativos a cada consulta."""

    def __init__(self) -> None:
        self._ativos: dict[str, Lead] = {}

    def adicionar(self, lead: Lead) -> None:
        if lead.lead_id in self:
            raise ValueError(f"lead_id repetido: {lead.lead_id}")
        self._ativos[lead.lead_id] = lead

    def reavaliar(self, lead_id: str, novo_score: int) -> None:
        self._ativos[lead_id] = replace(self._ativos[lead_id], score=novo_score)

    def remover(self, lead_id: str) -> None:
        del self._ativos[lead_id]

    def espiar(self) -> Lead:
        if not self._ativos:
            raise IndexError("fila vazia")
        return min(self._ativos.values(), key=_prioridade)

    def proximo(self) -> Lead:
        lead = self.espiar()
        del self._ativos[lead.lead_id]
        return lead

    def __len__(self) -> int:
        return len(self._ativos)

    def __contains__(self, lead_id: str) -> bool:
        return lead_id in self._ativos


def gerar_leads(quantidade: int, seed: int) -> list[Lead]:
    """Gera dados sintéticos com empates, sem alterar o RNG global."""
    if type(quantidade) is not int or quantidade < 0:
        raise ValueError("quantidade deve ser inteiro não negativo")
    if type(seed) is not int:
        raise ValueError("seed deve ser inteiro")
    rng = random.Random(seed)
    return [
        Lead(
            lead_id=f"lead-{i:06d}",
            score=rng.choice((20, 40, 60, 80, 100)),
            recebido_em=rng.randrange(5),
            ativo_interesse=rng.choice(("FICTA3", "FICTB4", "FICTC11")),
        )
        for i in range(quantidade)
    ]
