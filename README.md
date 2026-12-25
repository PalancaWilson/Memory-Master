# Memory Master – O Desafio da Memória

Projecto prático da disciplina de Inteligência Artificial.

Jogo de memória (encontrar pares de cartas) com agentes inteligentes,
algoritmos de pesquisa, CSP, agentes lógicos e aprendizagem automática.

## Objectivo

Demonstrar a aplicação efectiva de conceitos de IA num jogo digital funcional:
- Agentes inteligentes que percebem o ambiente e tomam decisões
- Pesquisa (BFS, A*) para o bot escolher jogadas
- CSP (backtracking) para gerar tabuleiros com restrições
- Agentes lógicos (factos + regras + inferência)
- Aprendizagem automática (classificação do jogador e adaptação do bot)

## Modos de jogo

- **Modo Jogador:** humano vs bot
- **Modo Demonstração:** bot vs bot (com painel de memória visível)

## Equipa

| Elemento | Responsabilidade | Ficheiros |
|---|---|---|
| Clofia | Interface, regras, integração | `main.py`, `game.py` |
| Alessandro | Agentes, aprendizagem automática | `ai.py` (agentes), `ml.py` |
| Palanca | Pesquisa, CSP, agentes lógicos | `ai.py` (pesquisa e lógica) |

## Estrutura do projecto

memory_master/
├── main.py # arranque, menus, modos de jogo
├── game.py # regras, tabuleiro, estados, pontuação
├── ai.py # agentes, BFS, A*, CSP, inferência
├── ml.py # modelo scikit-learn + adaptação
├── data/ # logs, modelo .pkl
└── README.md

## Ferramentas

- Python 3.10+
- Pygame
- scikit-learn
- NumPy
- Backtracking próprio (CSP)
- BFS e A* próprios (pesquisa)
- Forward chaining próprio (agentes lógicos)
- Git + GitHub
