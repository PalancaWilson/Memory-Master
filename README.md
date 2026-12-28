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
| Alessandro | Agentes, aprendizagem automática | `agents/`, `ml.py`, `demo_ml.py` |
| Palanca | Pesquisa, CSP, agentes lógicos | `ai.py` (pesquisa e lógica) |

## Estrutura do projecto

Memory-Master/
├── main.py # arranque, menus, modos de jogo
├── game.py # regras, tabuleiro, estados, pontuação
├── agents/ # Agente, AgenteHumano e AgenteBot
├── ml.py # classificação, avaliação e actualização de sessões
├── demo_ml.py # demonstração terminal da adaptação
├── tests/ # testes de agentes e aprendizagem automática
├── docs/ # documentação técnica para a defesa
├── ai.py # ponto de integração previsto para pesquisa/inferência
└── models/ # modelo treinado, gerado quando necessário

## Ferramentas

- Python 3.10+
- Pygame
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
Executar `python -m pytest -q` para os testes e `python demo_ml.py` para observar
a classificação de dois perfis e as justificações do bot. O jogo actual continua
a ser proprietário da interface/mecânica; a integração dos novos agentes no loop
Pygame deve ser feita no ponto de integração da equipa, sem duplicar as regras.
