"""
Módulo responsável pela persistência de dados em arquivos CSV.

Fornece métodos para salvar coleções de artigos de notícias em formato CSV.
"""

import pandas as pd
import logging

class csv_storage:
    """Classe para gerenciar o armazenamento de dados em arquivos CSV."""
    
    @staticmethod
    def save(articles, filename):
        """
        Salva uma coleção de artigos em um arquivo CSV.
        
        Converte objetos NewsArticle em um DataFrame pandas e salva em CSV
        com encoding UTF-8 com BOM.
        
        Args:
            articles (list): Lista de objetos NewsArticle a serem salvos
            filename (str): Nome do arquivo CSV de destino
            
        Returns:
            None
            
        Nota:
            Em caso de erro, a exceção é capturada e registrada no log.
        """
        try:
            # Converte a lista de objetos para uma lista de dicionários
            data = [article.__dict__ for article in articles]
            # Cria um DataFrame pandas a partir dos dicionários
            df = pd.DataFrame(data)
            # Salva o DataFrame em arquivo CSV com encoding UTF-8 com BOM
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            logging.info(f"Dados salvos com sucesso em {filename}")
        except Exception as e:
            # Registra qualquer erro ocorrido durante o salvamento
            logging.error(f"Erro ao salvar CSV: {e}")