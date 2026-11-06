import random
from dataclasses import FrozenInstanceError, replace
from itertools import permutations

import pytest

from algoritmos_estudos.fila_leads import FilaDeLeads, FilaSimples, Lead


@pytest.fixture(params=[FilaDeLeads, FilaSimples])
def fila(request):
    return request.param()


def lead(identificador="lead-000001", score=60, recebido_em=0):
    return Lead(identificador, score, recebido_em, "FICTA3")


def drenar(fila):
    return [fila.proximo() for _ in range(len(fila))]


def test_fila_vazia(fila):
    assert len(fila) == 0
    assert "ausente" not in fila
    for consultar in (fila.espiar, fila.proximo):
        with pytest.raises(IndexError):
            consultar()


def test_um_elemento(fila):
    item = lead()
    fila.adicionar(item)
    assert item.lead_id in fila
    assert fila.espiar() == fila.espiar() == item
    assert len(fila) == 1
    assert fila.proximo() == item
    assert len(fila) == 0
    assert item.lead_id not in fila


def test_empates_e_permutacoes(fila):
    itens = [lead(f"lead-{i}", 80, 2) for i in range(4)]
    for ordem in permutations(itens):
        for item in ordem:
            fila.adicionar(item)
        assert drenar(fila) == itens


def test_prioridade_completa(fila):
    itens = [lead("lead-4", 0), lead("lead-3", 100, 2), lead("lead-2", 100, 1)]
    for ordem in permutations(itens):
        for item in ordem:
            fila.adicionar(item)
        assert drenar(fila) == [itens[2], itens[1], itens[0]]


def test_remover_readicionar_mesmo_objeto_nao_ressuscita(fila):
    item = lead()
    fila.adicionar(item)
    fila.remover(item.lead_id)
    fila.adicionar(item)
    fila.reavaliar(item.lead_id, 20)
    fila.adicionar(lead("lead-000002", 40))
    assert [x.lead_id for x in drenar(fila)] == ["lead-000002", item.lead_id]
    with pytest.raises(IndexError):
        fila.proximo()


def test_reavaliar_mesmo_score(fila):
    item = lead()
    fila.adicionar(item)
    for _ in range(5):
        fila.reavaliar(item.lead_id, item.score)
    assert len(fila) == 1
    assert drenar(fila) == [item]
    with pytest.raises(IndexError):
        fila.espiar()


def test_remover_todos(fila):
    fila.adicionar(lead())
    fila.remover(lead().lead_id)
    assert len(fila) == 0
    with pytest.raises(IndexError):
        fila.espiar()


def test_ids_ausentes_e_repetidos(fila):
    with pytest.raises(KeyError):
        fila.remover("ausente")
    with pytest.raises(KeyError):
        fila.reavaliar("ausente", 40)
    fila.adicionar(lead())
    with pytest.raises(ValueError):
        fila.adicionar(lead(score=100))
    assert drenar(fila) == [lead()]


@pytest.mark.parametrize("score", [-1, 101, 1.5, "60", True, None])
def test_score_invalido_nao_altera_fila(fila, score):
    with pytest.raises(ValueError):
        lead(score=score)
    fila.adicionar(lead())
    with pytest.raises(ValueError):
        fila.reavaliar(lead().lead_id, score)
    assert drenar(fila) == [lead()]


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("lead_id", ""),
        ("lead_id", "  "),
        ("lead_id", 1),
        ("recebido_em", -1),
        ("recebido_em", True),
        ("recebido_em", 1.5),
        ("ativo_interesse", "ABCD3"),
        ("ativo_interesse", "ficta3"),
        ("ativo_interesse", "FICTA"),
        ("ativo_interesse", "FICTA123"),
        ("ativo_interesse", "FICTA3\n"),
        ("ativo_interesse", None),
    ],
)
def test_validacao_do_modelo(campo, valor):
    with pytest.raises(ValueError):
        replace(lead(), **{campo: valor})


def test_lead_imutavel():
    item = lead()
    with pytest.raises(FrozenInstanceError):
        item.score = 100


@pytest.mark.parametrize("seed", range(10))
def test_diferencial_sequencias_aleatorias(seed):
    rng = random.Random(seed)
    filas = [FilaDeLeads(), FilaSimples()]
    modelo = {}
    ids = [f"lead-{i:02d}" for i in range(20)]
    for _ in range(500):
        operacao = rng.choice(("adicionar", "reavaliar", "remover", "proximo"))
        identificador = rng.choice(ids)
        score = rng.choice((0, 20, 60, 100))
        item = lead(identificador, score, rng.randrange(4))
        erro = None
        esperado = None
        if operacao == "adicionar":
            argumentos = (item,)
            if identificador in modelo:
                erro = ValueError
            else:
                modelo[identificador] = item
        elif operacao == "reavaliar":
            argumentos = (identificador, score)
            if identificador not in modelo:
                erro = KeyError
            else:
                modelo[identificador] = replace(modelo[identificador], score=score)
        elif operacao == "remover":
            argumentos = (identificador,)
            if identificador not in modelo:
                erro = KeyError
            else:
                del modelo[identificador]
        else:
            argumentos = ()
            if not modelo:
                erro = IndexError
            else:
                esperado = sorted(
                    modelo.values(),
                    key=lambda x: (-x.score, x.recebido_em, x.lead_id),
                )[0]
                del modelo[esperado.lead_id]
        for fila in filas:
            metodo = getattr(fila, operacao)
            if erro:
                with pytest.raises(erro):
                    metodo(*argumentos)
            else:
                assert metodo(*argumentos) == esperado
            assert len(fila) == len(modelo)
            assert {x for x in ids if x in fila} == set(modelo)
        if modelo:
            assert filas[0].espiar() == filas[1].espiar()
    esperado = sorted(
        modelo.values(), key=lambda x: (-x.score, x.recebido_em, x.lead_id)
    )
    for fila in filas:
        assert drenar(fila) == esperado
        with pytest.raises(IndexError):
            fila.proximo()
