"""Contrato que toda fonte de notícias cumpre."""

from typing import Protocol

from noticias.domain.models import NewsArticle


class SourceError(Exception):
    """A fonte respondeu, mas não foi possível obter notícias dela."""


class NewsSource(Protocol):
    """Fonte de notícias. Para criar outra, basta ter ``name`` e ``fetch``."""

    @property
    def name(self) -> str:
        """Nome mostrado na comparação."""
        ...

    def fetch(self, limit: int) -> list[NewsArticle]:
        """Busca até ``limit`` notícias ou lança uma exceção."""
        ...
