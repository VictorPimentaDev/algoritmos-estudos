from importlib.metadata import metadata


def test_pacote_instalavel():
    pacote = metadata("algoritmos-estudos")
    assert pacote["Requires-Python"] == ">=3.11"
