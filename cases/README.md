# ECC-03 • ZnO and method sensitivity / Sensibilidade ao método

[Original article, Table 8 and methods](https://www.mdpi.com/2079-9284/13/5/282). Two ZnO vehicles only. The CSV transcribes central values and printed ± magnitudes. Run python zno.py and python -m unittest from the root.

**English.** Compare anhydrous minus oil-in-water emulsion within each protocol. Weight uses 1.3 mg/cm² and volume uses 1.2 µL/cm² (Helio2). SPF is the authors’ spectral calculation. ISO 24443 addresses UVA protection. This is a comparison across protocols, with no isolated dose intervention. No clinical ranking follows.

**Português.** A diferença é anidro menos emulsão O/A em cada protocolo. Aplicação por massa de 1,3 mg/cm² ou por volume de 1,2 µL/cm² (Helio2). Os autores calcularam o FPS pelo espectro. A ISO 24443 trata de proteção UVA. O contraste entre protocolos não isola a dose nem estabelece superioridade clínica.

| Endpoint | Protocol | A/E | A−E | Range at k=1 | k at first tie |
|---|---|---:|---:|---:|---:|
| SPF | weight | 1.9272 | 6.62 | 5.92 to 7.32 | 9.4571 |
| SPF | volume | 0.8786 | −2.10 | −3.50 to −0.70 | 1.5000 |
| UVA-PF | weight | 1.1355 | 0.95 | −0.25 to 2.15 | 0.7917 |
| UVA-PF | volume | 0.9406 | −0.60 | −1.30 to 0.10 | 0.8571 |

For each pair allow opposing shifts up to k times its respective printed spread. The difference ranges over (A−E) ± k(dA+dE). The first possible tie is at |A−E|/(dA+dE). This is a deterministic stress test, not a confidence interval. Both point rankings reverse. Only SPF retains the reversal throughout the k=1 envelope. Confirm with paired raw replicates before inferring statistical reliability.

Para cada valor, permitimos deslocamentos de até k vezes a magnitude publicada após ±. O primeiro empate possível ocorre em |A−E|/(dA+dE). O intervalo representa cenários extremos, sem interpretação probabilística. Em k=1 apenas o FPS preserva a inversão em todos os cenários. Para UVA-PF, registrar ordem indeterminada nesse teste. Não selecionar veículo por este contraste isolado. Próxima verificação documental sugerida — procurar dados brutos por placa e repetição, com identificação de laboratório, substrato e protocolo.
