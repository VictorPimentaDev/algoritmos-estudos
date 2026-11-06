import random
import re
from collections import Counter

import pytest

from algoritmos_estudos.fila_leads import gerar_leads


def test_gerador_deterministico():
    estado = random.getstate()
    itens = gerar_leads(100, 42)
    assert itens == gerar_leads(100, 42)
    assert itens != gerar_leads(100, 43)
    assert random.getstate() == estado
    assert len({x.lead_id for x in itens}) == 100
    assert all(re.fullmatch(r"[A-Z]{5}[0-9]{1,2}", x.ativo_interesse) for x in itens)
    assert max(Counter((x.score, x.recebido_em) for x in itens).values()) > 1
    assert gerar_leads(0, 42) == []


@pytest.mark.parametrize("quantidade", [-1, True, 1.5, "2"])
def test_quantidade_invalida(quantidade):
    with pytest.raises(ValueError):
        gerar_leads(quantidade, 42)


@pytest.mark.parametrize("seed", [None, True, 1.5, "42"])
def test_seed_invalida(seed):
    with pytest.raises(ValueError):
        gerar_leads(2, seed)
