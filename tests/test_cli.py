import json
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest

from algoritmos_estudos.cli import main
from algoritmos_estudos.fila_leads import FilaSimples, gerar_leads


def executar_json(capsys, *args):
    assert main(["fila-leads", "--json", *args]) == 0
    return json.loads(capsys.readouterr().out)


def test_cli_deterministica_com_reavaliacoes(capsys):
    args = ["--quantidade", "12", "--seed", "7", "--top", "30", "--reavaliacoes", "20"]
    resultado = executar_json(capsys, *args)
    assert resultado == executar_json(capsys, *args)
    assert resultado["dados_sinteticos"] is True
    assert resultado["reavaliacoes_aplicadas"] == 20
    assert resultado["reavaliacoes_solicitadas"] == 20
    assert resultado["restantes"] == 0
    assert len(resultado["atendidos"]) == 12
    assert len({x["lead_id"] for x in resultado["atendidos"]}) == 12
    assert resultado != executar_json(capsys, *args, "--seed", "8")


def test_reavaliacoes_aplicadas_antes_de_atender(capsys):
    leads = gerar_leads(8, 42)
    referencia = FilaSimples()
    for lead in leads:
        referencia.adicionar(lead)
    rng = random.Random(42)
    for _ in range(10):
        referencia.reavaliar(rng.choice(leads).lead_id, rng.randrange(101))
    resultado = executar_json(
        capsys, "--quantidade", "8", "--top", "8", "--reavaliacoes", "10"
    )
    for item in resultado["atendidos"]:
        esperado = referencia.proximo()
        assert (item["lead_id"], item["score"], item["recebido_em"]) == (
            esperado.lead_id,
            esperado.score,
            esperado.recebido_em,
        )
    assert [x["score"] for x in resultado["atendidos"]] != sorted(
        [x.score for x in leads], reverse=True
    )


def test_quantidade_zero(capsys):
    resultado = executar_json(capsys, "--quantidade", "0", "--reavaliacoes", "5")
    assert resultado["atendidos"] == []
    assert resultado["restantes"] == 0
    assert resultado["reavaliacoes_aplicadas"] == 0
    assert resultado["reavaliacoes_solicitadas"] == 5


def test_top_zero(capsys):
    resultado = executar_json(capsys, "--quantidade", "3", "--top", "0")
    assert resultado["atendidos"] == []
    assert resultado["restantes"] == 3


def test_texto_identifica_dados_sinteticos(capsys):
    main(["fila-leads", "--quantidade", "1"])
    texto = capsys.readouterr().out
    assert "Dados sintéticos" in texto
    assert "lead-000000" in texto
    assert "Atendidos: 1 | Restantes: 0" in texto


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["inexistente"],
        ["fila-leads", "--quantidade", "-1"],
        ["fila-leads", "--top", "-1"],
        ["fila-leads", "--reavaliacoes", "-1"],
        ["fila-leads", "--quantidade", "abc"],
        ["fila-leads", "--top", "1.5"],
        ["fila-leads", "--reavaliacoes", "abc"],
        ["fila-leads", "--seed", "abc"],
        ["fila-leads", "--desconhecido"],
        ["fila-leads", "--top"],
    ],
)
def test_argumentos_invalidos(capsys, args):
    with pytest.raises(SystemExit) as erro:
        main(args)
    assert erro.value.code == 2
    assert "error:" in capsys.readouterr().err


@pytest.mark.parametrize("json_ativo", [False, True])
def test_modulo_e_console_independentes_do_hashseed(json_ativo, tmp_path):
    args = ["fila-leads", "--quantidade", "30", "--seed", "7", "--reavaliacoes", "40"]
    if json_ativo:
        args.append("--json")
    saidas = []
    for hashseed in ("1", "999"):
        for comando in (
            [sys.executable, "-m", "algoritmos_estudos"],
            [str(Path(sys.executable).with_name("algoritmos-estudos"))],
        ):
            resultado = subprocess.run(
                [*comando, *args],
                env={**os.environ, "PYTHONHASHSEED": hashseed},
                cwd=tmp_path,
                capture_output=True,
                text=True,
                check=True,
            )
            assert resultado.stderr == ""
            saidas.append(resultado.stdout)
    assert len(set(saidas)) == 1
