# Pipeline de Qualidade de Dados de Pesquisa

**Português** · [English](README.en.md)

Auditar, limpar e modelar dados de pesquisa de campo para que alimentem relatórios para clientes.

> **Todos os dados deste repositório são sintéticos**, criados do zero pelo script
> `src/generate_synthetic_data.py`. Nenhuma escola, pessoa ou preço é real.

## Problema

Pesquisas de campo do tipo cliente oculto, em que visitantes preenchem um formulário longo
depois de cada visita, costumam chegar com problemas que impedem a análise:

- preços digitados de vários jeitos (`"R$ 2.500,00"`, `"2500 reais"`, `"-"`)
- a mesma categoria escrita de muitas formas diferentes
- campos de texto preenchidos com `"-"`, `"não"` ou `"0"`
- respostas que se contradizem (o tour recebe nota, mas "sem tour" está marcado)

Este projeto mostra um pipeline para auditar, limpar e modelar esse tipo de base.

## Dados

| Arquivo | Descrição |
|---|---|
| `data/synthetic/survey_raw.csv` | 400 respostas sintéticas com os mesmos tipos de erro |
| `data/synthetic/survey_clean.csv` | Saída do `clean.py` |
| `reports/profile.md` | Perfil das colunas da base bruta |
| `reports/issue_log.csv` | Uma linha por problema de qualidade, com categoria e status |

## Ferramentas

Python (pandas) · SQL (SQLite)

## Método

```
CSV bruto ──► perfil ──► padronização ──► regras de qualidade ──► log de problemas
                              │                                        │
                              └──────────► modelo em estrela (SQLite) ◄┘
```

1. **Perfil** (`clean.py`): percentual preenchido, valores distintos e percentual numérico por coluna.
2. **Padronização** (`clean.py`): uma regra explícita por coluna. Separa escola e cidade,
   converte preços no formato brasileiro, junta grafias em uma categoria, troca
   respostas vazias por nulo (não por zero) e calcula a duração da visita.
3. **Regras de qualidade** (`quality_rules.py`): contradição, cronologia, duração da visita,
   preços fora do padrão, preço ausente, matrícula igual à mensalidade e texto evasivo.
4. **Log de problemas**: todo alerta começa como `open`. Uma pessoa decide se corrige a
   cópia, pergunta à visitante, aprova ou refaz a visita. Nada é corrigido em silêncio.
5. **Modelo** (`sql/star_schema.sql`): uma tabela fato (visita) e cinco dimensões
   (escola, visitante, data, série e sistema de ensino).
6. **Análise** (`sql/analysis_queries.sql`): mensalidade por estado só com linhas limpas,
   visitantes que precisam de retorno e taxa de tour por sistema de ensino.

## Resultados

Nos dados sintéticos, o pipeline aponta cerca de 350 problemas em cerca de 265 das
400 respostas, separa o que pode ser corrigido do que precisa de revisão humana e
carrega um modelo em estrela pronto para consulta em SQL.

## Como rodar

```bash
pip install -r requirements.txt
./run_pipeline.sh
```

## O que aprendi

Aprendi que limpar dados é, antes de tudo, tomar decisões explícitas: cada coluna precisa de uma regra que outra pessoa consiga ler e repetir. Também aprendi a separar o que pode ser corrigido automaticamente do que precisa de revisão humana, registrando cada problema em vez de apagá-lo. A Biblioteconomia me ajudou aqui: padronizar categorias é muito parecido com construir um vocabulário controlado.
