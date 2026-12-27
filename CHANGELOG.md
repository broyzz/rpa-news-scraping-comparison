# Histórico de mudanças

## 1.0.0 (2026-12-26)

### Adicionado
- Comparação de verdade entre as fontes: quantidade, tempo, resumos, datas e erros, em `comparacao.csv`.
- Coleta por RSS, que não precisa de chave nem de navegador.
- Comando `noticias`, com escolha de fontes, limite e pasta de saída.
- Configuração por `.env`, testes, CI e licença MIT.

### Corrigido
- A chave da NewsAPI ia no endereço, onde podia aparecer em logs. Agora vai no cabeçalho.
- Erros da NewsAPI eram tratados como "nenhuma notícia".
- Sem chave, o programa gravava uma notícia de exemplo como se fosse real. Agora a fonte é pulada.
- A falha de uma fonte interrompia as outras, e erros ao salvar o CSV eram escondidos.
- Notícias repetidas e textos que o Excel leria como fórmula.

### Removido
- `webdriver-manager`: o Selenium já baixa o driver.
- Pandas: o módulo `csv` do Python basta.
- A opção que escondia a automação do site. A coleta funciona sem ela.

### Atenção ao atualizar
- Os arquivos agora são `saidas/noticias_*.csv`, com colunas em português e a data de publicação.

## 0.1.0 (2026-01-28)
- Primeira versão, com Selenium e NewsAPI.
