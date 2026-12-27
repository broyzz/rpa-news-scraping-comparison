"""Tabela que compara as fontes."""

from collections.abc import Sequence

from noticias.domain.models import CollectionResult


def comparison_rows(results: Sequence[CollectionResult]) -> list[dict[str, str]]:
    """Monta uma linha por fonte, na ordem da coleta."""
    return [
        {
            "fonte": r.source,
            "noticias": str(len(r.articles)),
            "segundos": f"{r.seconds:.2f}",
            "com_resumo": f"{r.summary_rate:.0%}",
            "com_data": f"{r.date_rate:.0%}",
            "erro": r.error,
        }
        for r in results
    ]


def format_table(rows: Sequence[dict[str, str]]) -> str:
    """Alinha as linhas em colunas, para o terminal."""
    if not rows:
        return "Nenhuma fonte executada."
    columns = list(rows[0])
    widths = {c: max(len(c), *(len(row[c]) for row in rows)) for c in columns}
    lines = ["  ".join(c.ljust(widths[c]) for c in columns)]
    lines += ["  ".join(row[c].ljust(widths[c]) for c in columns) for row in rows]
    return "\n".join(line.rstrip() for line in lines)
