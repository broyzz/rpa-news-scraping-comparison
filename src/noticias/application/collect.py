"""Caso de uso: coletar de várias fontes e medir cada uma."""

import logging
import time
from collections.abc import Iterable

from noticias.domain.models import CollectionResult
from noticias.domain.ports import NewsSource

logger = logging.getLogger(__name__)


def collect(sources: Iterable[NewsSource], limit: int) -> list[CollectionResult]:
    """Coleta de cada fonte, em sequência. A falha de uma não impede as outras."""
    results = []
    for source in sources:
        logger.info("Coletando: %s", source.name)
        start = time.perf_counter()
        try:
            articles = source.fetch(limit)
        except Exception as error:
            logger.exception("Falha em %s", source.name)
            # Só a primeira linha: as mensagens do Selenium trazem páginas de detalhes.
            lines = str(error).strip().splitlines()
            message = f"{type(error).__name__}: {lines[0]}" if lines else type(error).__name__
            seconds = time.perf_counter() - start
            results.append(CollectionResult(source.name, seconds, error=message))
        else:
            seconds = time.perf_counter() - start
            results.append(CollectionResult(source.name, seconds, articles))
            logger.info("%s: %d notícias em %.1fs", source.name, len(articles), seconds)
    return results
