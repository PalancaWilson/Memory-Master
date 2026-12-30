# Relatório - Parte do Palanca

## 1. Pesquisa (`agents/search.py`)
- **BFS (explorador):** fila por camadas nas 4 direções; escolhe 2 cartas desconhecidas (ou par conhecido se não houver).
- **A* (memorioso):** ordena posições por `f = g + h`.
  - `g`: 0 se desconhecida, 1 se conhecida.
  - `h`: 0 se fecha par, 1 se desconhecida, 2 se conhecida sem par.
  - Se houver par conhecido, joga-o logo; senão usa crenças (ver §4) para escolher o par.

### BFS vs A* (cenários controlados)

| cenário | BFS jogada | BFS ns | A* jogada | A* ns | A* motivo |
|---|---|---:|---|---:|---|
| 4 pares / 0 mem | ((0,0),(1,0)) | 8 | ((0,1),(0,2)) | 8 | exploracao_heuristica |
| 4 pares / 1 mem | ((0,1),(1,1)) | 8 | ((0,0),(1,3)) | 8 | par_conhecido |
| 6 pares / 0 mem | ((0,0),(1,0)) | 12 | ((1,1),(1,2)) | 12 | exploracao_heuristica |
| 6 pares / 2 mem | ((1,0),(2,0)) | 12 | ((0,0),(0,2)) | 12 | par_conhecido |
| 8 pares / 0 mem | ((0,0),(1,0)) | 16 | ((1,1),(1,2)) | 16 | exploracao_heuristica |
| 8 pares / 3 mem | ((0,3),(1,3)) | 16 | ((0,0),(3,3)) | 16 | par_conhecido |

**Conclusão:** BFS explora bem sem memória; A* aproveita melhor a memória.

## 2. CSP (`agents/csp.py`)
- Backtracking com **MRV** (escolhe a posição com menos valores) + **forward checking** (retira valores impossíveis dos vizinhos).
- Regras: cada símbolo aparece 2×; dif. ≥2 sem iguais adjacentes; dif. ≥3 o par não está na mesma linha nem coluna.
- `seed` dá tabuleiros reproduzíveis; `game.py:Tabuleiro._gerar` usa o CSP.

## 3. Inferência (`agents/inference.py`)
- Factos = cartas vistas que ainda estão livres.
- R1: dois factos com o mesmo símbolo → par certo.
- R2: símbolo visto uma vez → pendente.

## 4. Crenças e propagação (`agents/belief.py`)
- Cada posição oculta tem um domínio de símbolos possíveis (só memória + regras; nunca espreita cartas).
- Contagem exata (2 por símbolo) + AC-3 (dif. ≥2 vizinhos, dif. ≥3 linha/coluna) reduzem os domínios.
- `probabilidade_par` calcula a chance de par; `utilidade = P(par) + 0.05 × cartas novas` equilibra acerto e informação.

## 5. Planeamento A* sobre estados (`agents/planning.py`)
- Estado = posições livres + memória; transição = uma jogada; **beam search** (feixe 10, profundidade 3).
- `g` = jogadas esperadas com risco de erro (`1 + 0.6 × (1 - utilidade)`); `h` = limite inferior admissível `n_livres / 2`.
- Devolve a primeira jogada do plano de menor `f = g + h`, com `custo_estimado` e `profundidade` no log.

## 6. Integração (`ai.py`)
Ordem da decisão: **Inferência → A* (crenças + planeamento) → BFS**. Cada decisão vai para `data/decisions_log.csv` (com `probabilidade_par`).

## 7. Avaliação Monte Carlo (`demo_avaliacao.py`)
40 partidas, 6 pares, dif. 1 (semente fixa):

| estratégia | jogadas médias | taxa de acerto |
|---|---:|---:|
| aleatório | 38,25 | 0,157 |
| BFS | 11,40 | 0,526 |
| A* planeamento | 11,85 | 0,506 |
| crenças (1 passo) | 12,60 | 0,476 |

**Conclusão:** o planeamento melhora a decisão gulosa de 1 passo e iguala o BFS sem batota; em dif. ≥2 o CSP (MRV+FC) e as crenças eliminam pares impossíveis, visíveis no `probabilidade_par` do log.

## 8. Testes e demo
```bash
python -m pytest -q
python demo_palanca.py
python demo_search.py
python demo_avaliacao.py
```
