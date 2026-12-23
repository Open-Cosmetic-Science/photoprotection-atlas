#!/usr/bin/env python3
"""Confere uma tabela de valores extraídos de artigos, linha a linha.

1. Estrutura: campos obrigatórios, forma do DOI, natureza declarada.
2. Trecho: o trecho literal existe no texto aberto da fonte?
3. Valor: os números do valor aparecem no próprio trecho?
4. Sentido: alertas para trocas comuns, como FPS por UVA-PF.

Passar aqui não prova que o valor está certo. O programa separa o que já tem
defeito visível; o resto ainda precisa de leitura. Ver METODO.md.

Uso: python conferencia/conferir_trechos.py entrada.tsv --saida relatorio.csv
"""
import argparse
import csv
import re
import sys
import time
from collections import Counter

import fontes

OBRIGATORIAS = ["id", "grandeza", "valor", "natureza", "doi_ou_url", "local_exato",
                "trecho_literal"]
OPCIONAIS = ["unidade", "incerteza", "condicoes", "metodo", "observacao"]
NATUREZAS = {"medido", "calculado", "declarado", "simulado", "digitalizado_de_figura"}
RE_NUMERO = re.compile(r"\d+(?:[.,]\d+)*")

ALERTAS = [
    ("grandeza fala em FPS, contexto fala em UVA-PF",
     re.compile(r"\b(spf|fps)\b", re.I),
     re.compile(r"\b(uva[- ]?pf|iso\s*24443|ppd)\b", re.I)),
    ("grandeza é de repetibilidade, contexto fala entre laboratórios",
     re.compile(r"\b(repetibilidade|repeatability|within|intra)\b", re.I),
     re.compile(r"\b(reprodutibilidade|reproducibility|between|inter|ring study)\b", re.I)),
]
RE_DERIVADO = re.compile(r"\b(calculad|estimad|ajustad|predit|simulad|modelo)\w*", re.I)


def numeros(texto):
    """Números do texto, com vírgula decimal e zeros finais uniformizados."""
    saida = set()
    for n in RE_NUMERO.findall(texto or ""):
        n = n.replace(",", ".")
        saida.add(n.rstrip("0").rstrip(".") if n.count(".") == 1 else n)
    return saida


def situar_trecho(trecho, texto):
    """'sim', 'parcial' (ao menos metade das janelas de cinco palavras) ou 'nao'."""
    alvo, texto = fontes.normalizar(trecho), fontes.normalizar(texto)
    if alvo and alvo in texto:
        return "sim"
    palavras = alvo.split()
    if len(palavras) < 6:
        return "nao"
    janelas = [" ".join(palavras[i:i + 5]) for i in range(0, len(palavras) - 4, 3)]
    achadas = sum(j in texto for j in janelas)
    return "parcial" if achadas * 2 >= len(janelas) else "nao"


def conferir_linha(linha, alcance, texto):
    campo = {c: (linha.get(c) or "").strip() for c in OBRIGATORIAS + OPCIONAIS}
    problemas = [f"campo vazio: {c}" for c in OBRIGATORIAS if not campo[c]]
    natureza = campo["natureza"].lower()
    if natureza and natureza not in NATUREZAS:
        problemas.append(f"natureza fora da lista: {natureza}")
    fonte = campo["doi_ou_url"]
    if fonte and not (fontes.extrair_doi(fonte) or re.match(r"https?://", fonte)):
        problemas.append("doi_ou_url não parece DOI nem URL")

    # Em valor calculado, o trecho traz os números de entrada, não o resultado.
    if natureza != "calculado" and campo["trecho_literal"]:
        faltam = numeros(campo["valor"]) - numeros(campo["trecho_literal"])
        if faltam:
            problemas.append("número do valor ausente do trecho: " + ", ".join(sorted(faltam)))
    if campo["valor"] and not numeros(campo["valor"]):
        problemas.append("valor sem número: confirmar se o desfecho é qualitativo")

    contexto = " ".join(campo[c] for c in
                        ("grandeza", "metodo", "condicoes", "observacao", "trecho_literal"))
    problemas += [aviso for aviso, na_grandeza, no_contexto in ALERTAS
                  if na_grandeza.search(campo["grandeza"]) and no_contexto.search(contexto)]
    if natureza == "medido" and RE_DERIVADO.search(contexto):
        problemas.append("natureza medido, mas o contexto sugere valor derivado")

    if not campo["trecho_literal"]:
        situacao = "sem_trecho"
    elif alcance not in ("completo", "resumo"):
        situacao = "nao_conferido"
    else:
        situacao = situar_trecho(campo["trecho_literal"], texto)
        if situacao == "nao" and alcance == "resumo":
            situacao = "nao_conferido"  # pode estar no corpo, que não foi lido
        elif situacao != "sim":
            problemas.append(f"trecho na fonte: {situacao}")
    return situacao, problemas


def main():
    ap = argparse.ArgumentParser(description="Confere trechos e valores contra a fonte aberta.")
    ap.add_argument("entrada", help="TSV em UTF-8")
    ap.add_argument("--saida", default="relatorio_conferencia.csv")
    ap.add_argument("--sem-rede", action="store_true", help="não baixa as fontes")
    args = ap.parse_args()

    with open(args.entrada, newline="", encoding="utf-8-sig") as f:
        leitor = csv.DictReader(f, delimiter="\t")
        linhas = list(leitor)
        faltam = [c for c in OBRIGATORIAS if c not in (leitor.fieldnames or [])]
    if faltam:
        sys.exit("Colunas que faltam: " + ", ".join(faltam))
    if not linhas:
        sys.exit("Tabela sem linhas.")

    baixadas, saida = {}, []
    for linha in linhas:
        doi = fontes.extrair_doi(linha["doi_ou_url"])
        if doi and doi not in baixadas and not args.sem_rede:
            baixadas[doi] = fontes.baixar(doi)
            time.sleep(0.3)
        alcance, texto = baixadas.get(doi, ("nao_consultada", ""))
        situacao, problemas = conferir_linha(linha, alcance, texto)
        saida.append({"id": linha["id"], "doi": doi, "alcance_da_fonte": alcance,
                      "trecho_na_fonte": situacao, "problemas": " | ".join(problemas),
                      "passou_na_maquina": "sim" if situacao == "sim" and not problemas else "nao"})
    with open(args.saida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(saida[0]))
        w.writeheader()
        w.writerows(saida)
    print("linhas:", len(saida))
    print("trecho na fonte:", dict(Counter(s["trecho_na_fonte"] for s in saida)))
    print("passaram na máquina:", sum(s["passou_na_maquina"] == "sim" for s in saida))
    print("relatório:", args.saida)


if __name__ == "__main__":
    main()
