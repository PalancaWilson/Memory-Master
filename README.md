# Memory Master – O Desafio da Memória

Projecto prático da disciplina de Inteligência Artificial.

Jogo de memória (encontrar pares de cartas) com agentes inteligentes,
algoritmos de pesquisa, CSP, agentes lógicos e aprendizagem automática.

## Objectivo

Demonstrar a aplicação efectiva de conceitos de IA num jogo digital funcional:
- Agentes inteligentes que percebem o ambiente e tomam decisões
- Pesquisa (BFS e A* sobre estados com planeamento) para o bot escolher jogadas
- Crenças e propagação de restrições (AC-3) sem espreitar cartas ocultas
- CSP (backtracking com MRV + forward checking) para gerar tabuleiros com restrições
- Agentes lógicos (factos + regras + inferência)
- Aprendizagem automática (classificação do jogador e adaptação do bot)

## Modos de jogo

- **Modo Jogador:** humano vs bot
- **Modo Demonstração:** bot vs bot (com painel de memória visível)

## Equipa

| Elemento | Responsabilidade | Ficheiros |
|---|---|---|
| Clofia | Interface, regras, integração | `main.py`, `game.py` |
| Alessandro | Agentes, aprendizagem automática | `agents/`, `ml.py`, `demo_ml.py` |
| Palanca | Pesquisa, crenças, planeamento, CSP, lógica | `ai.py`, `agents/search.py`, `agents/belief.py`, `agents/planning.py`, `agents/csp.py`, `agents/inference.py`, `demo_palanca.py`, `demo_search.py`, `demo_avaliacao.py` |

## Estrutura do projecto

Memory-Master/
├── main.py # arranque, menus, modos de jogo
├── game.py # regras, tabuleiro, estados, pontuação
├── agents/ # Agente, AgenteHumano, AgenteBot, pesquisa, crenças, planeamento, CSP, inferência
├── ai.py # decisão do bot: Inferência -> A* (crenças + planeamento) -> BFS
├── ml.py # classificação, avaliação e actualização de sessões
├── demo_ml.py # demonstração terminal da adaptação
├── demo_palanca.py / demo_search.py / demo_avaliacao.py # demos da IA
├── tests/ # testes de agentes, IA e aprendizagem automática
├── docs/ # documentação técnica para a defesa
└── models/ # modelo treinado, gerado quando necessário

## Ferramentas

- Python 3.10+
- Pygame-CE (`pygame-ce==2.5.9`, API `pygame`, wheel para Python 3.14)
- scikit-learn
- NumPy
- Backtracking próprio (CSP)
- BFS e A* próprios (pesquisa)
- Forward chaining próprio (agentes lógicos)
- Git + GitHub

## Implementação dos agentes e ML

A arquitectura, as features, a geração/avaliação dos dados, a segurança e as
limitações estão documentadas em
[docs/defesa_agentes_aprendizagem.md](docs/defesa_agentes_aprendizagem.md).
Executar `python -m pytest -q` para os testes, `python demo_ml.py` para observar
a classificação de dois perfis e as justificações do bot, e
`python demo_avaliacao.py` para comparar estratégias em Monte Carlo.

## Integração no jogo

O `main.py` usa `AgenteBot` (com `bot_id` próprio em cada modo), liga a decisão a
`ai.escolher_jogada_bot` (Inferência → A* com crenças e planeamento → BFS),
actualiza a memória dos bots a partir das cartas reveladas e adapta o nível do bot
ao fim de cada nível com `ml.criar_bot_adaptativo`. Os símbolos internos (♠ ♡ ...)
são mantidos para a IA; os emojis são apenas uma camada visual. Cada decisão fica
registada em `data/decisions_log.csv` (com `probabilidade_par`).

A documentação da parte do Palanca está em
[docs/relatorio.md](docs/relatorio.md) e
[docs/explicacao_fases_palanca.md](docs/explicacao_fases_palanca.md).
