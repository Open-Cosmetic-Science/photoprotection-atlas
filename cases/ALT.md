# ALT-SPF • Auditoria 02

Fonte primária — [Reble et al., 2025](https://doi.org/10.1111/ics.70007), [tabelas 12 e 13](https://pmc.ncbi.nlm.nih.gov/articles/PMC12400023/). Reavaliação do estudo 2 com correção de viés a partir do estudo 1. Seleção exploratória feita depois da leitura. Este caso complementa o do ZnO e não constitui validação externa da hipótese de carga do filme.

## Procedimento

Execute `python -m unittest -v` e `python alt.py` na raiz. A pasta private/atlas recebe atlas.sqlite (ambos os estudos em tabelas próprias), alt.json e pares.csv. Nenhuma conexão externa. O arquivo cases/alt.csv contém médias publicadas. O desvio em escala logarítmica do método alternativo não entra nesta análise de ordenação.

Oito produtos PG e quatro padrões S2, P5, P6 e P8. Dezesseis amostras cegas correspondem a 12 identificadores distintos, pois há duplicatas em PG1. Para cada indicador, forme pares sem reposição de identificadores distintos. Compare o sinal das diferenças ISO e LED-HDRS. Exclua comparações entre indicadores. Uma célula ausente torna o contraste indisponível. Valores iguais na precisão publicada são empates.

| Recorte | Indicador | Mesma ordem | Inversão | Empate | Ausente |
|---|---|---:|---:|---:|---:|
| Produtos | FPS | 27 | 1 | 0 | 0 |
| Produtos | UVA-PF | 24 | 3 | 1 | 0 |
| PG1 apenas | FPS | 5 | 1 | 0 | 0 |
| PG1 apenas | UVA-PF | 5 | 1 | 0 | 0 |
| Incluindo padrões | FPS | 60 | 6 | 0 | 0 |
| Incluindo padrões | UVA-PF | 45 | 9 | 1 | 11 |

Os recortes se sobrepõem. Cada produto participa de vários pares. Esses pares não são observações independentes. Em P6 a referência ISO de UVA-PF está ausente, o que afeta 11 pares incluindo padrões.

## Quanto basta para mudar a decisão?

Para duas médias positivas A e B no mesmo método, o menor erro relativo simétrico que admite empate é |A−B|/(A+B), obtido de A(1−e)=B(1+e) quando A é maior. A coluna threshold contém a menor dessas frações entre os dois métodos. Quanto menor, mais frágil a ordem. É um cenário determinístico. Não é erro medido, significância nem probabilidade.

Em PG1_1 e PG1_3 o FPS médio ISO 24444 sobe de 29,3 para 39,4 enquanto o LED-HDRS cai de 33,0 para 32,2. O empate se torna possível a 1,227% no LED-HDRS. Para UVA-PF, o par invertido em PG1 é outro, PG1_2 e PG1_4. Mesmo grupo não implica filtros ou teores constantes.

Decisão de P&D — registrar a divergência e consultar réplicas por placa, participante e laboratório antes de escolher formulações. Não generalizar para eficácia clínica, causalidade, prevalência de inversões ou validação de métodos.

## Consulta de rastreabilidade

```sql
SELECT p.ep,p.a,p.b,p.threshold,v.table_no,v.iso,v.hdrs,w.iso,w.hdrs,s.url
FROM alt_pair p JOIN alt_source s USING(digest)
JOIN alt_value v ON p.digest=v.digest AND p.ep=v.ep AND p.a=v.name
JOIN alt_value w ON p.digest=w.digest AND p.ep=w.ep AND p.b=w.name
WHERE p.label='inversão' AND v.kind='product' AND w.kind='product';
```
