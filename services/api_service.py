"""
Módulo de serviço para coleta de notícias via NewsAPI.

Utiliza a API NewsAPI (newsapi.org) para extrair artigos de notícias
sobre tópicos financeiros.
"""

import requests
from domain.news_article import NewsArticle

class ApiService:
    """
    Serviço para coleta de notícias via NewsAPI.
    
    Conecta-se à API NewsAPI e extrai artigos sobre finanças.
    """
    
    def __init__(self, api_key="SUA_CHAVE_AQUI"):
        """Inicializa o serviço de API com a chave fornecida.
        
        Args:
            api_key (str): Chave de autenticação da NewsAPI.
                          Padrão: 'SUA_CHAVE_AQUI' (deve ser substituída)
        """
        self.api_key = api_key
        # URL da API NewsAPI para buscar notícias sobre finanças
        self.url = f"https://newsapi.org/v2/everything?q=finance&apiKey={self.api_key}"

    def execute(self, limit=5):
        """
        Executa a coleta de notícias via API.
        
        Realiza uma requisição HTTP para a NewsAPI e extrai os artigos
        sobre o tema 'finance'. Se nenhuma chave válida for fornecida,
        retorna um artigo de exemplo.
        
        Args:
            limit (int): Número máximo de artigos a retornar. Padrão: 5
            
        Returns:
            list: Lista de objetos NewsArticle extraídos da API
        """
        # Verifica se a chave da API foi fornecida
        if self.api_key == "SUA_CHAVE_AQUI":
            # Retorna um artigo de exemplo se nenhuma chave foi fornecida
            return [NewsArticle("Exemplo API", "http://api.com", "Aviso: Insira sua NewsAPI Key", "API")]
        
        # Realiza a requisição à API NewsAPI
        response = requests.get(self.url)
        data = response.json()
        articles = []
        
        # Itera sobre os artigos retornados pela API (limitado ao valor de 'limit')
        for item in data.get('articles', [])[:limit]:
            # Cria um objeto NewsArticle com os dados da API
            articles.append(NewsArticle(
                title=item['title'],
                link=item['url'],
                summary=item['description'],
                source="API"
            ))
        return articles