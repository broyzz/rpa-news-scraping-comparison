"""
Arquivo principal do projeto de coleta de notícias financeiras.

Este módulo orquestra a execução de dois serviços:
1. Web Scraping: Extrai dados do Yahoo Finance
2. API: Coleta dados via NewsAPI

Os dados coletados são salvos em arquivos CSV para posterior análise.
"""

import logging
from infrastructure.browser_factory import BrowserFactory
from infrastructure.storage import csv_storage
from services.scraper_service import ScraperService
from services.api_service import ApiService

# Configuração do logging para acompanhamento de execução
logging.basicConfig(level=logging.INFO)

# Chave da API NewsAPI (deve ser substituída pela chave real)
__API_KEY = 'SUA_CHAVE_AQUI'

def run_task():
    """
    Função principal que executa os processos de coleta de dados.
    
    Realiza:
    - Inicialização do navegador Chrome via Selenium
    - Coleta de dados via Web Scraping (Yahoo Finance)
    - Coleta de dados via API (NewsAPI)
    - Salvamento dos dados em arquivos CSV
    """
    # Instancia o driver do navegador Chrome
    driver = BrowserFactory.get_driver()
    
    try:
        # --- PARTE 1: WEB SCRAPING ---
        # Executa o serviço de web scraping para extrair notícias do Yahoo Finance
        logging.info("Iniciando Web Scraping...")
        scraper = ScraperService(driver)
        web_data = scraper.execute(limit=5)
        # Salva os dados coletados em um arquivo CSV
        csv_storage.save(web_data, "dados_scraping.csv")

        # --- PARTE 2: API ---
        # Executa o serviço de API para extrair notícias da NewsAPI
        logging.info("Iniciando Coleta via API...")
        api = ApiService(api_key=__API_KEY)
        api_data = api.execute(limit=5)
        # Salva os dados coletados em um arquivo CSV
        csv_storage.save(api_data, "dados_api.csv")

    finally:
        # Garante que o navegador seja fechado mesmo se ocorrer erro
        driver.quit()
        logging.info("Processo finalizado.")

# Ponto de entrada do programa
if __name__ == "__main__":
    run_task()