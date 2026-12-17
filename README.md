# Central • Triagem inteligente

![Python](https://img.shields.io/badge/Python-3.12-315a80) [![MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-00796b)](LICENSE)

O serviço sugere categoria, equipe e prioridade para chamados em português. A revisão humana protege os casos ambíguos. Todos os textos são sintéticos.

~~~mermaid
flowchart LR
 G[dataset.py] --> T[train.py]
 T --> J[JSON e SHA-256]
 J --> I[triage/inference.py]
 I --> S[Streamlit e Plotly]
 I --> A[API por cópia versionada]
 G --> B[benchmark.py e Joblib]
~~~

**Resultado da versão 1.0.0** • teste reservado com 2.319 textos. Acurácia 90,47%, precisão macro 90,85%, recall macro 90,37%, F1 macro 90,46% e F1 ponderado 90,56%. Foram encaminhados 258 casos para revisão. Entre os 2.061 aceitos, 97,67% tiveram categoria correta. O gerador compartilha vocabulário entre famílias, o que limita a validade externa.

## Execução com Docker

Com Make, Python 3, Docker Engine e Compose v2, execute na raiz do clone.

~~~bash
make up
~~~

Abra [http://127.0.0.1:8502](http://127.0.0.1:8502). Para encerrar preservando volumes, use `docker compose down`.

## Execução local

Use uv e Make em Linux. Os testes de domínio usam a biblioteca padrão.

~~~bash
uv venv --python 3.12 --seed .venv312
source .venv312/bin/activate
make install
make test
python3 dataset.py
make run
~~~

## Demonstração e estrutura

O modelo já acompanha o código. Experimente o título “Impressora” com a descrição “Não imprime, fila travada”. Para CSV, envie title,description,impact,urgency. Os níveis aceitos são Baixo, Médio e Alto. O histórico fica na sessão.

**Arquivos** • dataset.py cria os textos. train.py compara quatro classificadores lineares e de referência com Python puro. triage/ contém regras, inferência e pesos. audit.py mede a decisão final. app.py renderiza a triagem individual, lote e avaliação. Veja o [relatório do modelo e dicionário](docs/model.md).

~~~bash
python3 train.py
python3 audit.py
python3 benchmark.py
~~~

O treino substitui pesos e métricas locais. Revise a versão antes de distribuir. O experimento complementar usa Scikit-learn, NLTK, Pandas, NumPy, Matplotlib e Seaborn. Ele exporta dois arquivos Joblib em data/ quando executado. Carregue apenas artefatos confiáveis.

## Validação local

Python 3.12.16 no Ubuntu, com pytest-cov e Docker Compose. Os seis testes passaram com 203 de 212 instruções cobertas (95,75%) em `dataset.py`, `train.py` e `triage/`. A auditoria do modelo 1.0.0 confirmou a acurácia nos 2.319 exemplos reservados. O Streamlit classificou o exemplo de impressora.

O benchmark independente do Scikit-learn selecionou hiperparâmetros com três partições por família e avaliou 2.517 exemplos de validação.

| Estimador | F1 macro |
|---|---:|
| DummyClassifier | 1,81% |
| LogisticRegression | 89,02% |
| MultinomialNB | 86,74% |
| LinearSVC (C = 0,5) | 89,89% |

O Joblib preservou as previsões do melhor pipeline e o conteúdo do modelo portátil após a recarga. A API usa o modelo portátil. [Matriz de confusão da validação](docs/validation.png).

![Captura da aplicação em Chromium](docs/interface.png)

## Validação e contribuição

O fluxo [.github/workflows/ci.yml](.github/workflows/ci.yml) está configurado para push e pull request. Em pushes na main ou em tags v*, a publicação no GHCR usa o SHA do commit após os testes e a análise da imagem. Consulte [contribuição](CONTRIBUTING.md), [segurança](SECURITY.md) e [alterações](CHANGELOG.md).

Eduardo de Brito Ruas • Engenharia da Computação — Universidade de Brasília (UnB) • [MIT](LICENSE)
