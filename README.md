# Open Photoprotection Atlas

**v0.1.0 · Synthetic film benchmark** | [Português](README.pt-BR.md)

Can two absorber distributions with the same mean and variance exchange rank as optical load changes? This small Python benchmark gives an exact counterexample and tests whether measurement uncertainty can hide the reversal.

## Reproduce

From the repository root with Python 3.10+ and no external dependencies, run without optimization.

```sh
python -m unittest -v
python filme.py
python diagnostico.py
```

The second command creates or replaces transmissao.csv with 801 synthetic points from 0 to 8. The third tests worst-case load errors. In the output, ? means unresolved ordering.

## Model and expected results

X is local absorber load relative to its mean. Its five possible values are (3,9,15,21,27)/16. Area weights are (0,5,0,7,0)/12 for A and (1,0,9,0,2)/12 for B. Both means are 1 and both variances are 35/256.

For dimensionless optical load t, take T = E[exp(−tX)]. With z = exp(−3t/8), direct subtraction gives

    T_A − T_B = exp(−3t/16) (1−z)^3 (2z−1) / 12

The only positive crossing is 8 ln(2)/3. B transmits less at t=1 and A at t=4. Allowing independent relative errors of ±0.2% in t makes the first ordering uncertain.

CSV columns TA and TB are fractions. TA_menos_TB_pp is the difference in percentage points. uniforme and gama_mesmos_momentos are uniform and moment-matched Gamma baselines. duas_bandas_A and duas_bandas_B average responses at 0.8t and 1.2t with equal weights.

The model assumes pure absorption and fixed relative distributions. It excludes scattering, redistribution and photochemistry. It cannot establish clinical SPF, product safety, dose or efficacy. The two bands are illustrative. No private or experimental data are included.

## Contribute

Open an issue with a falsifiable prediction, conditions, provenance, reuse rights and a minimal reproducible test. Keep measured and simulated quantities separate. Do not upload proprietary formulas, personal data or restricted papers.

[Published data case — ZnO and method sensitivity](cases/README.md)

[Evidence ledger and blinded evaluation guide (Portuguese)](AUDITORIA.md)

[ALT-SPF study 2 • Pairwise ranks and sensitivity (Portuguese)](cases/ALT.md)

[Checking extracted values against their sources (Portuguese)](conferencia/README.md)

## License

Code is under [MIT](LICENSE). Text and data are under [CC BY 4.0](LICENSE-CC-BY-4.0). Values transcribed from published articles come from CC BY 4.0 sources and must also credit the authors: [cases/zno.csv](cases/README.md), [cases/alt.csv](cases/ALT.md) and [conferencia/exemplo.tsv](conferencia/README.md).
