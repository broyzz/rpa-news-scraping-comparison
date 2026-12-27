# Notícias financeiras: navegador, API ou RSS?

[![CI](https://github.com/broyzz/rpa-news-scraping-comparison/actions/workflows/ci.yml/badge.svg)](https://github.com/broyzz/rpa-news-scraping-comparison/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green.svg)](LICENSE)

Coleta notícias financeiras de três formas, salva em CSV e mostra quanto cada uma demorou e o que entregou.

> **In English:** collects financial news through a browser (Selenium), a REST API and an RSS feed, then compares
> speed, completeness and errors. Clean Architecture: each source implements the same small interface.

Execução real em 2026-12-26, sem chave da NewsAPI:

```text
fonte                      noticias  segundos  com_resumo  com_data  erro
Navegador (Yahoo Finance)  5         4.70      0%          0%
RSS                        5         0.25      100%        100%
```

É uma única medição, de sites diferentes. Ela mostra o custo de abrir um navegador, não qual site é melhor.

| Forma | Use quando | Cuidado |
|---|---|---|
| RSS | O site oferece um feed | Só traz as notícias recentes |
| API | Precisa pesquisar por assunto | Exige chave e tem limite de uso |
| Navegador | Não há outra opção | É mais lento e quebra quando o site muda |

## Como rodar

Requisitos: [uv](https://docs.astral.sh/uv/) e Google Chrome. O driver é baixado pelo Selenium.

```powershell
git clone https://github.com/broyzz/rpa-news-scraping-comparison.git
cd rpa-news-scraping-comparison
uv sync
uv run noticias
```

Sem o uv: `pip install .` em um ambiente virtual e depois `noticias`.

```powershell
uv run noticias --fontes rss --limite 20
uv run noticias --fontes navegador --mostrar-navegador
```

| Opção | Padrão | O que faz |
|---|---|---|
| `--fontes` | todas | `navegador`, `api` e/ou `rss` |
| `--limite` | `5` | Notícias por fonte, de 1 a 100 |
| `--saida` | `saidas` | Pasta dos CSVs |
| `--mostrar-navegador` | desligado | Mostra o Chrome durante a coleta |

O código de saída é 0 se tudo funcionou, 1 se alguma fonte falhou e 2 se nenhuma pôde rodar. Isso permite
usar o comando no Agendador de Tarefas.

## Configuração

Opcional. Copie o modelo com `Copy-Item .env.example .env` e preencha:

| Variável | Para quê |
|---|---|
| `NEWSAPI_KEY` | Chave gratuita da [NewsAPI](https://newsapi.org/register). Sem ela, essa fonte é pulada |
| `NEWSAPI_QUERY` | Assunto pesquisado. Padrão: `finance` |
| `RSS_URL` | Feed lido. Padrão: InfoMoney |

## Arquitetura

```text
src/noticias/
├── domain/          NewsArticle, CollectionResult e o contrato NewsSource
├── application/     coleta com medição e tabela comparativa
├── infrastructure/  Chrome, NewsAPI, RSS e CSV
└── __main__.py      comando que junta as partes
```

As dependências apontam para dentro: `domain` não conhece Selenium nem HTTP. Para criar uma fonte, escreva uma
classe com `name` e `fetch(limit)` e inclua em `build_source`.

- Se uma fonte falhar, as outras continuam e o erro aparece na comparação.
- Se as classes do Yahoo mudarem, o robô procura qualquer título dentro de um link.
- Textos da internet que o Excel leria como fórmula são neutralizados no CSV.

## Situação

| Parte | Como foi verificada |
|---|---|
| Navegador e RSS | Executados na internet em 2026-12-26; os testes usam páginas locais e respostas simuladas |
| NewsAPI | Só com respostas simuladas. Falta executar com uma chave real |

Antes de usar com frequência, confira os termos de uso de cada site.

## Desenvolvimento

```powershell
uv run pytest
uv run ruff check .
uv run mypy
```

Os testes abrem o Chrome, mas não acessam sites. Mudanças por versão no [CHANGELOG](CHANGELOG.md).

## Licença

[MIT](LICENSE)
