"""Testes da coleta, da comparação, da gravação e do comando."""

import csv
from datetime import UTC, datetime
from pathlib import Path

import pytest

from noticias import __main__ as comando
from noticias.application.collect import collect
from noticias.application.report import comparison_rows, format_table
from noticias.domain.models import NewsArticle


class FonteFalsa:
    def __init__(self, name: str, erro: Exception | None = None) -> None:
        self.name = name
        self.erro = erro

    def fetch(self, limit: int) -> list[NewsArticle]:
        if self.erro:
            raise self.erro
        completa = NewsArticle("=1+1", "https://x.test", self.name, "r", datetime.now(UTC))
        return [completa, NewsArticle("Ação", "https://y.test", self.name)][:limit]


def test_falha_de_uma_fonte_nao_impede_as_outras() -> None:
    ruim, boa = collect([FonteFalsa("ruim", ValueError("motivo\ndetalhes")), FonteFalsa("boa")], 5)
    assert ruim.error == "ValueError: motivo"
    assert boa.ok and len(boa.articles) == 2
    linhas = comparison_rows([ruim, boa])
    assert linhas[1]["com_resumo"] == linhas[1]["com_data"] == "50%"
    assert "ValueError: motivo" in format_table(linhas)


def test_comando(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fontes = {"rss": FonteFalsa("rss"), "navegador": FonteFalsa("nav", OSError())}
    monkeypatch.setattr(comando, "build_source", lambda chave, _: fontes.get(chave))
    assert comando.main(["--fontes", "rss", "--saida", str(tmp_path)]) == 0
    assert comando.main(["--saida", str(tmp_path)]) == 1
    assert comando.main(["--fontes", "api", "--saida", str(tmp_path)]) == 2
    with (tmp_path / "noticias_rss.csv").open(encoding="utf-8-sig", newline="") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    assert [linha["titulo"] for linha in linhas] == ["'=1+1", "Ação"]
    assert (tmp_path / "comparacao.csv").exists()
    assert not (tmp_path / "noticias_navegador.csv").exists()


def test_api_sem_chave_e_pulada(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("NEWSAPI_KEY", raising=False)
    assert comando.build_source("api", headless=True) is None


@pytest.mark.parametrize("limite", ["0", "101", "x"])
def test_limite_invalido(limite: str) -> None:
    with pytest.raises(SystemExit):
        comando.main(["--limite", limite])
