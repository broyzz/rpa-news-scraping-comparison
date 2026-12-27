"""Fonte: página de notícias do Yahoo Finance, lida pelo navegador."""

import logging
from typing import Any

from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from noticias.domain.models import NewsArticle
from noticias.domain.ports import SourceError
from noticias.infrastructure.browser import open_browser

logger = logging.getLogger(__name__)

URL = "https://finance.yahoo.com/news/"
ITEMS = (By.CSS_SELECTOR, "li.stream-item")
# Plano B: qualquer título dentro de um link. Sobrevive a mudanças de classe no site.
LINKED_TITLES = (By.XPATH, "//a[@href][.//h3]")


class YahooScraperSource:
    """Abre a página no Chrome e extrai as notícias do HTML.

    Args:
        headless: executa sem mostrar a janela.
        url: página lida. Os testes usam uma cópia local.
        timeout: espera máxima pelas notícias, em segundos.
    """

    name = "Navegador (Yahoo Finance)"

    def __init__(self, headless: bool = True, url: str = URL, timeout: float = 15) -> None:
        self._headless = headless
        self._url = url
        self._timeout = timeout

    def fetch(self, limit: int) -> list[NewsArticle]:
        """Busca as primeiras notícias da página."""
        with open_browser(self._headless) as driver:
            driver.get(self._url)
            return self._extract(driver, limit)

    def _extract(self, driver: WebDriver, limit: int) -> list[NewsArticle]:
        try:
            WebDriverWait(driver, self._timeout).until(EC.presence_of_element_located(ITEMS))
            elements = driver.find_elements(*ITEMS)
        except TimeoutException:
            logger.warning("Lista de notícias não encontrada; tentando pelos títulos com link")
            elements = driver.find_elements(*LINKED_TITLES)

        articles: dict[str, NewsArticle] = {}  # Por link, para não repetir notícias.
        for element in elements:
            article = self._read(element)
            if article:
                articles.setdefault(article.link, article)
            if len(articles) == limit:
                break
        if not articles:
            raise SourceError(
                f"Nenhuma notícia na página {driver.title!r}. O site mudou ou bloqueou o acesso."
            )
        return list(articles.values())

    def _read(self, element: Any) -> NewsArticle | None:
        """Lê um item. Devolve ``None`` para anúncios e itens que sumiram da página."""
        try:
            title = _text(element.find_element(By.TAG_NAME, "h3"))
            link = element.get_attribute("href")
            if not link:
                link = element.find_element(By.XPATH, ".//a[@href][.//h3]").get_attribute("href")
            paragraphs = element.find_elements(By.TAG_NAME, "p")
            summary = _text(paragraphs[0]) if paragraphs else ""
        except (NoSuchElementException, StaleElementReferenceException):
            return None
        return NewsArticle(title, link, self.name, summary) if title and link else None


def _text(element: Any) -> str:
    # textContent também funciona em itens fora da área visível; .text viria vazio.
    return " ".join((element.get_attribute("textContent") or "").split())
