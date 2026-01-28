# 🚀 Automação de Dados Financeiros: Web Scraping vs API

Este projeto automatiza a coleta de notícias financeiras utilizando duas abordagens distintas, permitindo comparar a eficiência e robustez entre a extração via interface (DOM) e via interface de programação (API). 

O projeto aplica os princípios de **Clean Architecture** e **SOLID**, garantindo baixo acoplamento, alta testabilidade e facilidade de manutenção.



## 🏗️ Estrutura Arquitetural

A separação de responsabilidades segue rigorosamente o padrão de camadas:
* **`domain/`**: Núcleo do negócio. Contém a entidade `NewsArticle`, independente de tecnologias externas.
* **`services/`**: Camada de aplicação. Contém os casos de uso `ScraperService` e `ApiService`.
* **`infrastructure/`**: Camada de suporte. Gerencia o `BrowserFactory` (Selenium), drivers e o `csv_storage`.
* **`main.py`**: Orquestrador (Entry Point) que executa o fluxo completo.

## 🛠️ Stack Tecnológica

* **Python 3.10+**
* **Selenium**: Automação de interface para scraping de SPAs e sites dinâmicos.
* **WebDriver Manager**: Gestão automatizada do ciclo de vida dos drivers.
* **Pandas**: Motor de transformação de dados e persistência estruturada.
* **Requests**: Consumo de API REST para integração de dados.

## 📋 Pré-requisitos e Setup

1.  **Browser:** Google Chrome instalado.
2.  **API Key:** Obtenha uma chave gratuita em [NewsAPI.org](https://newsapi.org/register).
3.  **Ambiente:**
    ```bash
    # Instalação das dependências
    pip install selenium webdriver-manager pandas requests
    
    ```
    ou utilizar o arquivo "requirements.txt"

## 🛡️ Diferenciais Técnicos (Resiliência & RPA)

Como um projeto voltado para alta disponibilidade, foram implementadas:

* **Estratégia de Fallback:** Caso os seletores CSS principais falhem (comum em portais dinâmicos), o script aciona uma rotina de contingência baseada em estrutura de tags semânticas.
* **Anti-Bot Meaures:** Configuração de `User-Agent` realista e desativação da flag `AutomationControlled` para minimizar o risco de bloqueios por WAFs.
* **Gerenciamento de Espera:** Uso de `WebDriverWait` (Explicit Waits) em vez de `time.sleep`, otimizando o tempo de execução e evitando `TimeoutExceptions` por oscilação de rede.
* **Arquitetura Desacoplada:** A persistência em CSV está isolada; a substituição para um banco de dados SQL ou NoSQL exigiria alteração apenas na camada de infraestrutura.

## 📊 Resultados Esperados

Ao finalizar a execução, o projeto consolida as informações em:
1.  `dados_scraping.csv` (Origem: Extração via DOM)
2.  `dados_api.csv` (Origem: Consumo via JSON/REST)

---
**Desenvolvido por:** Bruno - Senior RPA Developer
