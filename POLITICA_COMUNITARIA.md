# Versão comunitária · critérios de incorporação

Meta aprovada em 22/12/2026. O custo obrigatório de software e serviços para executar o núcleo deve ser R$ 0, considerando computador e acesso à internet já disponíveis. Energia, hardware e trabalho continuam tendo custo.

## Critérios de decisão

- O núcleo deve executar em CPU local sem cartão, conta externa, GPU obrigatória, assinatura, chave de API ou cota promocional. Manter exemplos e testes reproduzíveis mesmo quando serviços externos falharem.
- ChatGPT, Claude, Co-Scientist e outros recursos de desenvolvimento são opcionais. Uma instalação comunitária deve funcionar sem eles. Nuvem e aceleração são extensões opcionais com alternativa local documentada.
- Antes de adotar dependências, registrar versão, origem, manutenção, dependências transitivas, requisitos de máquina, tempo, memória e ganho frente a uma referência simples. Identificar medições ausentes.
- Verificar separadamente código, dados, documentação, pesos e saídas. Registrar licença, atribuição, redistribuição, uso comercial e compatibilidade. Licença incerta impede redistribuir o material até esclarecimento. Gratuidade por si só não autoriza incorporação.
- Manter fórmulas privadas, dados pessoais, credenciais e textos restritos fora da distribuição. Esta política não concede licença nem autoriza tornar o repositório público.

## Registro por componente

| Classe | Condição de uso | Destino |
|---|---|---|
| A | Livre e executável localmente sem cobrança | Candidato ao núcleo após testes e revisão de direitos |
| B | Gratuito com restrições de cota, acesso ou uso | Opcional, com alternativa local |
| C | Exige infraestrutura ou serviço pago para o caso avaliado | Fora do caminho obrigatório |
| D | Incompatibilidade confirmada com a distribuição planejada | Excluir da distribuição |

Quando faltarem evidências, registrar pendente, a lacuna e a condição para decidir. Não atribuir classe A por presunção.

## Teste de reprodução

Em cópia descartável completa, com a pasta round2 presente, executar na raiz. Os scripts regeneram arquivos locais.

```sh
python -S -m unittest -q
python -S filme.py
python -S diagnostico.py
python -S evidence.py
python -S stress.py
```

Referência versão 0.1.0 com a pasta conferencia, Python 3.13.18, com carregamento automático de pacotes externos desativado. Passaram 46 testes. Foram gerados 801 pontos sintéticos, atlas.sqlite, 168 cenários e 140 linhas de quartetos. Isso não certifica execução em rede isolada nem cobre a extensão experimental de química molecular. Repetir antes de cada lançamento. Para módulos opcionais, testar também a instalação sem eles.
