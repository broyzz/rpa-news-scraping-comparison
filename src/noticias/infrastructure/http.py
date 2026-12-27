"""Sessão HTTP e limpeza de HTML."""

from html.parser import HTMLParser

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

TIMEOUT = 20


def create_session() -> requests.Session:
    """Cria uma sessão que tenta de novo em instabilidades do servidor."""
    retry = Retry(total=2, backoff_factor=1, status_forcelist=(502, 503, 504))
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.headers["User-Agent"] = "rpa-news-scraping-comparison/1.0"
    return session


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def html_to_text(html: str) -> str:
    """Tira as marcações e junta os espaços."""
    parser = _TextExtractor()
    parser.feed(html)
    parser.close()
    return " ".join(" ".join(parser.parts).split())
