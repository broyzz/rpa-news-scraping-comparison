"""Fonte: feed RSS 2.0. Não precisa de chave nem de navegador."""

import re
from datetime import datetime
from email.utils import parsedate_to_datetime

import requests
from defusedxml import ElementTree  # O XML vem da internet: bloqueia ataques por entidades.

from noticias.domain.models import NewsArticle
from noticias.domain.ports import SourceError
from noticias.infrastructure.http import TIMEOUT, create_session, html_to_text


class RssSource:
    """Lê as notícias de um feed."""

    name = "RSS"

    def __init__(self, url: str, session: requests.Session | None = None) -> None:
        self._url = url
        self._session = session or create_session()

    def fetch(self, limit: int) -> list[NewsArticle]:
        """Busca as primeiras notícias do feed."""
        response = self._session.get(self._url, timeout=TIMEOUT)
        response.raise_for_status()
        try:
            root = ElementTree.fromstring(response.content)
        except ElementTree.ParseError as error:
            raise SourceError(f"O endereço não devolveu um RSS válido: {self._url}") from error

        articles = []
        for item in root.iterfind("./channel/item"):
            title = html_to_text(item.findtext("title") or "")
            link = (item.findtext("link") or "").strip()
            if title and link:
                articles.append(
                    NewsArticle(
                        title=title,
                        link=link,
                        source=self.name,
                        summary=_clean_summary(item.findtext("description") or ""),
                        published_at=_parse_date(item.findtext("pubDate")),
                    )
                )
            if len(articles) == limit:
                break
        if not articles:
            raise SourceError(f"O feed não tem notícias: {self._url}")
        return articles


def _clean_summary(html: str) -> str:
    # O WordPress acrescenta esta assinatura ao fim de cada resumo.
    return re.sub(r"\s*The post .+ appeared first on .+$", "", html_to_text(html))


def _parse_date(value: str | None) -> datetime | None:
    try:
        return parsedate_to_datetime(value) if value else None
    except ValueError:
        return None
