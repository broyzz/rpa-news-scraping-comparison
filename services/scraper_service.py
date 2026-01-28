"""
Módulo de serviço para web scraping de notícias financeiras.

Utiliza Selenium para extrair artigos de notícias do site Yahoo Finance
de forma dinâmica e robusta, com suporte a fallback em caso de mudanças
na estrutura HTML.
"""

import time
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from domain.news_article import NewsArticle

class ScraperService:
    """
    Serviço de web scraping para extrair notícias do Yahoo Finance.
    
    Utiliza Selenium WebDriver para navegar e extrair dinamicamente
    artigos de notícias do Yahoo Finance News.
    """
    
    def __init__(self, driver):
        """
        Inicializa o serviço com um driver Selenium.
        
        Args:
            driver (webdriver.Chrome): Driver do navegador Chrome configurado
        """
        self.driver = driver
        # URL da página de notícias financeiras do Yahoo Finance
        self.url = "https://finance.yahoo.com/news/"
        
        # Seletores CSS/XPath para encontrar elementos na página
        # Usando seletores genéricos para melhor robustez a mudanças no HTML
        self.CONTAINER_LISTA = (By.CSS_SELECTOR, "div#fin-stream-contents ul")  # Container principal da lista
        self.ITENS_NOTICIA = (By.CSS_SELECTOR, "li.stream-item")  # Itens individuais de notícias
        self.LINK_TITULO = (By.TAG_NAME, "h3")  # Tag de título dentro de cada item

    def execute(self, limit=5):
        """
        Executa o web scraping da página de notícias do Yahoo Finance.
        
        Navega até a página, aguarda o carregamento dinâmico do conteúdo
        e extrai artigos de notícias. Em caso de falha, utiliza um método
        alternativo (fallback) para garantir a coleta de dados.
        
        Args:
            limit (int): Número máximo de artigos a extrair. Padrão: 5
            
        Returns:
            list: Lista de objetos NewsArticle extraídos da página
        """
        try:
            # Acessa a página de notícias do Yahoo Finance
            self.driver.get(self.url)
            logging.info("Página aberta. Realizando scroll para carregar notícias...")

            # Realiza scroll para garantir que o conteúdo dinâmico seja carregado
            self.driver.execute_script("window.scrollTo(0, 500);")
            # Aguarda um momento para o renderizador processar o conteúdo
            time.sleep(2)

            articles = []
            # Cria um WebDriverWait com timeout de 15 segundos para esperar elementos
            wait = WebDriverWait(self.driver, 15)
            
            # Aguarda até que os itens de notícias apareçam na página
            elements = wait.until(EC.presence_of_all_elements_located(self.ITENS_NOTICIA))
            
            logging.info(f"Encontrados {len(elements)} elementos potenciais.")

            # Itera sobre cada elemento encontrado
            for item in elements:
                # Interrompe se atingiu o limite de artigos
                if len(articles) >= limit:
                    break
                    
                try:
                    # Extrai o título (tag H3) e o link (tag A) do item
                    tag_h3 = item.find_element(*self.LINK_TITULO)
                    tag_a = item.find_element(By.TAG_NAME, "a")
                    
                    titulo = tag_h3.text
                    link = tag_a.get_attribute("href")
                    
                    # Valida se o título e link foram extraídos com sucesso
                    if titulo and link:
                        articles.append(NewsArticle(
                            title=titulo, 
                            link=link, 
                            summary="Extraído via Web Scraping", 
                            source="Web Scraping"
                        ))
                except Exception:
                    # Se um item falhar, continua para o próximo
                    continue

            return articles

        except Exception as e:
            # Em caso de erro, utiliza o método fallback
            logging.error(f"Erro ao localizar elementos: {e}")
            # Fallback: Tenta extrair usando seletores alternativos
            return self._fallback_extraction(limit)

    def _fallback_extraction(self, limit):
        """
        Método de contingência para extração quando o seletor principal falha.
        
        Este método é executado quando os seletores CSS padrão não conseguem
        encontrar os elementos esperados. Utiliza uma estratégia mais genérica
        buscando todas as tags H3 da página.
        
        Args:
            limit (int): Número máximo de artigos a extrair
            
        Returns:
            list: Lista de objetos NewsArticle extraídos com a estratégia alternativa
        """
        logging.warning("Iniciando extração de contingência (fallback)...")
        articles = []
        # Busca todas as tags H3 da página (títulos genéricos)
        h3_elements = self.driver.find_elements(By.TAG_NAME, "h3")
        
        # Itera sobre as tags H3 encontradas
        for h3 in h3_elements[:limit]:
            try:
                # Tenta encontrar um link pai (tag <a>) para o H3
                parent_a = h3.find_element(By.XPATH, "./..") 
                link = parent_a.get_attribute("href")
                # Se encontrou um link válido, cria um artigo
                if link:
                    articles.append(NewsArticle(h3.text, link, "Extração Fallback", "Web Scraping"))
            except:
                # Continua se não conseguir extrair o link
                continue
        return articles