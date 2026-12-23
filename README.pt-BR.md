# Open Photoprotection Atlas

**v0.1.0 · Teste com filmes sintéticos** | [English](README.md)

Dois filmes com média e variância iguais podem trocar de posição quando muda a carga óptica? Este exemplo permite reproduzir a inversão e testar quando o erro de aplicação torna a comparação inconclusiva.

## Como executar

Na raiz da pasta, use Python 3.10 ou superior sem otimização. Não há dependências externas.

```sh
python -m unittest -v
python filme.py
python diagnostico.py
```

O segundo comando cria ou substitui transmissao.csv com 801 pontos sintéticos entre 0 e 8. O terceiro avalia erros em sentidos opostos. O símbolo ? indica ordem indeterminada.

## Modelo e resultados esperados

X é a carga local de absorvedor dividida pela média. Seus valores são (3,9,15,21,27)/16. As frações de área são (0,5,0,7,0)/12 para A e (1,0,9,0,2)/12 para B. Ambos têm média 1 e variância 35/256.

Para carga óptica adimensional t, T = E[exp(−tX)]. Com z = exp(−3t/8), a diferença é

    T_A − T_B = exp(−3t/16) (1−z)^3 (2z−1) / 12

O único cruzamento positivo ocorre em 8 ln(2)/3. B transmite menos em t=1 e A em t=4. Com erros independentes de até ±0,2% em t, a primeira comparação fica indeterminada.

TA e TB são frações. TA_menos_TB_pp é a diferença em pontos percentuais. As referências são um filme uniforme e uma distribuição Gama ajustada pelos dois momentos. As duas bandas usam pesos iguais em 0,8t e 1,2t.

O modelo pressupõe absorção pura e perfil relativo fixo. Exclui espalhamento, redistribuição e fotoquímica. Não determina FPS clínico, segurança, dose ou eficácia de produtos. As bandas são ilustrativas. Todos os dados são sintéticos.

## Contribuições

Abra uma issue com previsão refutável, condições, procedência, direitos de reutilização e teste reproduzível. Separe medições de simulações. Preserve fórmulas privadas, dados pessoais e artigos restritos.

[Caso com dados publicados — ZnO e sensibilidade ao método](cases/README.md)

[Auditoria das evidências e avaliação cega](AUDITORIA.md)

[ALT-SPF • Estudo 2, ordenação dos produtos e sensibilidade](cases/ALT.md)

[Política da versão comunitária e testes de custo obrigatório zero](POLITICA_COMUNITARIA.md)

[Conferência de valores extraídos contra a fonte](conferencia/README.md)

## Licença

O código está sob [MIT](LICENSE). Textos e dados estão sob [CC BY 4.0](LICENSE-CC-BY-4.0). Os valores transcritos de artigos vêm de fontes CC BY 4.0 e exigem também o crédito aos autores: [cases/zno.csv](cases/README.md), [cases/alt.csv](cases/ALT.md) e [conferencia/exemplo.tsv](conferencia/README.md).
