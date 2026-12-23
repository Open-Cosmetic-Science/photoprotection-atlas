#!/usr/bin/env python3
"""Triagem: os números que uma afirmação atribui a um DOI aparecem no artigo?

Compara com artigos sorteados do mesmo lote, para mostrar quanto do acerto
viria do acaso. Achar o número não prova o sentido; não achar não prova erro.

Entrada: CSV com as colunas id, doi e afirmacao, uma linha por par.
Uso: python conferencia/triagem_numeros.py pares.csv --saida triagem.csv
"""
import argparse
import csv
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import fontes

RE_RUIDO = [
    re.compile(r"10\.\d{4,9}/\S+|https?://\S+|\bPMC?\w*\d+"),
    re.compile(r"\b(tab(ela|le)?s?|fig(ura|ure)?s?|se[cç][aã]o|section|eq|p|pp|iso|n)"
               r"\.?\s*s?\d[\d.,\-–]*[a-z]?\b", re.I),
]


def canonico(n):
    """Forma única do número, ou None se for pouco distintivo.

    Descarta inteiros de até dois algarismos e anos. '1,234' é lido como milhar.
    """
    if re.fullmatch(r"[1-9]\d{0,2}([.,]\d{3})+", n):
        v = re.sub("[.,]", "", n)
    else:
        v = n.replace(",", ".")
    if v.count(".") > 1:
        return None
    if "." not in v and (len(v) < 3 or 1900 <= int(v) <= 2035):
        return None
    return float(v)


def numeros_da_afirmacao(texto):
    for padrao in RE_RUIDO:
        texto = padrao.sub(" ", texto)
    achados = re.findall(r"(?<![\w.,])\d+(?:[.,]\d+)*(?=[^\w]|[a-zµ%°]|$)", texto)
    return {c for n in achados if (c := canonico(n)) is not None}


def numeros_da_fonte(texto):
    """Mais tolerante: aceita as duas leituras de vírgula e ponto."""
    saida = set()
    for n in re.findall(r"\d+(?:[.,]\d+)*", texto.replace("·", ".")):
        partes = [n] + (n.split(",") if "," in n else [])
        saida |= {c for p in partes if (c := canonico(p)) is not None}
        if re.fullmatch(r"\d+[.,]\d+", n):
            saida.add(float(n.replace(",", ".")))
    return saida


def acaso(pares, textos, sorteios=20, semente=7):
    """Fração dos números achada em outros artigos do lote, sorteados."""
    rng, achados, total = random.Random(semente), 0, 0
    for doi, ns in pares:
        outros = [d for d in textos if d != doi]
        if not outros:
            return None
        for _ in range(sorteios):
            achados += len(ns & textos[rng.choice(outros)])
            total += len(ns)
    return achados / total if total else None


def main():
    ap = argparse.ArgumentParser(description="Triagem de números contra a fonte aberta.")
    ap.add_argument("entrada", help="CSV em UTF-8 com id, doi, afirmacao")
    ap.add_argument("--saida", default="triagem.csv")
    args = ap.parse_args()
    with open(args.entrada, newline="", encoding="utf-8-sig") as f:
        leitor = csv.DictReader(f)
        linhas = list(leitor)
        faltam = {"id", "doi", "afirmacao"} - set(leitor.fieldnames or [])
    if faltam:
        sys.exit("Colunas que faltam: " + ", ".join(sorted(faltam)))

    dois = sorted({d for r in linhas if (d := fontes.extrair_doi(r["doi"]))})
    with ThreadPoolExecutor(4) as grupo:
        baixadas = dict(zip(dois, grupo.map(lambda d: fontes.baixar(d, "xml"), dois)))
    textos = {d: numeros_da_fonte(corpo) for d, (alcance, xml) in baixadas.items()
              if alcance == "completo" and (corpo := fontes.corpo_xml(xml))}

    saida, pares = [], []
    for r in linhas:
        doi, ns = fontes.extrair_doi(r["doi"]), numeros_da_afirmacao(r["afirmacao"])
        faltantes = set()
        if doi not in textos:
            estado = "sem_texto"
        elif not ns:
            estado = "sem_numero_distintivo"
        else:
            faltantes = ns - textos[doi]
            estado = "ler" if faltantes else "todos_achados"
            pares.append((doi, ns))
        saida.append({"id": r["id"], "doi": doi, "estado": estado,
                      "numeros": " ".join(f"{n:g}" for n in sorted(ns)),
                      "nao_achados": " ".join(f"{n:g}" for n in sorted(faltantes))})
    with open(args.saida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "doi", "estado", "numeros", "nao_achados"])
        w.writeheader()
        w.writerows(saida)

    total = sum(len(ns) for _, ns in pares)
    print(f"pares: {len(linhas)}; com texto e número: {len(pares)}")
    if total:
        achados = sum(len(ns & textos[d]) for d, ns in pares)
        base = acaso(pares, textos)
        print(f"números achados na fonte: {achados}/{total}")
        print("achados em outro artigo ao acaso:", "lote com um artigo só" if base is None else f"{base:.0%}")
    print("relatório:", args.saida)


if __name__ == "__main__":
    main()
