# Auditoria 01 • Veículos com ZnO

Execute `python -m unittest -v` e depois `python evidence.py` na raiz. O comando cria atlas.sqlite localmente. O caso contém uma família de dados, quatro observações, seis afirmações e 14 ligações. Os valores são os de [Tabela 8](https://www.mdpi.com/2079-9284/13/5/282), registrados em cases/zno.csv. Consulte [a derivação e os limites](cases/README.md).

| ID | Comparação | Resultado | Linhas |
|---|---|---|---|
| F0 | FPS central | Inversão sustentada | L1, L2 |
| F1 | FPS com k = 1 | Inversão sustentada | L1, L2 |
| U0 | UVA-PF central | Inversão sustentada | L3, L4 |
| U1 | UVA-PF com k = 1 | Indeterminado | L3, L4 |
| D | Efeito causal da dose isolada | Indeterminado | L1, L2 |
| C | Superioridade em uso humano | Indeterminado | L1 a L4 |

Os códigos L1 a L4 seguem a ordem FPS por massa, FPS por volume, UVA-PF por massa e UVA-PF por volume. Os registros D e C são avaliações documentais explícitas, não inferências automatizadas. As outras quatro decisões são calculadas. A regra compara intervalos extremos, sem teste estatístico. A mesma fonte sustenta múltiplos contrastes e não equivale a replicação independente.

## Rastrear a conclusão U1

```sql
SELECT r.revision,r.claim,r.status,r.reason,o.id,o.protocol,o.a,o.e,s.url,s.ref
FROM review r JOIN link l USING(hash,revision,claim)
JOIN observation o USING(hash,id) JOIN source s USING(hash)
WHERE r.claim='U1' ORDER BY r.revision,o.id;
```

O hash representa o CSV com quebras de linha normalizadas. Ele não autentica a publicação. Uma versão nova da tabela exige conferência humana, nova referência e novo hash. Para revisar uma regra mantenha o histórico no Git e incremente a revisão no código. Reexecutar a mesma versão não duplica linhas. Não edite a base gerada manualmente.

## Avaliação cega

Este exemplo é de calibração. A equipe já viu os resultados. Para avaliar generalização, reserve estudos de outras famílias e fixe as questões antes de mostrar os resultados. Entregue apenas as perguntas aos executores, em sessões sem acesso ao Atlas ou gabarito. Preserve as respostas originais em local privado.

Prepare cópias de texto UTF-8 sem identificação, uma por participante, em private/entradas/. Confira cabeçalhos, assinaturas e autorreferências. Execute `python blind.py private/entradas private/lote01`. O programa embaralha os arquivos e mantém a chave separada. Só os nomes dos arquivos são ocultados automaticamente. O conteúdo pode revelar autoria. Envie ao avaliador apenas a pasta avaliador, o enunciado e a rubrica reservada. Congele a avaliação antes de consultar chave_privada.csv. Atribua notas por questão e registre cada extrapolação. A ferramenta não julga respostas nem aciona modelos.

## Origem do desenho

Implementação própria. Referências de método em [Frank Investigator](https://github.com/akitaonrails/frank_investigator/blob/d9fcdac44aa57ff1a3fe6df632ad425b5ccd1315/app/models/claim.rb), [AI Memory](https://github.com/akitaonrails/ai-memory/blob/05b14e803b955b6bbb8d3c8ebadfe4df1a5c205c/evals/fixtures/abstention/v1.json) e [protocolo de avaliação cega](https://github.com/akitaonrails/llm-non-coding-benchmark/blob/bc5f43a638053f5d8e6e78f9d2a69bf81e8e5771/docs/GRADING_PROTOCOL_20261027.md). Nenhum componente desses projetos foi instalado.
