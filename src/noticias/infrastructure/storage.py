"""Gravação em CSV."""

import csv
from collections.abc import Sequence
from pathlib import Path

from noticias.domain.models import NewsArticle


def save_csv(rows: Sequence[dict[str, str]], path: Path) -> None:
    """Salva as linhas em um CSV que o Excel abre com os acentos certos."""
    if not rows:
        raise ValueError("Nada para salvar.")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows({k: _neutralize(v) for k, v in row.items()} for row in rows)


def article_rows(articles: Sequence[NewsArticle]) -> list[dict[str, str]]:
    """Converte as notícias em linhas."""
    return [
        {
            "titulo": a.title,
            "link": a.link,
            "resumo": a.summary,
            "publicado_em": a.published_at.isoformat() if a.published_at else "",
            "fonte": a.source,
        }
        for a in articles
    ]


def _neutralize(value: str) -> str:
    """Impede que um texto vindo da internet vire fórmula no Excel."""
    return f"'{value}" if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value
