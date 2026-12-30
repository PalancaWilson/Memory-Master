# Explicação simples das fases (Palanca)

O bot escolhe **2 cartas** por jogada. A parte do Palanca decide essa jogada e gera o tabuleiro.

Ficheiros: `agents/search.py`, `agents/csp.py`, `agents/inference.py`, `agents/belief.py`, `agents/planning.py`, `ai.py`, `game.py`.

## Fase 1 - Pesquisa (`agents/search.py`)
- **BFS (explorador):** usa uma fila e visita as posições livres vizinhas (cima, baixo, esquerda, direita). Depois escolhe as 2 primeiras desconhecidas.
- **A* (memorioso):** dá uma nota `f = g + h` a cada posição:
  - `g`: 0 = desconhecida, 1 = conhecida;
  - `h`: 0 = fecha par, 1 = desconhecida, 2 = conhecida sem par.
  Ordena por `f` (menor primeiro). Se houver par conhecido, joga-o logo; senão usa crenças (Fase 4).

## Fase 2 - CSP (`agents/csp.py`)
Gera o tabuleiro por **backtracking** com **MRV** (escolhe a posição com menos opções) e **forward checking** (retira opções impossíveis aos vizinhos); se quebrar uma regra, desfaz e tenta outro.
- Sempre: cada símbolo aparece 2 vezes.
- Dif. ≥ 2: sem símbolos iguais adjacentes.
- Dif. ≥ 3: o par não fica na mesma linha nem coluna.
- `game.py:Tabuleiro._gerar` chama `generate_board_csp`.

## Fase 3 - Inferência (`agents/inference.py`)
Lê a memória do bot e aplica 2 regras:
- **R1:** duas posições livres com o mesmo símbolo → par certo.
- **R2:** símbolo visto 1 vez → pendente.
Se R1 der um par, o bot joga logo sem pesquisar.

## Fase 4 - Crenças (`agents/belief.py`)
- Cada carta oculta tem uma lista de símbolos ainda possíveis (só vê a memória e as regras do CSP).
- Propagação: cada símbolo existe 2 vezes; em dif. ≥2/≥3 não pode ficar ao lado / na mesma linha ou coluna.
- Escolhe o par por `P(par) + 0.05 × cartas novas`: acerta e também ganha informação.

## Fase 5 - Planeamento A* (`agents/planning.py`)
- Pensa em várias jogadas à frente (feixe de 10, até 3 níveis), sem espreitar cartas.
- `g` conta o custo esperado (jogadas + risco de erro); `h = n_livres / 2` é o mínimo possível de jogadas.
- Escolhe a primeira jogada do plano com menor `f = g + h`.

## Integração (`ai.py`)
`escolher_jogada_bot` segue sempre: **Inferência → A* (crenças + planeamento) → BFS**, e grava cada decisão em `data/decisions_log.csv`.

## Como ver a funcionar
```bash
python -m pytest -q
python demo_palanca.py    # interface visual
python demo_search.py     # terminal
python demo_avaliacao.py  # comparação Monte Carlo
```
