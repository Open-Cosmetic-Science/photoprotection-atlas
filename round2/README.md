# Segunda rodada documental • 21/12/2026

## Teste local concluído

Fonte e elegibilidade em [ALT-SPF](../cases/ALT.md). Reproduza com python stress.py e python -m unittest na raiz. stress.csv contém 168 cenários, gerados por 2 indicadores × 14 recortes × 6 condições. Os recortes são o conjunto integral de 8 produtos sem padrões, a exclusão individual de cada produto e a exclusão de cada um dos cinco grupos presentes. Quando um grupo tem um único produto, sua exclusão repete a individual. Não contar cenários como replicações.

As condições são valores centrais, arredondamento assumido de ±0,05 unidade e variação relativa hipotética de ±1%, ±2%, ±5% e ±10%. Para cada par, se qualquer método admitir empate, classificar como indeterminado. A coluna unresolved inclui empates centrais. Valores ausentes têm coluna própria. Os limites não estimam a incerteza real.

| Condição | Inversões FPS / 28 | Indeterminados FPS | Inversões UVA-PF / 28 | Indeterminados UVA-PF |
|---|---:|---:|---:|---:|
| Central | 1 | 0 | 3 | 1 |
| Arredondamento | 1 | 0 | 3 | 1 |
| ±2% | 0 | 1 | 2 | 4 |
| ±5% | 0 | 4 | 2 | 5 |
| ±10% | 0 | 6 | 0 | 10 |

Todos os pares invertidos envolvem ao menos um produto PG1. Sem PG1 ficam 4 produtos e 6 pares, sem inversão central nos dois indicadores. Para avaliar o efeito de reduzir a amostra, subsets.csv enumera todos os 70 quartetos por indicador. Em 55 quartetos de FPS e 28 de UVA-PF não há inversão. Os quartetos se sobrepõem. São contagens descritivas, sem teste de significância ou atribuição causal à viscosidade. A seleção de PG1 foi posterior ao exame dos dados.

Decisão provisória — buscar comparações com veículos, filtros e quantidade controlados e dados por laboratório. Não usar PG1 como veto de formulação.
