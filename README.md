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

Use Python 3.12, venv e pip em Linux. Os testes de domínio usam a biblioteca padrão.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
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

Os seis testes passaram, incluindo a rejeição de pesos corrompidos e o treino em uma amostra reduzida. Cobertura parcial de 223/236 linhas (94,49%) em `dataset.py`, `train.py`, `triage/domain.py` e `triage/inference.py`.

O retreino completo em clone separado reproduziu o JSON byte a byte. Apenas a duração da vetorização e pontuação mudou nas métricas. O LinearSVM atingiu F1 macro de 88,20% na validação e 90,46% no teste reservado. O benchmark Scikit-learn com verificação dos arquivos Joblib está configurado no CI e aguarda execução, assim como a interface Streamlit.

Medição dos testes de domínio com `sys.monitoring` e linhas executáveis do módulo `trace` no CPython 3.14.4. A instalação completa em Python 3.12 e a cobertura com pytest-cov aguardam validação.

## Validação e contribuição

O fluxo [.github/workflows/ci.yml](.github/workflows/ci.yml) está configurado para push e pull request. Em pushes na main ou em tags v*, a publicação no GHCR usa o SHA do commit após os testes e a análise da imagem. A validação de containers e a captura da interface dependem de execução em ambiente com rede e Docker. Consulte [contribuição](CONTRIBUTING.md), [segurança](SECURITY.md) e [alterações](CHANGELOG.md).

Eduardo de Brito Ruas • Engenharia da Computação — Universidade de Brasília (UnB) • [MIT](LICENSE)
