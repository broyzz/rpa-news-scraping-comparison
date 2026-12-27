"""Testes com o Chrome de verdade, em páginas locais. Não acessam a internet."""

from pathlib import Path

import pytest

from noticias.domain.ports import SourceError
from noticias.infrastructure.yahoo_scraper import YahooScraperSource

ITENS = """<title>Notícias</title><ul>
<li class="stream-item"><a href="https://exemplo.test/img"><img></a>
  <a href="https://exemplo.test/1"><h3> Bolsa  sobe </h3><p>Resumo</p></a></li>
<li class="stream-item">anúncio</li>
<li class="stream-item"><a href="https://exemplo.test/1"><h3>Repetida</h3></a></li>
<li class="stream-item"><a href="https://exemplo.test/2"><h3>Dólar cai</h3></a></li></ul>"""


def ler(pasta: Path, html: str, limite: int = 5) -> list[tuple[str, str, str]]:
    pagina = pasta / "pagina.html"
    pagina.write_text(f"<!DOCTYPE html><meta charset=utf-8>{html}", "utf-8")
    fonte = YahooScraperSource(url=pagina.as_uri(), timeout=0.5)
    return [(a.title, a.link, a.summary) for a in fonte.fetch(limite)]


def test_le_a_lista_sem_anuncios_nem_repetidas(tmp_path: Path) -> None:
    assert ler(tmp_path, ITENS) == [
        ("Bolsa sobe", "https://exemplo.test/1", "Resumo"),
        ("Dólar cai", "https://exemplo.test/2", ""),
    ]


def test_plano_b_quando_as_classes_mudam(tmp_path: Path) -> None:
    html = ITENS.replace("stream-item", "classe-nova")
    assert [n[0] for n in ler(tmp_path, html)] == ["Bolsa sobe", "Dólar cai"]


def test_pagina_sem_noticias(tmp_path: Path) -> None:
    with pytest.raises(SourceError, match="Acesso negado"):
        ler(tmp_path, "<title>Acesso negado</title>")
