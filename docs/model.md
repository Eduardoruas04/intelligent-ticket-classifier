# Cartão do modelo 1.0.0
Amostra sintética de 16 mil chamados. ticket_id é sequencial. title e description alimentam o classificador. category é o alvo. department vem do mapa de categorias. impact e urgency são sorteados, priority é derivada. opened_at e status contextualizam o registro. family identifica a estrutura textual e fica fora das características.

|Impacto / urgência|Baixo|Médio|Alto|
|---|---|---|---|
|Baixo|Baixa|Baixa|Média|
|Médio|Baixa|Média|Alta|
|Alto|Média|Alta|Crítica|

O gerador elimina descrições normalizadas repetidas. Famílias 0–13 formam o treino (11.164), 14–16 a validação (2.517) e 17–19 o teste (2.319). O vocabulário é ajustado dentro de cada uma das três dobras de treino, mantendo famílias inteiras. Frases curtas, temas, erros artificiais e contextos ainda compartilham palavras. O teste mede generalização entre estruturas do gerador.

Após normalização e remoção de palavras funcionais, a negação e termos como VPN são preservados. O vetor usa unigramas, bigramas e sequências de quatro caracteres, frequência logarítmica, IDF suavizado e norma L2. A versão portátil usa Python puro. A implementação LinearSVM é uma aproximação linear por SGD com perda hinge multiclasse, três épocas, sem termo explícito de regularização. Não equivale ao estimador LinearSVC do segundo experimento.

|Modelo|F1 macro de validação|Parâmetro escolhido por validação cruzada|
|---|---:|---|
|Maioria|0,0181|sem ajuste|
|Logística|0,8658|passo 0,6|
|NB multinomial|0,8627|suavização 0,05|
|LinearSVM|0,8820|passo 0,15|

A validação seleciona o maior F1 macro e a temperatura de softmax que minimiza a perda logarítmica na grade (0,15). O menor corte centesimal a partir de 0,50 com ao menos cem aceites e 97% de acerto foi 0,67. Texto sem termos conhecidos sempre exige revisão. A mesma validação serve à seleção e à calibração. Monitore o erro por classe e a proporção revisada antes de adotar o limiar fora da simulação.

A [matriz e as métricas](../triage/metrics.json) usam a ordem de TEAMS em domain.py, linhas reais e colunas previstas. No teste, Acesso e autenticação foi confundida 11 vezes com Segurança da Informação e 11 com Sistemas corporativos. Conta e portal são termos ambíguos. Pedir o sistema afetado e o erro observado pode ajudar. A auditoria local mediu cerca de 0,10 ms por chamado em sequência com normalização e inferência. O campo vector_score_ms mede apenas vetorização e pontuação.

O JSON contém pesos, vocabulário, parâmetros, rótulos e versão. O SHA-256 detecta divergência local. Para distribuição, fixe também o commit de origem. O benchmark opcional usa outro pipeline e exporta o estimador experimental e uma cópia dos pesos portáteis. Não há métricas publicadas para esse experimento.
