# Centro Inteligente de Monitoramento de Ativos (CMA) · Challenge Motiva · Sprint 1

## Equipe NexoTech

| Integrante | RM |
|---|---|
| Guilherme Augusto Ciconi Torquato | RM574912 |
| Jessica Marques Nazareth da Silva | RM575170 |
| Julio Cesar Victorio Fernandes | RM574452 |
| Matheus Luiz Neiva Rossilho Moysés | RM574836 |
| Nicolas Jordão Souza | RM575020 |

Opções de aprofundamento escolhidas: **1A** (análise de equipamentos), **2C** (índice de saúde), **3A** (regras de diagnóstico e priorização) e **3B** (tendência por regressão linear). O diagrama de arquitetura, pedido na opção 3C, também está no documento.

## 1. Problema e contexto

> **A preencher (Jessica).** Descrição do problema da Motiva e do contexto do desafio.

## 2. Frente 1 · Equipamentos, falhas e tipos de manutenção (opção 1A)

> **A preencher (Jessica).** CFTV, PMV, SAT, SCA e Callbox: função, falhas, dados monitorados e impacto da indisponibilidade; manutenção corretiva, preventiva e preditiva.

## 3. Dados usados para acompanhar os equipamentos

### 3.1 De onde vêm os dados

Todos os dados deste trabalho são **simulados pela equipe**. Nenhum valor veio da Motiva. As rodovias e os quilômetros servem só para dar uma localização a cada ativo, e as coordenadas são aproximadas.

A base é gerada pelo script [`dados/gerar_base.py`](dados/gerar_base.py), que usa apenas a biblioteca padrão do Python e uma semente fixa. Rodar o script de novo produz exatamente os mesmos arquivos, então todo número deste README pode ser refeito por qualquer pessoa:

```bash
python3 dados/gerar_base.py
```

São 18 equipamentos acompanhados por 12 meses, de dezembro de 2025 a novembro de 2026.

### 3.2 Como os registros estão organizados

A base tem três arquivos, ligados pelo identificador do ativo (`ativo_id`):

| Arquivo | O que guarda | Linhas |
|---|---|---|
| [`ativos.csv`](dados/ativos.csv) | cadastro: uma linha por equipamento | 18 |
| [`ocorrencias.csv`](dados/ocorrencias.csv) | cada falha, reparo, manutenção preventiva e inspeção | 373 |
| [`historico.csv`](dados/historico.csv) | resumo de cada equipamento em cada mês | 216 |

O histórico mensal não é sorteado à parte: ele é **calculado a partir das ocorrências**. O script confere, ao final, que o total de falhas do histórico é igual ao número de falhas registradas (136).

**Cadastro (`ativos.csv`)**

| Coluna | Significado |
|---|---|
| `ativo_id` | identificador único, com o tipo no prefixo (ex.: `PMV-002`) |
| `tipo` | CFTV, PMV, SAT, SCA ou Callbox |
| `rodovia`, `km`, `sentido`, `local` | onde o equipamento está e o que há naquele ponto |
| `latitude`, `longitude` | posição aproximada, para o mapa do painel |
| `data_instalacao` | de onde sai a idade do equipamento |
| `criticidade` | alta, média ou baixa: o impacto de ficar sem o equipamento naquele ponto |
| `estado_operacional` | situação em 30/11/2026: operando, operando com restrição ou fora de operação |
| `cenario_simulado` | comportamento usado na simulação (normal, degradação ou crítico) |

A **criticidade** não mede a condição do equipamento, e sim o quanto ele faz falta. Um painel de mensagens antes de uma serra com neblina é de criticidade alta mesmo funcionando perfeitamente; um Callbox em trecho rural pode estar em péssimo estado e ter criticidade baixa. Separar as duas coisas é o que permite cruzar condição e impacto nas regras de priorização (seção 6).

A coluna `cenario_simulado` existe só porque os dados são simulados: ela é o gabarito que permite conferir se o índice de saúde e as regras enxergam o que foi colocado na base. Em um sistema real ela não existiria.

**Ocorrências (`ocorrencias.csv`)**

| Coluna | Significado |
|---|---|
| `ocorrencia_id` | identificador do registro |
| `ativo_id` | equipamento a que o registro pertence |
| `data` | dia do registro |
| `tipo` | `falha`, `manutencao_corretiva`, `manutencao_preventiva` ou `inspecao` |
| `descricao` | o que falhou, ou o resultado da inspeção |
| `duracao_h` | horas que o equipamento ficou parado (falha) ou que o serviço levou |

No período há 136 falhas, 135 manutenções corretivas, 30 preventivas e 72 inspeções. Há uma corretiva a menos que o número de falhas porque uma falha do `PMV-002` ainda estava aberta na data de referência.

**Histórico mensal (`historico.csv`)**

| Coluna | Significado |
|---|---|
| `ativo_id`, `mes` | equipamento e mês (AAAA-MM) |
| `horas_mes` | total de horas do mês |
| `horas_indisponivel` | soma das horas parado por falha no mês |
| `disponibilidade_pct` | 100 × (1 − horas indisponível ÷ horas do mês) |
| `alarmes` | quantidade de alarmes emitidos no mês |
| `falhas` | quantidade de falhas no mês |
| `horas_reparo_media` | horas indisponível ÷ falhas: tempo médio para voltar a funcionar |
| `dias_desde_preventiva` | dias, no fim do mês, desde a última manutenção preventiva |

### 3.3 Os 18 equipamentos

| Ativo | Tipo | Rodovia e km | Local | Criticidade | Estado em 30/11/2026 | Cenário simulado |
|---|---|---|---|---|---|---|
| CFTV-001 | CFTV | SP-348 km 23 norte | trecho urbano de tráfego intenso | alta | operando | normal |
| CFTV-002 | CFTV | SP-348 km 48 sul | serra, sujeito a neblina | alta | operando com restrição | degradação |
| CFTV-003 | CFTV | SP-330 km 62 norte | trecho rural | baixa | operando | normal |
| CFTV-004 | CFTV | SP-330 km 26 sul | acesso a marginal | média | operando | crítico |
| CFTV-005 | CFTV | SP-348 km 95 norte | praça de pedágio | média | operando | normal |
| PMV-001 | PMV | SP-348 km 30 norte | antes de saída para rota alternativa | alta | operando | normal |
| PMV-002 | PMV | SP-348 km 52 sul | serra, sujeito a neblina | alta | fora de operação | crítico |
| PMV-003 | PMV | SP-330 km 38 norte | trecho urbano | média | operando | degradação |
| PMV-004 | PMV | SP-330 km 88 sul | trecho rural | baixa | operando | normal |
| SAT-001 | SAT | SP-348 km 40 norte | trecho de tráfego intenso | média | operando | normal |
| SAT-002 | SAT | SP-330 km 55 sul | trecho rural | baixa | operando com restrição | degradação |
| SAT-003 | SAT | SP-348 km 120 norte | trecho rural | baixa | operando | normal |
| SCA-001 | SCA | SP-348 km 50 sul | serra, sujeito a neblina | alta | operando | normal |
| SCA-002 | SCA | SP-330 km 72 norte | baixada sujeita a alagamento | média | operando | degradação |
| SCA-003 | SCA | SP-348 km 150 sul | trecho rural | baixa | operando | normal |
| CBX-001 | Callbox | SP-348 km 49 sul | serra, sem sinal de celular | alta | operando com restrição | degradação |
| CBX-002 | Callbox | SP-330 km 80 norte | trecho rural | baixa | operando | crítico |
| CBX-003 | Callbox | SP-348 km 110 norte | trecho rural | média | operando | normal |

### 3.4 Os três cenários

Cada equipamento segue um de três comportamentos, que correspondem às situações pedidas no enunciado:

- **Normal** (10 ativos): falha rara, poucos alarmes, preventiva em dia a cada seis meses.
- **Degradação** (5 ativos): começa parecido com o normal e piora mês a mês. Falhas, alarmes e tempo de reparo crescem em linha reta ao longo do ano.
- **Crítico** (3 ativos): já começa o período com falhas frequentes e reparos demorados, e a preventiva está vencida desde antes de dezembro de 2025.

A tabela compara o primeiro e o último trimestre. Os números saem do `historico.csv`.

| Cenário | Ativos | Período | Disponibilidade média | Falhas por mês | Alarmes por mês | Dias sem preventiva |
|---|---|---|---|---|---|---|
| normal | 10 | dez/2025 a fev/2026 | 100,0% | 0,07 | 3,6 | 94 |
| normal | 10 | set a nov/2026 | 100,0% | 0,03 | 4,4 | 94 |
| degradação | 5 | dez/2025 a fev/2026 | 99,8% | 0,27 | 5,9 | 120 |
| degradação | 5 | set a nov/2026 | 97,6% | 1,33 | 15,6 | 66 |
| crítico | 3 | dez/2025 a fev/2026 | 93,6% | 2,11 | 17,3 | 332 |
| crítico | 3 | set a nov/2026 | 84,6% | 2,67 | 28,1 | 606 |

O cenário de degradação é o mais importante para o CMA. No começo do ano esses equipamentos são quase indistinguíveis dos normais (99,8% de disponibilidade), e é a evolução no tempo que mostra o problema. É essa evolução que a regressão linear da seção 7 procura.

Dois equipamentos foram incluídos de propósito para representar a situação descrita no enunciado, em que a quantidade de alarmes engana:

- **`CFTV-005`** emitiu 174 alarmes no ano, mais que qualquer equipamento normal, e teve 0 falhas. Muitos alarmes, nenhum risco imediato.
- **`CFTV-002`** fechou novembro com 12 alarmes no mês, menos que o `CFTV-005`, mas sua disponibilidade caiu de 99,5% para 92,4% e ele acumulou 10 falhas. Parece estável pelo número de alarmes, e está se degradando em um ponto de criticidade alta.

Um indicador baseado só em contagem de alarmes colocaria esses dois na ordem errada.

### 3.5 Exemplos de registros

Quatro meses do `CFTV-002` no histórico:

| ativo_id | mes | horas_indisponivel | disponibilidade_pct | alarmes | falhas | horas_reparo_media | dias_desde_preventiva |
|---|---|---|---|---|---|---|---|
| CFTV-002 | 2025-12 | 4.0 | 99.5 | 6 | 1 | 4.0 | 81 |
| CFTV-002 | 2026-04 | 0 | 100.0 | 8 | 0 | 0.0 | 19 |
| CFTV-002 | 2026-08 | 0 | 100.0 | 14 | 0 | 0.0 | 142 |
| CFTV-002 | 2026-11 | 54.5 | 92.4 | 12 | 4 | 13.6 | 51 |

Últimos registros do mesmo equipamento nas ocorrências:

| ocorrencia_id | ativo_id | data | tipo | descricao | duracao_h |
|---|---|---|---|---|---|
| OC-0346 | CFTV-002 | 2026-11-11 | falha | perda do sinal de vídeo | 18.0 |
| OC-0347 | CFTV-002 | 2026-11-11 | manutencao_corretiva | reparo após falha | 18.0 |
| OC-0349 | CFTV-002 | 2026-11-14 | inspecao | desgaste observado | 1.0 |
| OC-0372 | CFTV-002 | 2026-11-30 | falha | falha na fonte de alimentação | 12.5 |
| OC-0373 | CFTV-002 | 2026-11-30 | manutencao_corretiva | reparo após falha | 12.5 |

### 3.6 Limites da simulação

- O histórico é mensal. Um sistema real receberia alarmes e leituras em tempo quase contínuo.
- Uma falha que atravessa a virada do mês tem todas as horas contadas no mês em que começou.
- Os alarmes são só contados por mês; não há um registro individual para cada alarme.
- Os valores foram escolhidos para separar bem os três cenários. Dados reais teriam mais ruído e casos ambíguos.

## 4. Frente 2 · Índice de saúde e organização dos registros (opção 2C)

> **A preencher (Guilherme).** Variáveis, pesos justificados, fórmula do índice de 0 a 100 e cálculo em três equipamentos da base; organização dos registros com busca e ordenação.

## 5. Arquitetura do CMA

![Arquitetura do CMA](docs/arquitetura-cma.png)

O CMA foi dividido em cinco camadas. Cada uma recebe o resultado da anterior, o que permite desenvolver e testar uma de cada vez.

| Camada | Responsabilidade | O que entrega |
|---|---|---|
| 1. Fontes de dados | Equipamentos em campo informam estado e alarmes; a equipe de manutenção registra falhas, reparos, preventivas e inspeções; o cadastro diz o que é cada ativo, onde está e qual a sua criticidade. | registros brutos |
| 2. Aquisição | Recebe os registros, confere se os campos obrigatórios existem e se as datas fazem sentido, descarta duplicados e padroniza os nomes. | registros conferidos |
| 3. Organização | Guarda cadastro, ocorrências e histórico mensal ligados pelo `ativo_id`. Permite buscar um equipamento pelo identificador e ordenar por qualquer indicador. | base consultável |
| 4. Análise e decisão | Calcula o índice de saúde de cada equipamento, estima a tendência do índice no tempo e cruza o resultado com a criticidade para chegar a uma ação recomendada. | índice, previsão e prioridade |
| 5. Apresentação | Mostra os resultados no painel e entrega à manutenção uma fila ordenada por prioridade. | painel e fila de manutenção |

**Fluxo das informações.** Os dados sobem das fontes para a aquisição e, depois de conferidos, ficam na base. A análise lê dois tipos de informação: o histórico, que alimenta o índice de saúde, e a criticidade, que entra direto no diagnóstico. O índice alimenta a tendência, e os dois chegam ao diagnóstico, que decide a ação. O painel recebe índices e previsões; a fila de manutenção recebe as prioridades.

**O ciclo se fecha.** Quando a manutenção executa um serviço, ele volta ao sistema como um novo registro de manutenção. No mês seguinte o índice do equipamento reflete o reparo, e é assim que se consegue verificar se a recomendação funcionou. Essa é a rastreabilidade pedida na pergunta central do Challenge: toda recomendação pode ser ligada aos dados que a geraram e ao que aconteceu depois.

**Por que essa divisão.** A validação fica separada da análise porque um registro errado (data no futuro, equipamento que não existe no cadastro) contaminaria o índice sem que ninguém percebesse. O índice fica separado das regras porque são decisões diferentes: o índice responde "como está o equipamento" e as regras respondem "o que fazer com ele", e a segunda depende da criticidade, que não tem relação com a condição.

## 6. Regras de diagnóstico e priorização (opção 3A)

> **A preencher (Nicolas).** Matriz índice × criticidade com as ações monitorar, inspecionar, programar manutenção e priorizar atendimento; três exemplos (normal, atenção e crítico) com equipamentos da base.

## 7. Tendência e previsão (opção 3B)

> **A preencher (Julio).** Regressão linear simples do índice ao longo dos meses: variáveis, exemplo com dados da base, inclinação e previsão de quando o índice cruza o limite.

## 8. Painel operacional

> **A preencher (Julio).** Funcionalidades e visualizações: gráficos de tendência, comparação dos índices de saúde e mapa dos ativos.

## 9. Papel da análise computacional e da Inteligência Artificial

> **A preencher (Julio).** O que é calculado por regra e fórmula, onde entra a previsão e qual o papel da IA na solução.

## 10. Plano para a Sprint 2

Na Sprint 2 a proposta deste documento vira um protótipo que roda. A ordem segue as camadas da arquitetura, de baixo para cima, porque cada etapa depende da anterior.

| Ordem | Funcionalidade | Depende de | Responsável |
|---|---|---|---|
| 1 | Leitura e validação dos três arquivos da base | — | Matheus |
| 2 | Consulta: busca de um ativo pelo identificador e ordenação por indicador | 1 | Guilherme |
| 3 | Cálculo do índice de saúde por equipamento e por mês | 1 | Guilherme |
| 4 | Classificação e ação recomendada (índice × criticidade) | 3 | Nicolas |
| 5 | Regressão linear do índice e previsão de cruzamento do limite | 3 | Julio |
| 6 | Fila de manutenção ordenada por prioridade | 4 e 5 | Nicolas |
| 7 | Painel: tendência, comparação dos índices e mapa | 3 a 6 | Julio e Jessica |
| 8 | Testes com os três cenários e documentação | todos | Jessica e Matheus |

**Tecnologias.** Python 3, usando só a biblioteca padrão para leitura dos dados, índice, regras e regressão. A regressão linear simples será implementada com a fórmula, sem biblioteca pronta, para que a equipe saiba explicar cada passo da conta. Os dados continuam em CSV, que é suficiente para 18 ativos e pode ser aberto em qualquer planilha. Para os gráficos e o mapa do painel será usada uma biblioteca de visualização, a definir no início da Sprint 2.

**Como saber se funcionou.** A coluna `cenario_simulado` serve de gabarito: os dez equipamentos normais devem terminar classificados como normais, os cinco em degradação devem ser apontados antes de ficarem críticos, e o `PMV-002` (crítico, criticidade alta, fora de operação) deve aparecer no topo da fila.

## Estrutura do repositório

```
dados/
  gerar_base.py      gera os três arquivos abaixo
  ativos.csv
  ocorrencias.csv
  historico.csv
docs/
  arquitetura-cma.png
  arquitetura-cma.svg
  gerar_diagrama.py  desenha o diagrama
```

## Referências

> **A preencher (todos).** Cada fonte citada precisa ter sido aberta e conferida por quem a usou.
