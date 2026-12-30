"""
main.py – Interface Pygame do Memory Master.
Responsável: Clofia (integrado com AgenteBot, ML e IA do Palanca).
"""

import pygame
import sys
import time

from agents import AgenteBot
from game import aplicar_jogada, novo_jogo
from ml import actualizar_conjunto_dados, criar_bot_adaptativo

# ------------------------------------------------------------
# Configuração
# ------------------------------------------------------------
LARGURA, ALTURA = 960, 700
FPS = 60

COR_FUNDO_TOPO = (24, 26, 42)
COR_FUNDO_BASE = (40, 44, 70)
COR_PAINEL = (35, 38, 58)
COR_PAINEL_BORDA = (70, 78, 120)
COR_TEXTO = (240, 242, 250)
COR_TEXTO_SUAVE = (170, 176, 200)
COR_CARTA_VERSO = (58, 72, 120)
COR_CARTA_VERSO_BORDA = (90, 110, 170)
COR_CARTA_FRENTE = (245, 246, 252)
COR_CARTA_FRENTE_BORDA = (200, 205, 225)
COR_PAR = (90, 190, 130)
COR_PAR_BORDA = (120, 230, 160)
COR_ERRO = (220, 100, 100)
COR_ACENTO = (120, 170, 255)
COR_ACENTO2 = (255, 200, 120)
COR_BOTAO = (70, 90, 150)
COR_BOTAO_HOVER = (100, 125, 195)
COR_BOTAO_BORDA = (120, 150, 220)

TAM_CARTA = 92
ESPACO = 14
RAIO = 12
DURACAO_FLIP = 0.25

NIVEIS = [4, 6, 8, 10]
DIFICULDADES = ((1, "Fácil"), (2, "Média"), (3, "Difícil"))
EMOJIS = ["🐶", "🐱", "🐰", "🦊", "🐻", "🐼", "🐨", "🐯",
          "🍎", "🍌", "🍇", "🍓", "🚗", "⭐", "🎈", "🌵"]

TEMPO_ESPERA = 0.6
DELAY_BOT = 0.8


def rect_botao_menu():
    return pygame.Rect(38, ALTURA - 46, 100, 30)


def rect_botao_pontuacao():
    return pygame.Rect(146, ALTURA - 46, 120, 30)


def rect_botao_sair():
    return pygame.Rect(274, ALTURA - 46, 80, 30)


def rect_botao_fechar():
    return pygame.Rect(LARGURA // 2 - 70, ALTURA // 2 + 120, 140, 36)


def clicou_botao(evento, rect):
    return (evento.type == pygame.MOUSEBUTTONDOWN
            and evento.button == 1
            and rect.collidepoint(evento.pos))


def desenhar_botao(rect, texto, seleccionado=False, cor_base=COR_BOTAO, fonte=None):
    fonte = fonte or fonte_menu
    hover = rect.collidepoint(pygame.mouse.get_pos())
    cor = COR_PAR if seleccionado else (COR_BOTAO_HOVER if hover else cor_base)
    pygame.draw.rect(ecra, (12, 13, 22), rect.move(0, 3), border_radius=10)
    pygame.draw.rect(ecra, cor, rect, border_radius=10)
    borda = COR_PAR_BORDA if seleccionado else (COR_BOTAO_BORDA if hover else COR_PAINEL_BORDA)
    pygame.draw.rect(ecra, borda, rect, 2, border_radius=10)
    desenhar_texto_centrado(texto, fonte, COR_TEXTO, rect.center)

# ------------------------------------------------------------
# Inicialização
# ------------------------------------------------------------
pygame.init()
ecra = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Memory Master")
relogio = pygame.time.Clock()

try:
    fonte_emoji = pygame.font.SysFont("Segoe UI Emoji", 44)
except Exception:
    fonte_emoji = pygame.font.Font(None, 44)

fonte_hud = pygame.font.SysFont("Segoe UI", 18)
fonte_hud_bold = pygame.font.SysFont("Segoe UI", 18, bold=True)
fonte_titulo = pygame.font.SysFont("Segoe UI", 26, bold=True)
fonte_menu = pygame.font.SysFont("Segoe UI", 24, bold=True)
fonte_grande = pygame.font.SysFont("Segoe UI", 52, bold=True)
fonte_sub = pygame.font.SysFont("Segoe UI", 20)


# ------------------------------------------------------------
# Utilitários
# ------------------------------------------------------------
def desenhar_gradiente():
    for y in range(ALTURA):
        t = y / ALTURA
        r = int(COR_FUNDO_TOPO[0] * (1 - t) + COR_FUNDO_BASE[0] * t)
        g = int(COR_FUNDO_TOPO[1] * (1 - t) + COR_FUNDO_BASE[1] * t)
        b = int(COR_FUNDO_TOPO[2] * (1 - t) + COR_FUNDO_BASE[2] * t)
        pygame.draw.line(ecra, (r, g, b), (0, y), (LARGURA, y))


def desenhar_painel(rect, cor_fundo=COR_PAINEL, cor_borda=COR_PAINEL_BORDA, raio=14):
    sombra = rect.move(0, 3)
    pygame.draw.rect(ecra, (15, 16, 26), sombra, border_radius=raio)
    pygame.draw.rect(ecra, cor_fundo, rect, border_radius=raio)
    pygame.draw.rect(ecra, cor_borda, rect, 2, border_radius=raio)


def desenhar_texto_centrado(texto, fonte, cor, centro):
    surf = fonte.render(texto, True, cor)
    ecra.blit(surf, surf.get_rect(center=centro))
    return surf


def mapa_emojis(estado):
    """Mapa visual: mantém os símbolos internos (♠ ♡ ...) intactos para a IA."""
    simbolos = sorted({carta.simbolo for carta in estado.tabuleiro.cartas.values()})
    return {
        simbolo: EMOJIS[indice % len(EMOJIS)]
        for indice, simbolo in enumerate(simbolos)
    }


def calcular_rects(estado):
    posicoes = list(estado.tabuleiro.cartas.keys())
    n = len(posicoes)
    colunas = 4 if n <= 16 else 5
    linhas = (n + colunas - 1) // colunas

    largura_grelha = colunas * TAM_CARTA + (colunas - 1) * ESPACO
    altura_grelha = linhas * TAM_CARTA + (linhas - 1) * ESPACO

    x0 = (LARGURA - largura_grelha) // 2
    y0 = 150 + (ALTURA - 150 - altura_grelha) // 2 - 40

    rects = {}
    for i, pos in enumerate(posicoes):
        lin = i // colunas
        col = i % colunas
        x = x0 + col * (TAM_CARTA + ESPACO)
        y = y0 + lin * (TAM_CARTA + ESPACO)
        rects[pos] = pygame.Rect(x, y, TAM_CARTA, TAM_CARTA)
    return rects


def desenhar_carta_animada(rect, carta, mapa_visual, animacao=None, destaque_erro=False):
    sombra = rect.move(0, 4)
    pygame.draw.rect(ecra, (12, 13, 22), sombra, border_radius=RAIO)

    escala = 1.0
    mostrar_frente = carta.virada or carta.encontrada
    if animacao is not None:
        t = (time.time() - animacao["inicio"]) / DURACAO_FLIP
        if t < 0.5:
            escala = 1.0 - (t / 0.5)
            mostrar_frente = False
        elif t < 1.0:
            escala = (t - 0.5) / 0.5
            mostrar_frente = True
        else:
            escala = 1.0
            mostrar_frente = carta.virada or carta.encontrada

    largura = max(2, int(rect.width * escala))
    rect_anim = pygame.Rect(0, 0, largura, rect.height)
    rect_anim.center = rect.center

    simbolo_visual = mapa_visual.get(carta.simbolo, carta.simbolo)
    if carta.encontrada:
        pygame.draw.rect(ecra, COR_PAR, rect_anim, border_radius=RAIO)
        pygame.draw.rect(ecra, COR_PAR_BORDA, rect_anim, 3, border_radius=RAIO)
        surf = fonte_emoji.render(simbolo_visual, True, (255, 255, 255))
        ecra.blit(surf, surf.get_rect(center=rect_anim.center))
    elif mostrar_frente:
        pygame.draw.rect(ecra, COR_CARTA_FRENTE, rect_anim, border_radius=RAIO)
        borda = COR_ERRO if destaque_erro else COR_CARTA_FRENTE_BORDA
        pygame.draw.rect(ecra, borda, rect_anim, 3, border_radius=RAIO)
        surf = fonte_emoji.render(simbolo_visual, True, (30, 32, 48))
        ecra.blit(surf, surf.get_rect(center=rect_anim.center))
    else:
        pygame.draw.rect(ecra, COR_CARTA_VERSO, rect_anim, border_radius=RAIO)
        pygame.draw.rect(ecra, COR_CARTA_VERSO_BORDA, rect_anim, 3, border_radius=RAIO)
        raio_int = min(18, max(2, largura // 2))
        pygame.draw.circle(ecra, (70, 88, 140), rect_anim.center, raio_int)
        pygame.draw.circle(ecra, (90, 110, 170), rect_anim.center, raio_int, 2)
        interro = fonte_titulo.render("?", True, (180, 195, 235))
        ecra.blit(interro, interro.get_rect(center=rect_anim.center))


def desenhar_cartas(estado, rects, animacoes, mapa_visual, erro_pos=None):
    for pos, carta in estado.tabuleiro.cartas.items():
        anim = animacoes.get(pos)
        if anim is not None and time.time() - anim["inicio"] >= DURACAO_FLIP:
            animacoes.pop(pos, None)
            anim = None
        desenhar_carta_animada(rects[pos], carta, mapa_visual, anim, destaque_erro=(pos == erro_pos))


def desenhar_hud(estado, nivel_idx, modo, dificuldade=1, mostrar_pontuacao=False):
    painel_esq = pygame.Rect(20, 20, 300, 90)
    desenhar_painel(painel_esq)
    ecra.blit(fonte_titulo.render("MEMORY MASTER", True, COR_TEXTO), (38, 30))
    nome_dificuldade = dict(DIFICULDADES).get(dificuldade, "Fácil")
    ecra.blit(fonte_hud.render(
        f"Nível {nivel_idx + 1} / {len(NIVEIS)} · {nome_dificuldade}",
        True, COR_TEXTO_SUAVE), (38, 66))

    painel_centro = pygame.Rect(LARGURA // 2 - 180, 20, 360, 110)
    desenhar_painel(painel_centro)
    pontos = estado.pontuacao
    if modo == "jogador":
        txt_a = f"Humano  {pontos.get('humano', 0)}"
        txt_b = f"Bot  {pontos.get('bot', 0)}"
    else:
        txt_a = f"Bot A  {pontos.get('bot_a', 0)}"
        txt_b = f"Bot B  {pontos.get('bot_b', 0)}"
    ecra.blit(fonte_hud.render("Pontuação", True, COR_TEXTO_SUAVE), (LARGURA // 2 - 150, 28))
    ecra.blit(fonte_hud_bold.render(txt_a, True, COR_PAR), (LARGURA // 2 - 150, 50))
    ecra.blit(fonte_hud_bold.render(txt_b, True, COR_ACENTO2), (LARGURA // 2 + 30, 50))

    total = estado.tabuleiro.n_pares
    encontrados = estado.tabuleiro.pares_encontrados()
    barra_rect = pygame.Rect(LARGURA // 2 - 150, 96, 300, 12)
    pygame.draw.rect(ecra, (50, 55, 80), barra_rect, border_radius=6)
    if total > 0:
        w = int(300 * encontrados / total)
        pygame.draw.rect(ecra, COR_ACENTO, (barra_rect.x, barra_rect.y, w, 12), border_radius=6)

    painel_dir = pygame.Rect(LARGURA - 320, 20, 300, 110)
    desenhar_painel(painel_dir)
    turno = estado.turno.replace("_", " ").capitalize()
    cor_turno = COR_PAR if ("humano" in estado.turno or estado.turno == "bot_a") else COR_ACENTO2
    ecra.blit(fonte_hud.render("Turno", True, COR_TEXTO_SUAVE), (LARGURA - 300, 32))
    ecra.blit(fonte_hud_bold.render(turno, True, cor_turno), (LARGURA - 300, 54))
    nivel_ia = estado.nivel_detectado or "—"
    ecra.blit(fonte_hud.render(f"IA: {nivel_ia}", True, COR_TEXTO_SUAVE), (LARGURA - 300, 78))
    decisao = getattr(estado, "ultima_decisao", "")
    if decisao:
        ecra.blit(fonte_hud.render(decisao, True, COR_ACENTO), (LARGURA - 300, 98))

    fonte_botao = pygame.font.SysFont("Segoe UI", 16, bold=True)
    desenhar_botao(rect_botao_menu(), "← Menu", fonte=fonte_botao)
    desenhar_botao(rect_botao_pontuacao(), "Pontuação", seleccionado=mostrar_pontuacao, fonte=fonte_botao)
    desenhar_botao(rect_botao_sair(), "Sair", cor_base=(80, 55, 65), fonte=fonte_botao)


def desenhar_overlay_pontuacao(estado, nivel_idx):
    painel = pygame.Rect(LARGURA // 2 - 210, ALTURA // 2 - 170, 420, 340)
    desenhar_painel(painel)
    ecra.blit(fonte_titulo.render("Pontuação do Humano", True, COR_TEXTO),
              (painel.x + 24, painel.y + 20))
    features = obter_features_sessao(estado)
    linhas = [
        f"Pares do humano: {estado.pontuacao.get('humano', 0)} / {estado.tabuleiro.n_pares}",
        f"Pares do bot: {estado.pontuacao.get('bot', 0)}",
        f"Tentativas: {features['tentativas']}",
        f"Taxa de acerto: {features['taxa_acerto']:.0%}",
        f"Tempo médio: {features['tempo_resposta_medio']:.2f} s",
        f"Erros consecutivos: {features['erros_consecutivos']}",
        f"Nível: {nivel_idx + 1} · IA: {estado.nivel_detectado or '—'}",
    ]
    y = painel.y + 68
    for texto in linhas:
        ecra.blit(fonte_hud.render(texto, True, (215, 220, 240)), (painel.x + 24, y))
        y += 30
    desenhar_botao(rect_botao_fechar(), "Fechar", fonte=fonte_hud_bold)


def desenhar_painel_memoria(estado, mapa_visual):
    painel = pygame.Rect(LARGURA - 220, 130, 200, ALTURA - 160)
    desenhar_painel(painel)
    ecra.blit(fonte_hud_bold.render("Memória dos Bots", True, COR_TEXTO), (painel.x + 14, painel.y + 12))

    y = painel.y + 44
    for bot in ("bot_a", "bot_b"):
        mem = estado.memoria_bots.get(bot, {})
        cor = COR_ACENTO if bot == "bot_a" else COR_ACENTO2
        ecra.blit(fonte_hud_bold.render(bot.replace("_", " ").upper(), True, cor), (painel.x + 14, y))
        y += 24
        if not mem:
            ecra.blit(fonte_hud.render("(vazio)", True, COR_TEXTO_SUAVE), (painel.x + 24, y))
            y += 24
        else:
            for pos, simbolo in list(mem.items())[:10]:
                txt = f"{pos}  {mapa_visual.get(simbolo, simbolo)}"
                ecra.blit(fonte_hud.render(txt, True, (210, 215, 235)), (painel.x + 24, y))
                y += 22
        y += 8


# ------------------------------------------------------------
# Registo de features do jogador
# ------------------------------------------------------------
def registar_inicio_turno_humano(estado):
    estado.tempo_inicio_turno = time.time()


def registar_clique_humano(estado, pos_clicada):
    agora = time.time()
    if estado.tempo_inicio_turno is not None and estado.primeira_carta_turno is None:
        tempo_resposta = agora - estado.tempo_inicio_turno
        estado.features_atuais["tempo_resposta"].append(tempo_resposta)
        estado.primeira_carta_turno = pos_clicada

    linhas = max(p[0] for p in estado.tabuleiro.cartas.keys()) + 1
    colunas = max(p[1] for p in estado.tabuleiro.cartas.keys()) + 1
    lin, col = pos_clicada
    no_canto = (lin in (0, linhas - 1)) and (col in (0, colunas - 1))
    if no_canto:
        estado.features_atuais["cliques_canto"] += 1
    else:
        estado.features_atuais["cliques_centro"] += 1


def registar_resultado_turno(estado, resultado):
    if resultado == "par":
        estado.features_atuais["pares_encontrados"] += 1
        estado.features_atuais["erros_consecutivos"] = 0
        estado.features_atuais["tentativas"] += 1
    else:
        estado.features_atuais["erros_consecutivos"] += 1
        estado.features_atuais["tentativas"] += 1
    estado.tempo_inicio_turno = None
    estado.primeira_carta_turno = None


def obter_features_sessao(estado):
    f = estado.features_atuais
    tentativas = max(1, f["tentativas"])
    tempo_medio = sum(f["tempo_resposta"]) / max(1, len(f["tempo_resposta"]))
    total_cliques = f["cliques_canto"] + f["cliques_centro"]
    pref_canto = f["cliques_canto"] / total_cliques if total_cliques > 0 else 0.5
    return {
        "tempo_resposta_medio": round(tempo_medio, 2),
        "erros_consecutivos": f["erros_consecutivos"],
        "taxa_acerto": round(f["pares_encontrados"] / tentativas, 2),
        "preferencia_canto": round(pref_canto, 2),
        "pares_encontrados": f["pares_encontrados"],
        "tentativas": tentativas,
    }


def imprimir_features(estado, nivel_idx):
    feats = obter_features_sessao(estado)
    print(f"\n=== Features do jogador – Nível {nivel_idx + 1} ===")
    for k, v in feats.items():
        print(f"  {k}: {v}")
    print("=" * 40)


# ------------------------------------------------------------
# Menu
# ------------------------------------------------------------
def ecra_opcoes(opcoes):
    largura_botao = 180
    espaco_botoes = 14
    x_inicial = (LARGURA - (4 * largura_botao + 3 * espaco_botoes)) // 2
    rects_niveis = [
        pygame.Rect(x_inicial + i * (largura_botao + espaco_botoes), 280,
                    largura_botao, 60)
        for i in range(len(NIVEIS))
    ]
    largura_dif = 220
    espaco_dif = 16
    x_dif = (LARGURA - (3 * largura_dif + 2 * espaco_dif)) // 2
    rects_dificuldades = [
        pygame.Rect(x_dif + i * (largura_dif + espaco_dif), 405, largura_dif, 60)
        for i in range(len(DIFICULDADES))
    ]
    rect_voltar = pygame.Rect(LARGURA // 2 - 110, 525, 220, 56)

    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT or (evento.type == pygame.KEYDOWN
                                              and evento.key == pygame.K_ESCAPE):
                return opcoes
            if clicou_botao(evento, rect_voltar):
                return opcoes
            for idx, rect in enumerate(rects_niveis):
                if clicou_botao(evento, rect):
                    opcoes["nivel_inicial"] = idx
            for nivel, rect in zip((d for d, _ in DIFICULDADES), rects_dificuldades):
                if clicou_botao(evento, rect):
                    opcoes["dificuldade"] = nivel

        desenhar_gradiente()
        desenhar_texto_centrado("ESCOLHER NÍVEL", fonte_grande, COR_TEXTO, (LARGURA // 2, 130))
        desenhar_texto_centrado("Nível inicial (número de pares)",
                                fonte_sub, COR_TEXTO_SUAVE, (LARGURA // 2, 220))
        for idx, (rect, n_pares) in enumerate(zip(rects_niveis, NIVEIS)):
            desenhar_botao(rect, f"{idx + 1}  ·  {n_pares} pares",
                           seleccionado=(opcoes["nivel_inicial"] == idx))
        desenhar_texto_centrado("Dificuldade (restrições do tabuleiro)",
                                fonte_sub, COR_TEXTO_SUAVE, (LARGURA // 2, 355))
        for (nivel, nome), rect in zip(DIFICULDADES, rects_dificuldades):
            desenhar_botao(rect, f"{nivel}  ·  {nome}",
                           seleccionado=(opcoes["dificuldade"] == nivel))
        desenhar_botao(rect_voltar, "← Voltar ao Menu", cor_base=(60, 60, 80))

        pygame.display.flip()
        relogio.tick(FPS)


def ecra_menu(opcoes):
    rect_jogador = pygame.Rect(LARGURA // 2 - 200, 280, 400, 60)
    rect_demo = pygame.Rect(LARGURA // 2 - 200, 355, 400, 60)
    rect_opcoes = pygame.Rect(LARGURA // 2 - 200, 430, 400, 60)
    rect_sair = pygame.Rect(LARGURA // 2 - 200, 505, 400, 60)

    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return None
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_1:
                    return "jogador", opcoes
                if evento.key == pygame.K_2:
                    return "demo", opcoes
                if evento.key == pygame.K_3:
                    ecra_opcoes(opcoes)
                if evento.key == pygame.K_ESCAPE:
                    return None
            if clicou_botao(evento, rect_jogador):
                return "jogador", opcoes
            if clicou_botao(evento, rect_demo):
                return "demo", opcoes
            if clicou_botao(evento, rect_opcoes):
                ecra_opcoes(opcoes)
            if clicou_botao(evento, rect_sair):
                return None

        desenhar_gradiente()
        sombra = fonte_grande.render("MEMORY MASTER", True, (10, 12, 20))
        ecra.blit(sombra, sombra.get_rect(center=(LARGURA // 2 + 2, 152)))
        desenhar_texto_centrado("MEMORY MASTER", fonte_grande, COR_TEXTO, (LARGURA // 2, 150))
        desenhar_texto_centrado("Jogo de memória com Inteligência Artificial",
                                fonte_sub, COR_TEXTO_SUAVE, (LARGURA // 2, 210))
        nivel = opcoes["nivel_inicial"]
        dificuldade = dict(DIFICULDADES).get(opcoes["dificuldade"], "Fácil")
        desenhar_texto_centrado(
            f"Nível {nivel + 1} ({NIVEIS[nivel]} pares) · Dificuldade: {dificuldade}",
            fonte_hud, COR_ACENTO, (LARGURA // 2, 245))

        rato = pygame.mouse.get_pos()
        for rect, texto, cor_base in [
            (rect_jogador, "1   Modo Jogador  (Humano vs Bot)", COR_BOTAO),
            (rect_demo, "2   Modo Demonstração  (Bot vs Bot)", COR_BOTAO),
            (rect_opcoes, "3   Escolher nível / dificuldade", COR_BOTAO),
            (rect_sair, "ESC   Sair", (60, 60, 80)),
        ]:
            hover = rect.collidepoint(rato)
            cor = COR_BOTAO_HOVER if hover else cor_base
            sombra_rect = rect.move(0, 4)
            pygame.draw.rect(ecra, (12, 13, 22), sombra_rect, border_radius=14)
            pygame.draw.rect(ecra, cor, rect, border_radius=14)
            pygame.draw.rect(ecra, COR_BOTAO_BORDA if hover else COR_PAINEL_BORDA, rect, 2, border_radius=14)
            desenhar_texto_centrado(texto, fonte_menu, COR_TEXTO, rect.center)

        pygame.display.flip()
        relogio.tick(FPS)


def ecra_resultado(estado, nivel_idx, modo, nivel_ml):
    rect_continuar = pygame.Rect(LARGURA // 2 - 210, 470, 200, 56)
    rect_menu = pygame.Rect(LARGURA // 2 + 10, 470, 200, 56)
    rect_sair = pygame.Rect(LARGURA // 2 - 100, 545, 200, 50)

    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "sair"
            if clicou_botao(evento, rect_continuar):
                return "continuar"
            if clicou_botao(evento, rect_menu):
                return "menu"
            if clicou_botao(evento, rect_sair):
                return "sair"
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return "continuar"
                if evento.key == pygame.K_ESCAPE:
                    return "menu"

        desenhar_gradiente()
        desenhar_texto_centrado(f"FIM DO NÍVEL {nivel_idx + 1}",
                                fonte_grande, COR_TEXTO, (LARGURA // 2, 160))
        pontos = estado.pontuacao
        if modo == "jogador":
            linhas = [
                f"Pontuação do humano: {pontos.get('humano', 0)} pares",
                f"Pontuação do bot: {pontos.get('bot', 0)} pares",
                f"Nível detectado pelo ML: {nivel_ml or '—'}",
            ]
        else:
            linhas = [
                f"Bot A: {pontos.get('bot_a', 0)} pares",
                f"Bot B: {pontos.get('bot_b', 0)} pares",
                "Demonstração concluída",
            ]
        y = 250
        for texto in linhas:
            desenhar_texto_centrado(texto, fonte_sub, COR_TEXTO_SUAVE, (LARGURA // 2, y))
            y += 45
        desenhar_botao(rect_continuar, "Continuar")
        desenhar_botao(rect_menu, "← Menu", cor_base=(60, 60, 80))
        desenhar_botao(rect_sair, "Sair", cor_base=(80, 55, 65))

        pygame.display.flip()
        relogio.tick(FPS)


# ------------------------------------------------------------
# Jogo
# ------------------------------------------------------------
def criar_agentes(modo):
    """Cria os bot_ids usados no modo escolhido."""
    if modo == "demo":
        return {
            "bot_a": AgenteBot(nome="Bot A", nivel="INICIANTE", bot_id="bot_a"),
            "bot_b": AgenteBot(nome="Bot B", nivel="AVANCADO", bot_id="bot_b"),
        }
    return {"bot": AgenteBot(nome="Bot", nivel="INTERMEDIARIO", bot_id="bot")}


def jogar(modo, opcoes):
    nivel_idx = opcoes["nivel_inicial"]
    dificuldade = opcoes["dificuldade"]
    bots = criar_agentes(modo)
    while nivel_idx < len(NIVEIS):
        n_pares = NIVEIS[nivel_idx]
        estado = novo_jogo(n_pares=n_pares, dificuldade=dificuldade, modo=modo)
        mapa_visual = mapa_emojis(estado)

        if modo == "demo":
            estado.pontuacao = {"bot_a": 0, "bot_b": 0}
            estado.turno = "bot_a"
        else:
            estado.pontuacao = {"humano": 0, "bot": 0}
            estado.turno = "humano"
        estado.nivel_detectado = (bots.get(estado.turno) or bots["bot"]).nivel
        estado.ultima_decisao = ""
        if estado.turno == "humano":
            registar_inicio_turno_humano(estado)

        estado.features_atuais = {
            "tempo_resposta": [],
            "erros_consecutivos": 0,
            "pares_encontrados": 0,
            "tentativas": 0,
            "cliques_canto": 0,
            "cliques_centro": 0,
        }
        estado.tempo_inicio_turno = None
        estado.primeira_carta_turno = None

        resultado = loop_partida(estado, nivel_idx, modo, bots, mapa_visual, dificuldade)
        if resultado == "sair":
            return "sair"
        if resultado is None:
            return None

        nivel_jogado = nivel_idx
        nivel_ml = None
        if modo == "jogador":
            imprimir_features(estado, nivel_idx)
            features = obter_features_sessao(estado)
            try:
                bot_adaptativo, nivel_ml = criar_bot_adaptativo(features, nome="Bot", bot_id="bot")
                actualizar_conjunto_dados(features, nivel_ml)
            except Exception as erro:
                print(f"ML indisponível ({erro}); a manter o nível actual.")
                bot_adaptativo = AgenteBot(nome="Bot", nivel=bots["bot"].nivel, bot_id="bot")
                nivel_ml = bot_adaptativo.nivel
            print(f"Nível detectado pelo ML: {nivel_ml}")
            bots = {"bot": bot_adaptativo}

        if resultado == "vitoria_humano" or modo == "demo":
            nivel_idx += 1

        acao = ecra_resultado(estado, nivel_jogado, modo, nivel_ml)
        if acao == "sair":
            return "sair"
        if acao == "menu":
            return None


def loop_partida(estado, nivel_idx, modo, bots, mapa_visual, dificuldade=1):
    primeira = None
    segunda = None
    tempo_revelacao = 0
    aguardar_bot = estado.turno in bots
    tempo_bot = time.time()
    erro_pos = None
    tempo_erro = 0
    animacoes = {}
    mostrar_pontuacao = False

    def actualizar_agentes(pos1, pos2, simbolo1, simbolo2, resultado):
        observacao = {
            pos1: (simbolo1, resultado == "par"),
            pos2: (simbolo2, resultado == "par"),
        }
        for agente in bots.values():
            agente.actualizar_memoria(estado, observacao)
            agente.registar_resultado((pos1, pos2), resultado)
            estado.memoria_bots[agente.bot_id] = dict(agente.memoria)

    while True:
        rects = calcular_rects(estado)
        agora = time.time()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "sair"
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    if mostrar_pontuacao:
                        mostrar_pontuacao = False
                        tempo_bot = time.time()
                    else:
                        return None
                elif evento.key in (pygame.K_p, pygame.K_P):
                    mostrar_pontuacao = not mostrar_pontuacao
                    tempo_bot = time.time()
            if mostrar_pontuacao:
                if clicou_botao(evento, rect_botao_fechar()):
                    mostrar_pontuacao = False
                    tempo_bot = time.time()
                continue
            if clicou_botao(evento, rect_botao_menu()):
                return None
            if clicou_botao(evento, rect_botao_sair()):
                return "sair"
            if clicou_botao(evento, rect_botao_pontuacao()):
                mostrar_pontuacao = True
                tempo_bot = time.time()
                continue

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if modo == "jogador" and estado.turno == "humano" and segunda is None and not aguardar_bot:
                    pos_clicada = None
                    for pos, rect in rects.items():
                        if rect.collidepoint(evento.pos):
                            pos_clicada = pos
                            break
                    if pos_clicada is None:
                        continue
                    carta = estado.tabuleiro.cartas[pos_clicada]
                    if carta.encontrada or carta.virada:
                        continue

                    registar_clique_humano(estado, pos_clicada)

                    if primeira is None:
                        estado.tabuleiro.revelar(pos_clicada)
                        animacoes[pos_clicada] = {"inicio": time.time()}
                        primeira = pos_clicada
                    else:
                        if pos_clicada == primeira:
                            continue
                        estado.tabuleiro.revelar(pos_clicada)
                        animacoes[pos_clicada] = {"inicio": time.time()}
                        segunda = pos_clicada
                        tempo_revelacao = agora

        if not mostrar_pontuacao and segunda is not None and agora - tempo_revelacao >= TEMPO_ESPERA:
            pos1, pos2 = primeira, segunda
            simbolo1 = estado.tabuleiro.cartas[pos1].simbolo
            simbolo2 = estado.tabuleiro.cartas[pos2].simbolo
            primeira = None
            segunda = None
            _, resultado = aplicar_jogada(estado, pos1, pos2)
            actualizar_agentes(pos1, pos2, simbolo1, simbolo2, resultado)
            if resultado == "erro":
                erro_pos = pos1
                tempo_erro = agora
            if modo == "jogador":
                registar_resultado_turno(estado, resultado)
                if estado.turno == "humano":
                    registar_inicio_turno_humano(estado)
            aguardar_bot = estado.turno in bots
            tempo_bot = time.time()

        if not mostrar_pontuacao and aguardar_bot and segunda is None and not estado.tabuleiro.fim_de_jogo():
            if time.time() - tempo_bot > DELAY_BOT:
                agente = bots.get(estado.turno)
                accao = agente.decidir(estado) if agente is not None else None
                if accao is not None:
                    p1, p2 = accao
                    estado.tabuleiro.revelar(p1)
                    estado.tabuleiro.revelar(p2)
                    animacoes[p1] = {"inicio": time.time()}
                    animacoes[p2] = {"inicio": time.time()}
                    primeira = p1
                    segunda = p2
                    tempo_revelacao = time.time()
                    estado.nivel_detectado = agente.nivel
                    if agente.ultimo_log:
                        estado.ultima_decisao = (
                            f"{agente.ultimo_log.get('algoritmo')} · {agente.ultimo_log.get('motivo')}"
                        )
                aguardar_bot = False

        desenhar_gradiente()
        desenhar_hud(estado, nivel_idx, modo, dificuldade, mostrar_pontuacao)
        desenhar_cartas(estado, rects, animacoes, mapa_visual,
                        erro_pos if agora - tempo_erro < 0.4 else None)
        if modo == "demo":
            desenhar_painel_memoria(estado, mapa_visual)
        if mostrar_pontuacao:
            desenhar_overlay_pontuacao(estado, nivel_idx)

        if estado.tabuleiro.fim_de_jogo():
            if modo == "jogador":
                return "vitoria_humano" if estado.pontuacao.get("humano", 0) >= estado.pontuacao.get("bot", 0) else "vitoria_bot"
            return "vitoria_humano"

        pygame.display.flip()
        relogio.tick(FPS)


def main():
    opcoes = {"nivel_inicial": 0, "dificuldade": 1}
    while True:
        escolha = ecra_menu(opcoes)
        if escolha is None:
            break
        modo, opcoes = escolha
        if jogar(modo, opcoes) == "sair":
            break
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()