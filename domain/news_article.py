"""Módulo de domínio que define a estrutura de dados para artigos de notícias."""

from dataclasses import dataclass

@dataclass
class NewsArticle:
    """Classe que representa um artigo de notícia financeira.
    
    Atributos:
        title (str): Título do artigo de notícia
        link (str): URL do artigo de notícia
        summary (str): Resumo ou descrição do artigo
        source (str): Origem dos dados ('Web Scraping' ou 'API')
    """
    title: str
    link: str
    summary: str
    source: str  # Indica se veio de 'Web Scraping' ou 'API'