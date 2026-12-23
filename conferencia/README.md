# Conferência contra a fonte

[Método e regras](METODO.md). Dois programas em Python 3.10+, sem dependências externas. Esta pasta traz método e código; nenhuma base de extração acompanha.

Na raiz do repositório:

```sh
python conferencia/conferir_trechos.py conferencia/exemplo.tsv --saida relatorio.csv
python conferencia/triagem_numeros.py pares.csv --saida triagem.csv
```

**conferir_trechos.py** lê um TSV com `id`, `grandeza`, `valor`, `natureza`, `doi_ou_url`, `local_exato` e `trecho_literal`. São opcionais `unidade`, `incerteza`, `condicoes`, `metodo` e `observacao`. Com `--sem-rede`, faz só a parte que não depende da fonte.

**triagem_numeros.py** lê um CSV com `id`, `doi` e `afirmacao`. Mostra quais números não aparecem no artigo e compara o acerto com artigos sorteados do mesmo lote.

## O exemplo

As três linhas de `exemplo.tsv` usam a tabela 12 de [Reble et al., 2025](https://doi.org/10.1111/ics.70007), CC BY 4.0. EX-1 está certa. EX-2 e EX-3 têm erros colocados de propósito: um valor que o trecho não contém e um trecho alterado. O resultado esperado é uma linha aprovada e duas apontadas.

## Limites

- O texto vem do depósito aberto do PMC. Sem ele, usa-se o resumo do OpenAlex; se o trecho não estiver no resumo, a linha fica `nao_conferido`, não reprovada.
- `falha` indica problema de rede ou do serviço. Repita antes de concluir algo.
- Os alertas de sentido procuram palavras e erram para os dois lados.
- `passou_na_maquina` não significa valor correto. Um trecho verdadeiro pode provar outra coluna da tabela.
- Os DOIs consultados são enviados ao OpenAlex. O conteúdo da sua tabela não é.
