"""Entidades do domínio."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class NewsArticle:
    """Uma notícia, venha de onde vier."""

    title: str
    link: str
    source: str
    summary: str = ""
    published_at: datetime | None = None


@dataclass(frozen=True)
class CollectionResult:
    """O que uma fonte devolveu, quanto demorou e por que falhou, se falhou."""

    source: str
    seconds: float
    articles: list[NewsArticle] = field(default_factory=list)
    error: str = ""

    @property
    def ok(self) -> bool:
        """Se a coleta terminou sem erro."""
        return not self.error

    @property
    def summary_rate(self) -> float:
        """Fração das notícias com resumo, de 0 a 1."""
        return self._rate([bool(a.summary) for a in self.articles])

    @property
    def date_rate(self) -> float:
        """Fração das notícias com data de publicação, de 0 a 1."""
        return self._rate([a.published_at is not None for a in self.articles])

    @staticmethod
    def _rate(flags: list[bool]) -> float:
        return sum(flags) / len(flags) if flags else 0.0
