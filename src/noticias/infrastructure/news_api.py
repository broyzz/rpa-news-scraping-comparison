"""Fonte: NewsAPI (https://newsapi.org)."""

from datetime import datetime

import requests

from noticias.domain.models import NewsArticle
from noticias.domain.ports import SourceError
from noticias.infrastructure.http import TIMEOUT, create_session

URL = "https://newsapi.org/v2/everything"


class NewsApiSource:
    """Pesquisa notícias por assunto. Precisa de uma chave gratuita."""

    name = "API (NewsAPI)"

    def __init__(
        self, api_key: str, query: str = "finance", session: requests.Session | None = None
    ) -> None:
        self._api_key = api_key
        self._query = query
        self._session = session or create_session()

    def fetch(self, limit: int) -> list[NewsArticle]:
        """Busca as notícias mais recentes sobre o assunto."""
        response = self._session.get(
            URL,
            params={"q": self._query, "pageSize": str(limit), "sortBy": "publishedAt"},
            # No cabeçalho, e não no endereço, para a chave não aparecer em logs e erros.
            headers={"X-Api-Key": self._api_key},
            timeout=TIMEOUT,
        )
        try:
            data = response.json()
        except requests.JSONDecodeError:
            data = {}
        if not response.ok or data.get("status") != "ok":
            detail = data.get("message", "resposta inesperada")
            raise SourceError(f"NewsAPI respondeu {response.status_code}: {detail}")
        return [
            NewsArticle(
                title=item["title"],
                link=item["url"],
                source=self.name,
                summary=item.get("description") or "",
                published_at=_parse_date(item.get("publishedAt")),
            )
            for item in data.get("articles", [])[:limit]
            if item.get("title") and item.get("url")
        ]


def _parse_date(value: str | None) -> datetime | None:
    try:
        return datetime.fromisoformat(value) if value else None
    except ValueError:
        return None
