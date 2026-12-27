"""Comando ``noticias``: monta as fontes, coleta, salva e compara."""

import argparse
import logging
import os
from collections.abc import Sequence
from pathlib import Path

from dotenv import load_dotenv

from noticias.application.collect import collect
from noticias.application.report import comparison_rows, format_table
from noticias.domain.ports import NewsSource
from noticias.infrastructure.news_api import NewsApiSource
from noticias.infrastructure.rss import RssSource
from noticias.infrastructure.storage import article_rows, save_csv
from noticias.infrastructure.yahoo_scraper import YahooScraperSource

logger = logging.getLogger("noticias")

SOURCES = ("navegador", "api", "rss")
DEFAULT_RSS = "https://www.infomoney.com.br/feed/"


def build_source(key: str, headless: bool) -> NewsSource | None:
    """Cria a fonte. Devolve ``None`` se faltar configuração."""
    if key == "navegador":
        return YahooScraperSource(headless=headless)
    if key == "rss":
        return RssSource(os.getenv("RSS_URL") or DEFAULT_RSS)
    api_key = os.getenv("NEWSAPI_KEY")
    if not api_key:
        logger.warning("API pulada: preencha NEWSAPI_KEY no arquivo .env")
        return None
    return NewsApiSource(api_key, os.getenv("NEWSAPI_QUERY") or "finance")


def _limit(value: str) -> int:
    number = int(value)
    if not 1 <= number <= 100:
        raise argparse.ArgumentTypeError("use um número de 1 a 100")
    return number


def main(argv: Sequence[str] | None = None) -> int:
    """Devolve 0 se todas as fontes funcionaram, 1 se alguma falhou e 2 se nenhuma rodou."""
    parser = argparse.ArgumentParser(prog="noticias", description=__doc__)
    parser.add_argument("--fontes", nargs="+", choices=SOURCES, default=list(SOURCES))
    parser.add_argument("--limite", type=_limit, default=5, help="notícias por fonte (padrão: 5)")
    parser.add_argument("--saida", type=Path, default=Path("saidas"), help="pasta dos CSVs")
    parser.add_argument("--mostrar-navegador", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s")
    load_dotenv(Path.cwd() / ".env")

    chosen = {k: build_source(k, not args.mostrar_navegador) for k in dict.fromkeys(args.fontes)}
    sources = {key: source for key, source in chosen.items() if source}
    if not sources:
        logger.error("Nenhuma fonte configurada.")
        return 2

    results = collect(sources.values(), args.limite)
    for key, result in zip(sources, results, strict=True):
        if result.articles:
            save_csv(article_rows(result.articles), args.saida / f"noticias_{key}.csv")
    rows = comparison_rows(results)
    save_csv(rows, args.saida / "comparacao.csv")
    print(format_table(rows))
    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
