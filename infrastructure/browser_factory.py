"""
Módulo responsável pela criação e configuração do navegador Selenium.

Utiliza o padrão Factory para centralizar a configuração do driver do Chrome.
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

class BrowserFactory:
    """Classe factory para criar instâncias configuradas do WebDriver Chrome."""
    
    @staticmethod
    def get_driver():
        """
        Cria e retorna um driver do Chrome com as opções configuradas.
        
        Configurações aplicadas:
        - Inicia a janela maximizada
        - Desabilita sinais de automação para evitar bloqueios
        
        Returns:
            webdriver.Chrome: Instância do driver Chrome configurado
        """
        # Define as opções de execução do Chrome
        options = Options()
        options.add_argument("--start-maximized")  # Inicia a janela maximizada
        options.add_argument("--disable-blink-features=AutomationControlled")  # Evita detecção de automação
        # options.add_argument("--headless") # Comentado: descomente para modo headless (sem GUI)
        
        # Cria e retorna o driver com o gerenciador de driver automático
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        return driver