"""Testes das fontes HTTP, com respostas simuladas."""

from datetime import UTC, datetime

import pytest
import requests
import responses

from noticias.domain.ports import SourceError
from noticias.infrastructure.news_api import URL, NewsApiSource
from noticias.infrastructure.rss import RssSource

FEED = "https://exemplo.test/feed"
RSS = """<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>Sem link</title></item>
<item><title>Bolsa &amp;amp; dólar</title><link> https://exemplo.test/1 </link>
<description><![CDATA[<p><img src="x">Alta  de 2%</p><p>The post Bolsa appeared first on X.</p>]]>
</description><pubDate>Sat, 26 Dec 2026 22:28:56 +0000</pubDate></item>
<item><title>Outra</title><link>https://exemplo.test/2</link><pubDate>ontem</pubDate></item>
</channel></rss>"""


@responses.activate
def test_rss() -> None:
    responses.get(FEED, body=RSS)
    primeira, segunda = RssSource(FEED, requests.Session()).fetch(5)
    assert primeira.title == "Bolsa & dólar"
    assert primeira.link == "https://exemplo.test/1"
    assert primeira.summary == "Alta de 2%"
    assert primeira.published_at == datetime(2026, 12, 26, 22, 28, 56, tzinfo=UTC)
    assert segunda.published_at is None
    assert len(RssSource(FEED, requests.Session()).fetch(1)) == 1


@responses.activate
@pytest.mark.parametrize("corpo", ["<html><p>oi</html>", "<rss><channel/></rss>"])
def test_rss_invalido_ou_vazio(corpo: str) -> None:
    responses.get(FEED, body=corpo)
    with pytest.raises(SourceError):
        RssSource(FEED, requests.Session()).fetch(5)


@responses.activate
def test_api() -> None:
    responses.get(
        URL,
        json={
            "status": "ok",
            "articles": [
                {
                    "title": "Juros",
                    "url": "https://exemplo.test/3",
                    "description": None,
                    "publishedAt": "2026-12-26T10:00:00Z",
                },
                {"title": None, "url": "https://exemplo.test/4"},
            ],
        },
    )
    (noticia,) = NewsApiSource("chave-secreta", session=requests.Session()).fetch(5)
    assert (noticia.title, noticia.summary) == ("Juros", "")
    assert noticia.published_at == datetime(2026, 12, 26, 10, tzinfo=UTC)
    pedido = responses.calls[0].request
    assert "chave-secreta" not in str(pedido.url)
    assert pedido.headers["X-Api-Key"] == "chave-secreta"


@responses.activate
def test_api_recusa_a_chave() -> None:
    responses.get(URL, status=401, json={"status": "error", "message": "chave inválida"})
    with pytest.raises(SourceError, match="401: chave inválida"):
        NewsApiSource("x", session=requests.Session()).fetch(5)


@responses.activate
def test_api_fora_do_ar_devolve_html() -> None:
    responses.get(URL, status=500, body="<html>")
    with pytest.raises(SourceError, match="500"):
        NewsApiSource("x", session=requests.Session()).fetch(5)
