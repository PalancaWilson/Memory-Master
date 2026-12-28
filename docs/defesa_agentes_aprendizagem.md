# Agentes inteligentes e aprendizagem automática

Este módulo contém os agentes e o classificador de nível de jogador do Memory Master. A implementação usa as classes e o estado actuais de `game.py`; não implementa pesquisa, CSP, inferência lógica, interface Pygame ou regras do tabuleiro.

## Arquitectura dos agentes

- `Agente` (`agents/base_agent.py`) define o contrato comum, memória de observações, pares confirmados e histórico de tentativas.
- `AgenteHumano` (`agents/human_agent.py`) adapta e valida uma acção proveniente da interface, sem substituir a recolha de eventos Pygame.
- `AgenteBot` (`agents/bot_agent.py`) escolhe posições livres utilizando apenas as observações memorizadas e os estados visíveis das cartas.
- `ml.py` gera dados de demonstração, treina/avalia uma árvore, persiste e carrega o classificador, classifica sessões e acrescenta sessões reais a um CSV.
- `criar_bot_adaptativo()` classifica as métricas e instancia o bot com a política prevista. O import de `AgenteBot` é local à função, evitando dependência circular entre agentes e ML.

### Ciclo perceber–actualizar–decidir–actuar

1. `perceber(estado)` lê `tabuleiro.cartas`, mas copia o símbolo apenas se a carta estiver virada ou encontrada. Uma carta escondida não é uma observação.
2. `actualizar_conhecimento(estado)` actualiza o dicionário posição→símbolo. Os pares marcados como encontrados são mantidos como conhecimento confirmado; `registar_resultado()` regista cada tentativa.
3. `decidir(estado)` devolve duas posições ou `None` se não houver jogada legal. `agir(estado)` executa o ciclo de percepção e decisão do bot.
4. O chamador revela as posições e aplica as regras existentes do jogo. Depois de revelar e antes de esconder cartas que falharam, deve chamar `actualizar_conhecimento(estado)` para que o agente aprenda apenas informação efectivamente mostrada. Após a resolução, chama `registar_resultado((p1, p2), resultado)`.

Exemplo de contrato de integração (o chamador continua responsável por animar/revelar cartas e resolver a jogada):

```python
from ml import criar_bot_adaptativo

bot, nivel = criar_bot_adaptativo(features_da_sessao)
accao = bot.agir(estado)
if accao is not None:
    p1, p2 = accao
    estado.tabuleiro.revelar(p1)
    estado.tabuleiro.revelar(p2)
    bot.actualizar_conhecimento(estado)  # antes de esconder as cartas
    # O módulo do jogo/interface resolve o par e o turno.
    bot.registar_resultado((p1, p2), resultado)
```

Para o humano, a interface pode validar a acção com `humano.agir(estado, (p1, p2))`. Nenhum destes agentes depende de `aplicar_jogada()` nem modifica o estado por conta própria; a separação preserva as responsabilidades da mecânica e da interface.

## Memória e política adaptativa

A memória do bot guarda posições observadas, símbolos conhecidos, pares confirmados e tentativas (acção + `par`/`erro`). A política esquece as observações não confirmadas mais antigas ao exceder a capacidade. Os pares encontrados não contam para o limite de memória; as posições indisponíveis são sempre excluídas da jogada.

| Nível previsto | Capacidade de cartas não confirmadas | Exploração quando não há par conhecido |
|---|---:|---:|
| `INICIANTE` | 4 | 85% |
| `INTERMEDIARIO` | 10 | 50% |
| `AVANCADO` | ilimitada | 10% |

A taxa de exploração é a probabilidade de começar por uma posição desconhecida. Nos restantes casos, o bot pode começar por uma carta lembrada isolada. Um par já conhecido é sempre priorizado por todos os níveis. Estes parâmetros podem ser substituídos ao criar/configurar `AgenteBot`; assim, a adaptação é mensurável e explicável, não uma alteração cosmética.

## Features, dados sintéticos e classificação

A ordem do vector de entrada é definida por `FEATURE_NAMES` em `ml.py`:

- `taxa_acerto`: pares encontrados / tentativas, conforme as métricas actualmente recolhidas por `main.py`;
- `tentativas`: número de resoluções de jogada;
- `pares_encontrados`: pares encontrados na sessão/nível;
- `erros_consecutivos`: sequência de erros actual/final;
- `tempo_resposta_medio`: segundos entre o início do turno e a escolha da primeira carta.

`gerar_dados_sinteticos()` cria 300 amostras por omissão, balanceadas (100 por classe), com semente fixa. Os perfis artificiais variam taxa de acerto, tempo de resposta e erros: iniciante tende a ter menor taxa/mais demora, intermédio valores mistos e avançado maior taxa/menos demora. O número de pares é limitado a 10, consistente com o nível mais extenso do jogo, e a taxa gerada é calculada a partir de pares/tentativas. Estes intervalos são geradores de exemplos, não limites universais que definam uma pessoa.

O conjunto é separado em treino (75%) e teste (25%) com estratificação. `DecisionTreeClassifier(max_depth=5, min_samples_leaf=2)` é avaliado com accuracy e relatório por classe (precision, recall e F1). Na execução reproduzível, `random_state=42`, o accuracy de teste foi **0,92**; F1 por classe: iniciante **0,960**, intermédio **0,870** e avançado **0,926**. Estes números avaliam somente os exemplos sintéticos criados pelo próprio gerador. Não demonstram generalização para jogadores reais; podem estar optimistas por os rótulos e os dados partilharem as mesmas regras artificiais.

`predict_player_level(features)` rejeita valores ausentes, não numéricos, negativos, infinitos ou inconsistentes. Níveis devolvidos: `INICIANTE`, `INTERMEDIARIO`, `AVANCADO`.

## Modelo, sessões reais e re-treino

- O caminho por omissão é `models/player_level.pkl`; o artefacto contém versão, nomes das features e a árvore.
- `carregar_modelo()` treina automaticamente se o modelo não existir (com `treinar_se_inexistente=False`, a ausência gera erro). A gravação é atómica, o carregador verifica o tipo de ficheiro, tamanho, versão, esquema e classe do objecto.
- **Segurança:** joblib/pickle não é seguro contra ficheiros maliciosos porque a desserialização pode executar código. Carregar apenas o artefacto criado localmente por este projecto; as verificações de formato não tornam fiável um ficheiro de terceiros.
- `actualizar_conjunto_dados(features, nivel)` acrescenta uma sessão rotulada a `data/player_sessions.csv`, mas não altera o modelo em execução.
- `retreinar_com_sessoes_reais()` é uma acção explícita: valida o CSV e volta a separar treino/teste antes de persistir o novo modelo. É preciso recolher sessões rotuladas suficientes (pelo menos duas por classe e quinze no total); rótulos reais devem seguir um critério definido pela equipa.

## Logs observados na demonstração

`demo_ml.py` simula a observação de cartas realmente reveladas, classifica dois perfis e imprime parâmetros e justificação da decisão. Uma execução produziu:

- Perfil de desempenho baixo → `INICIANTE`; memória limitada a 4 cartas e exploração de 85%; decisão justificada por “par conhecido na memória” quando a observação anterior revelou esse par.
- Perfil de desempenho alto → `AVANCADO`; memória ilimitada e exploração de 10%; decisão justificada por “par conhecido na memória” quando a observação anterior revelou esse par.

As posições e o texto podem variar com a distribuição aleatória do tabuleiro. O log inclui a acção, o nível e a justificação exacta em `bot.ultimo_log`; o histórico completo fica em `bot.logs_decisao`.

## Limitações e melhorias

1. Dados sintéticos não representam diversidade real de jogadores, níveis de dificuldade, latência da interface ou evolução durante uma partida.
2. O rótulo de nível não é uma avaliação psicológica; as métricas actuais têm poucas sessões, dependem do desenho de `main.py` e podem misturar habilidade com tempo de resposta/contexto.
3. Recolher mais sessões consentidas, documentar um critério de rotulagem, comparar validação cruzada e calibrar o modelo com dados reais antes de usar previsões como evidência.
4. Guardar versões do dataset/modelo, registar a proveniência das sessões e avaliar deriva antes de re-treinar.
5. O agente é uma política heurística de memória/exploração. Pode futuramente ser ligado ao módulo de pesquisa ou inferência através de uma interface, sem mover esses algoritmos para estes ficheiros.

## Verificação

A suite automatizada pode ser executada com `python -m pytest -q`; a demonstração terminal com `python demo_ml.py`. Os testes cobrem memória sem fuga de cartas ocultas, revelações, pares conhecidos, capacidade adaptativa, treino/carregamento, previsões, actualização/re-treino de dados e entradas inválidas.
