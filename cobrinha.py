import pygame
import time
import random
import colorsys
import os
import math
from abc import ABC, abstractmethod

# --- CONFIGURAÇÕES E CONSTANTES ---
ARQUIVO_RANKING = "ranking.txt"
LARGURA = 600
ALTURA = 400 
TAMANHO_BLOCO = 20
FPS_BASE = 12

# Cores
BRANCO = (255, 255, 255)
AMARELO = (255, 255, 102)
AMARELO_CLARO = (255, 255, 220)
PRETO = (0, 0, 0)
VERMELHO = (213, 50, 80)
VERDE = (0, 255, 0)
CINZA = (100, 100, 100) 
AZUL_NEON = (0, 255, 255)

# --- UTILITÁRIOS ---
class Utils:
    @staticmethod
    def aplicar_skin(skin_id, i, t):
        try:
            # 0. CLASSICA
            if skin_id == 0: return VERDE
            # 1. ARCO-IRIS
            elif skin_id == 1:
                hue = (i * 0.05 + t) % 1.0
                rgb = colorsys.hsv_to_rgb(hue, 1.0, 1.0)
                return (int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255))
            # 2. NEON
            elif skin_id == 2:
                brilho = int(((math.sin(t * 8) + 1) / 2) * 155) + 100
                return (0, brilho, brilho)
            # 3. LAVA
            elif skin_id == 3:
                fogo = (math.sin(i * 0.5 + t * 5) + 1) / 2
                return (255, int(50 + (fogo * 100)), 0)
            # 4. FANTASMA
            elif skin_id == 4:
                return (200, 200, 255) if (int(t * 10) % 2 == 0) else (50, 50, 80)
            # 5. MATRIX
            elif skin_id == 5:
                brilho = (math.sin(i * 0.3 - t * 10) + 1) / 2 
                g = int(50 + (brilho * 205))
                return (0, g, 0)
            # 6. OURO
            elif skin_id == 6:
                reflexo = (math.sin(i * 0.2 + t * 5) + 1) / 2
                r = 255
                g = int(215 + (reflexo * 40)) 
                b = int(reflexo * 100)
                return (r, g, b)
            # 7. ELETRICA
            elif skin_id == 7:
                fase = int(t * 20 + i) % 3
                if fase == 0: return (30, 30, 255)   
                elif fase == 1: return (200, 200, 255) 
                else: return (0, 0, 100)
            # 8. CANDY
            elif skin_id == 8:
                hue = (i * 0.02 - t * 0.5) % 1.0
                rgb = colorsys.hsv_to_rgb(hue, 0.5, 1.0)
                return (int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255))
            # 9. TOXICA
            elif skin_id == 9:
                if (i + int(t * 5)) % 2 == 0: return (180, 0, 255)
                else: return (50, 255, 0)
        except: return VERDE
        return VERDE

    @staticmethod
    def salvar_pontuacao(nome, pontos):
        if isinstance(pontos, int):
            with open(ARQUIVO_RANKING, "a") as f: f.write(f"{nome}:{pontos}\n")

    @staticmethod
    def ler_ranking():
        if not os.path.exists(ARQUIVO_RANKING): return []
        ranking = []
        try:
            with open(ARQUIVO_RANKING, "r") as f:
                for l in f:
                    if ":" in l:
                        parts = l.strip().split(":")
                        if len(parts) == 2:
                            n, p = parts
                            ranking.append((n, int(p)))
        except: pass
        ranking.sort(key=lambda x: x[1], reverse=True)
        return ranking[:5]

class Particula:
    def __init__(self, x, y, cor):
        self.x = x
        self.y = y
        self.cor = cor
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.vida = 255

    def atualizar(self):
        self.x += self.vx
        self.y += self.vy
        self.vida -= 15

    def desenhar(self, superficie):
        if self.vida > 0:
            p_cor = list(self.cor)
            fator = self.vida / 255
            p_cor = (int(p_cor[0]*fator), int(p_cor[1]*fator), int(p_cor[2]*fator))
            pygame.draw.rect(superficie, p_cor, [self.x, self.y, 4, 4])

# --- MÁQUINA DE ESTADOS ---

class GameState(ABC):
    def __init__(self, game):
        self.game = game
        self.fonte_titulo = pygame.font.SysFont("bahnschrift", 25)
        self.fonte_texto = pygame.font.SysFont("comicsansms", 20)
        self.fonte_pequena = pygame.font.SysFont("lucidaconsole", 18)

    @abstractmethod
    def handle_events(self, eventos): pass

    @abstractmethod
    def update(self): pass

    @abstractmethod
    def draw(self, surface): pass

# --- ESTADOS DE MENU ---

class ModeSelectState(GameState):
    def __init__(self, game):
        super().__init__(game)

    def handle_events(self, eventos):
        for e in eventos:
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_1 or e.key == pygame.K_KP1:
                    self.game.mudar_estado(SkinSelectState(self.game, num_jogadores=1))
                if e.key == pygame.K_2 or e.key == pygame.K_KP2:
                    self.game.mudar_estado(SkinSelectState(self.game, num_jogadores=2))

    def update(self): pass

    def draw(self, surface):
        surface.fill(PRETO)
        msg = self.fonte_titulo.render(f"Bem-vindo, {self.game.nome_usuario}!", True, BRANCO)
        surface.blit(msg, [LARGURA / 6, 80])
        
        info1 = self.fonte_texto.render("Pressione [1] para SINGLEPLAYER", True, VERDE)
        info2 = self.fonte_texto.render("Pressione [2] para MULTIPLAYER", True, AMARELO)
        
        surface.blit(info1, [LARGURA / 6, 150])
        surface.blit(info2, [LARGURA / 6, 200])

class SkinSelectState(GameState):
    def __init__(self, game, num_jogadores):
        super().__init__(game)
        self.num_jogadores = num_jogadores
        self.skins = [
            "1. CLASSICA", "2. ARCO-IRIS", "3. NEON", "4. LAVA", "5. FANTASMA",
            "6. MATRIX", "7. OURO", "8. ELETRICA", "9. CANDY", "10. TOXICA"
        ]
        
        self.turno_escolha = 1 
        self.selecionado = 0
        self.p1_skin = 0
        self.p2_skin = 0
        
        self.scroll_offset = 0
        self.max_visible_items = 6

    def handle_events(self, eventos):
        for e in eventos:
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_UP:
                    self.selecionado = (self.selecionado - 1) % len(self.skins)
                    if self.selecionado < self.scroll_offset:
                        self.scroll_offset = self.selecionado
                    if self.selecionado == len(self.skins) - 1:
                        self.scroll_offset = len(self.skins) - self.max_visible_items

                if e.key == pygame.K_DOWN:
                    self.selecionado = (self.selecionado + 1) % len(self.skins)
                    if self.selecionado >= self.scroll_offset + self.max_visible_items:
                        self.scroll_offset = self.selecionado - self.max_visible_items + 1
                    if self.selecionado == 0:
                        self.scroll_offset = 0
                
                if e.key == pygame.K_RETURN:
                    if self.turno_escolha == 1:
                        self.p1_skin = self.selecionado
                        if self.num_jogadores == 1:
                            self.game.mudar_estado(PlayState(self.game, self.num_jogadores, self.p1_skin))
                        else:
                            self.turno_escolha = 2
                            self.selecionado = 0
                            self.scroll_offset = 0 
                            
                    elif self.turno_escolha == 2:
                        if self.selecionado != self.p1_skin:
                            self.p2_skin = self.selecionado
                            self.game.mudar_estado(PlayState(self.game, self.num_jogadores, self.p1_skin, self.p2_skin))

    def update(self): pass

    def draw(self, surface):
        surface.fill(PRETO)
        
        if self.turno_escolha == 1:
            titulo = f"JOGADOR 1: Escolha sua Skin"
            cor_titulo = VERDE
        else:
            titulo = f"JOGADOR 2: Escolha sua Skin"
            cor_titulo = AMARELO

        surface.blit(self.fonte_titulo.render(titulo, True, cor_titulo), [LARGURA / 4, 30])
        
        for i in range(self.scroll_offset, min(self.scroll_offset + self.max_visible_items, len(self.skins))):
            nome = self.skins[i]
            pos_index = i - self.scroll_offset
            y_pos = 90 + (pos_index * 40)
            
            is_cursor = (i == self.selecionado)
            is_taken = (self.turno_escolha == 2 and i == self.p1_skin)
            
            if is_taken:
                cor_texto = CINZA
                texto_final = nome + " (USO)"
            elif is_cursor:
                cor_texto = VERDE if self.turno_escolha == 1 else AMARELO
                texto_final = "> " + nome
            else:
                cor_texto = BRANCO
                texto_final = nome

            surface.blit(self.fonte_texto.render(texto_final, True, cor_texto), [LARGURA / 3, y_pos])
            
            if not is_taken:
                cor_preview = Utils.aplicar_skin(i, 0, time.time())
                pygame.draw.rect(surface, cor_preview, [LARGURA/3 - 40, y_pos + 5, 20, 20])
        
        total = len(self.skins)
        if self.scroll_offset > 0:
             surface.blit(self.fonte_pequena.render("^", True, BRANCO), [LARGURA/2, 70])
        if self.scroll_offset + self.max_visible_items < total:
             surface.blit(self.fonte_pequena.render("v", True, BRANCO), [LARGURA/2, 340])

class PlayState(GameState):
    def __init__(self, game, num_jogadores, skin_p1, skin_p2=None):
        super().__init__(game)
        self.num_jogadores = num_jogadores
        self.skin_p1 = skin_p1
        self.skin_p2 = skin_p2 if skin_p2 is not None else 0
        
        start_x_p1 = (LARGURA // 4) * 3
        start_x_p2 = (LARGURA // 4)
        
        self.p1_x = round(start_x_p1 / TAMANHO_BLOCO) * TAMANHO_BLOCO
        self.p1_y = round((ALTURA / 2) / TAMANHO_BLOCO) * TAMANHO_BLOCO
        
        self.p2_x = round(start_x_p2 / TAMANHO_BLOCO) * TAMANHO_BLOCO
        self.p2_y = round((ALTURA / 2) / TAMANHO_BLOCO) * TAMANHO_BLOCO

        self.p1_dx = 0; self.p1_dy = 0
        self.p1_corpo = []
        self.p1_comp = 1
        self.p1_vivo = True

        self.p2_dx = 0; self.p2_dy = 0
        self.p2_corpo = []
        self.p2_comp = 1
        self.p2_vivo = True if num_jogadores == 2 else False

        self.particulas = []
        self.comida_x, self.comida_y = self.gerar_comida()
        
        self.especial_x, self.especial_y = -100, -100
        self.especial_ativa = False
        self.especial_timer = 0

    def gerar_comida(self):
        while True:
            x = round(random.randrange(0, LARGURA - TAMANHO_BLOCO) / float(TAMANHO_BLOCO)) * float(TAMANHO_BLOCO)
            y = round(random.randrange(0, ALTURA - TAMANHO_BLOCO) / float(TAMANHO_BLOCO)) * float(TAMANHO_BLOCO)
            ocupado = False
            for b in self.p1_corpo:
                if b[0] == x and b[1] == y: ocupado = True
            if self.num_jogadores == 2:
                for b in self.p2_corpo:
                    if b[0] == x and b[1] == y: ocupado = True
            if not ocupado: return x, y

    def handle_events(self, eventos):
        for e in eventos:
            if e.type == pygame.KEYDOWN:
                # P1
                if e.key == pygame.K_LEFT and self.p1_dx == 0:  self.p1_dx = -TAMANHO_BLOCO; self.p1_dy = 0
                elif e.key == pygame.K_RIGHT and self.p1_dx == 0: self.p1_dx = TAMANHO_BLOCO; self.p1_dy = 0
                elif e.key == pygame.K_UP and self.p1_dy == 0:    self.p1_dy = -TAMANHO_BLOCO; self.p1_dx = 0
                elif e.key == pygame.K_DOWN and self.p1_dy == 0:  self.p1_dy = TAMANHO_BLOCO; self.p1_dx = 0
                # P2
                if self.num_jogadores == 2:
                    if e.key == pygame.K_a and self.p2_dx == 0:   self.p2_dx = -TAMANHO_BLOCO; self.p2_dy = 0
                    elif e.key == pygame.K_d and self.p2_dx == 0: self.p2_dx = TAMANHO_BLOCO; self.p2_dy = 0
                    elif e.key == pygame.K_w and self.p2_dy == 0: self.p2_dy = -TAMANHO_BLOCO; self.p2_dx = 0
                    elif e.key == pygame.K_s and self.p2_dy == 0: self.p2_dy = TAMANHO_BLOCO; self.p2_dx = 0

    def mover_cobra(self, x, y, dx, dy, corpo, comp):
        x += dx
        y += dy
        if x >= LARGURA: x = 0
        elif x < 0: x = LARGURA - TAMANHO_BLOCO
        if y >= ALTURA: y = 0
        elif y < 0: y = ALTURA - TAMANHO_BLOCO
        cabeca = [x, y]
        corpo.append(cabeca)
        if len(corpo) > comp: del corpo[0]
        return x, y, cabeca

    def verificar_morte(self, cabeca, meu_corpo, outro_corpo=None):
        for bloco in meu_corpo[:-1]:
            if bloco == cabeca: return True
        if outro_corpo:
            for bloco in outro_corpo:
                if bloco == cabeca: return True
        return False

    def trigger_game_over(self, msg, pontuacao=None):
        # Passa as configs atuais para o GameOverState permitir o Restart Rápido
        self.game.mudar_estado(GameOverState(
            self.game, 
            msg, 
            pontuacao, 
            self.num_jogadores, 
            self.skin_p1, 
            self.skin_p2
        ))

    def update(self):
        if self.p1_vivo:
            self.p1_x, self.p1_y, cabeca_p1 = self.mover_cobra(self.p1_x, self.p1_y, self.p1_dx, self.p1_dy, self.p1_corpo, self.p1_comp)
        
        cabeca_p2 = None
        if self.num_jogadores == 2 and self.p2_vivo:
            self.p2_x, self.p2_y, cabeca_p2 = self.mover_cobra(self.p2_x, self.p2_y, self.p2_dx, self.p2_dy, self.p2_corpo, self.p2_comp)

        morreu_p1 = self.verificar_morte(cabeca_p1, self.p1_corpo, self.p2_corpo if self.num_jogadores == 2 else None)
        morreu_p2 = False
        if self.num_jogadores == 2:
            morreu_p2 = self.verificar_morte(cabeca_p2, self.p2_corpo, self.p1_corpo)
            if cabeca_p1 == cabeca_p2: # Choque frontal
                morreu_p1 = True; morreu_p2 = True

        if morreu_p1 and morreu_p2:
            self.trigger_game_over("EMPATE!")
            return
        elif morreu_p1:
            msg = "JOGADOR 2 VENCEU!" if self.num_jogadores == 2 else f"Voce perdeu! Pontos: {self.p1_comp-1}"
            pts = None if self.num_jogadores==2 else self.p1_comp-1
            self.trigger_game_over(msg, pts)
            return
        elif morreu_p2:
            self.trigger_game_over("JOGADOR 1 VENCEU!", None)
            return

        comeram = False
        if abs(self.p1_x - self.comida_x) < 5 and abs(self.p1_y - self.comida_y) < 5:
            self.p1_comp += 1; comeram = True
            for _ in range(5): self.particulas.append(Particula(self.comida_x, self.comida_y, AMARELO))

        if self.num_jogadores == 2 and abs(self.p2_x - self.comida_x) < 5 and abs(self.p2_y - self.comida_y) < 5:
            self.p2_comp += 1; comeram = True
            for _ in range(5): self.particulas.append(Particula(self.comida_x, self.comida_y, BRANCO))

        if comeram:
            self.comida_x, self.comida_y = self.gerar_comida()
            if random.random() <= 0.20 and not self.especial_ativa:
                self.especial_x, self.especial_y = self.gerar_comida()
                self.especial_ativa = True; self.especial_timer = pygame.time.get_ticks()

        if self.especial_ativa:
            if pygame.time.get_ticks() - self.especial_timer > 3000: self.especial_ativa = False
            else:
                if abs(self.p1_x - self.especial_x) < 5 and abs(self.p1_y - self.especial_y) < 5:
                    self.p1_comp += 5; self.especial_ativa = False
                if self.num_jogadores == 2 and abs(self.p2_x - self.especial_x) < 5 and abs(self.p2_y - self.especial_y) < 5:
                    self.p2_comp += 5; self.especial_ativa = False

        for p in self.particulas[:]:
            p.atualizar()
            if p.vida <= 0: self.particulas.remove(p)

    def draw(self, surface):
        surface.fill(PRETO)
        pygame.draw.rect(surface, AMARELO, [self.comida_x, self.comida_y, TAMANHO_BLOCO, TAMANHO_BLOCO])
        
        if self.especial_ativa:
             pygame.draw.rect(surface, AMARELO_CLARO, [self.especial_x, self.especial_y, TAMANHO_BLOCO, TAMANHO_BLOCO])

        for i, x in enumerate(self.p1_corpo):
            cor = Utils.aplicar_skin(self.skin_p1, i, time.time())
            pygame.draw.rect(surface, cor, [x[0], x[1], TAMANHO_BLOCO, TAMANHO_BLOCO])
            if i == len(self.p1_corpo)-1: pygame.draw.circle(surface, PRETO, (int(x[0]+10), int(x[1]+10)), 3)

        if self.num_jogadores == 2:
            for i, x in enumerate(self.p2_corpo):
                cor_p2 = Utils.aplicar_skin(self.skin_p2, i, time.time())
                pygame.draw.rect(surface, cor_p2, [x[0], x[1], TAMANHO_BLOCO, TAMANHO_BLOCO])
                if i == len(self.p2_corpo)-1: pygame.draw.circle(surface, PRETO, (int(x[0]+10), int(x[1]+10)), 3)

        for p in self.particulas: p.desenhar(surface)

        pontos_p1 = self.p1_comp - 1
        if self.num_jogadores == 1:
            surface.blit(self.fonte_texto.render(f"Pontos: {pontos_p1}", True, BRANCO), [10, 10])
        else:
            pontos_p2 = self.p2_comp - 1
            c_p1 = Utils.aplicar_skin(self.skin_p1, 0, 0)
            c_p2 = Utils.aplicar_skin(self.skin_p2, 0, 0)
            surface.blit(self.fonte_texto.render(f"P1: {pontos_p1}", True, c_p1), [10, 10])
            surface.blit(self.fonte_texto.render(f"P2: {pontos_p2}", True, c_p2), [LARGURA - 100, 10])
        
        self.game.target_fps = FPS_BASE + ((pontos_p1 // 5) * 2)

class GameOverState(GameState):
    def __init__(self, game, mensagem_principal, pontuacao, num_jogadores, s1, s2):
        super().__init__(game)
        self.mensagem = mensagem_principal
        
        # Dados para Restart Rápido
        self.num_jogadores = num_jogadores
        self.s1 = s1
        self.s2 = s2
        
        if pontuacao is not None:
            Utils.salvar_pontuacao(self.game.nome_usuario, pontuacao)
        self.top_5 = Utils.ler_ranking()

    def handle_events(self, eventos):
        for e in eventos:
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_q: self.game.running = False
                
                # [M]enu Principal
                if e.key == pygame.K_m: 
                    self.game.mudar_estado(ModeSelectState(self.game))
                
                # [R]einicio Rápido
                if e.key == pygame.K_r:
                    self.game.mudar_estado(PlayState(self.game, self.num_jogadores, self.s1, self.s2))

    def update(self): pass

    def draw(self, surface):
        surface.fill(PRETO)
        texto_msg = self.fonte_titulo.render(self.mensagem, True, AMARELO)
        rect_msg = texto_msg.get_rect(center=(LARGURA/2, 80))
        surface.blit(texto_msg, rect_msg)

        # Instruções de Menu Atualizadas
        txt_opcoes = "[R]einiciar  |  [M]enu  |  [Q]Sair"
        rect_opcoes = self.fonte_pequena.render(txt_opcoes, True, BRANCO)
        surface.blit(rect_opcoes, [LARGURA/2 - rect_opcoes.get_width()/2, 130])

        # Exibir Ranking (apenas se for relevante, mas mantemos sempre pra simplificar)
        y_start = 180
        if self.top_5:
            surface.blit(self.fonte_pequena.render("--- TOP 5 JOGADORES ---", True, AZUL_NEON), [LARGURA/3, y_start])
            for i, (n, p) in enumerate(self.top_5):
                surface.blit(self.fonte_pequena.render(f"{i+1}. {n}: {p} pts", True, BRANCO), [LARGURA / 3, y_start + 30 + (i * 25)])

# --- ENGINE ---

class Game:
    def __init__(self):
        pygame.init()
        self.nome_usuario = input("Digite seu nome de usuário: ").strip().capitalize()
        self.screen = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption(f'Snake Game - {self.nome_usuario}')
        self.clock = pygame.time.Clock()
        self.running = True
        self.target_fps = FPS_BASE
        self.state = ModeSelectState(self)

    def mudar_estado(self, novo_estado):
        self.state = novo_estado

    def run(self):
        while self.running:
            eventos = pygame.event.get()
            for e in eventos:
                if e.type == pygame.QUIT: self.running = False
            
            self.state.handle_events(eventos)
            self.state.update()
            self.state.draw(self.screen)

            pygame.display.update()
            self.clock.tick(self.target_fps)
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()