
import pygame
import random
import numpy as np

from enum import Enum
from collections import namedtuple

pygame.init()
fonte = pygame.font.SysFont("Helvetica", 35)

class Direcao(Enum):
    DIREITA = 1
    ESQUERDA = 2
    CIMA = 3
    BAIXO = 4
    
Ponto = namedtuple('Ponto', 'x, y')

# cores rgb
BRANCO = (255, 255, 255)
VERMELHO = (200,0,0)
AZUL1 = (0, 0, 255)
AZUL2 = (0, 100, 255)
PRETO = (0,0,0)

TAMANHO_BLOCO = 20
FPS = 50

LARGURA = 800 # largura da tela
ALTURA = 620    # altura da tela

class JogoDaCobrinhaIA:
    def __init__(self, largura=LARGURA, altura=ALTURA):
        self.largura = largura
        self.altura = altura
        # tela inicial
        self.tela = pygame.display.set_mode((self.largura, self.altura))
        pygame.display.set_caption('Jogo da Cobrinha')
        self.fps = pygame.time.Clock()
        self.resetar()
    
    def resetar(self):
        # estado inicial do jogo (cobrinha indo para direita)
        self.direcao = Direcao.DIREITA
        
        self.cabeca = Ponto((self.largura//(TAMANHO_BLOCO*5))*TAMANHO_BLOCO, (self.altura//(TAMANHO_BLOCO*5))*TAMANHO_BLOCO) # posicao inicial da cabeça da cobrinha
        # corpo da cobrinha é uma lista de pontos (x,y)
        self.cobrinha = [
                      self.cabeca,  
                      Ponto(self.cabeca.x-TAMANHO_BLOCO, self.cabeca.y), # 2º bloco que a cobrinha ja comeca
                      Ponto(self.cabeca.x-(2*TAMANHO_BLOCO), self.cabeca.y) # 3º bloco que a cobrinha ja comeca
                      ] 
        
        self.pontuacao = 0
        self.comida = None
        self._gerar_comida()
        self.tempo_partida = 0
        
    
        
    def _gerar_comida(self):
        x = random.randint(0, (self.largura-TAMANHO_BLOCO )//TAMANHO_BLOCO )*TAMANHO_BLOCO # 
        y = random.randint(0, (self.altura-TAMANHO_BLOCO )//TAMANHO_BLOCO )*TAMANHO_BLOCO
        self.comida = Ponto(x, y)
        if self.comida in self.cobrinha: # conferir se não vai gerar a comida em cima do corpo da cobrinha
            self._gerar_comida()
        
    def play_step(self, acao):
        
        self.tempo_partida += 1 # faz o tempo da partida passar
        
        # 1. pega teclas que o usuário pressionou
        for evento in pygame.event.get(): # checando se alguma tecla foi pressionou
            if evento.type == pygame.QUIT: # checando se clicou no "x" da janela para fechar o jogo
                pygame.quit() # fecha o jogo
                quit()
        
        # 2. movimentacao
        self._move(acao) # atualiza a cabeça da cobrinha
        self.cobrinha.insert(0, self.cabeca) # insere um ponto na primeira posicao da cabeça da cobrinha conforme ela for andando, isso gera na tela o movimento
        
        # 3. verifica se game over
        recompensa = 0
        game_over = False
        if self.is_collision() or self.tempo_partida > 60*len(self.cobrinha ):
            game_over = True
            recompensa = -10
            return recompensa,  game_over, self.pontuacao
            
        # 4. cria uma nova comida ou continua o movimento
        # se colidiu com a comida
        if self.cabeca == self.comida:
            self.pontuacao += 1
            recompensa = 10
            self._gerar_comida()
        # se não tá colidindo com nada
        else:
            self.cobrinha.pop() # apaga o último ponto da cobrinha conforme ela for andando, isso gera na tela o movimento
        
        # 5. atualiza tela e o clock
        self.atualiza_tela()
        self.fps.tick(FPS)
        # 6. retorna recompensa, game over e a pontuação
        return recompensa, game_over, self.pontuacao
    
    def is_collision(self, pt=None):
        if pt is None:
            pt = self.cabeca
        # colide com limite da tela
        if pt.x > self.largura - TAMANHO_BLOCO or pt.x < 0 or pt.y > self.altura - TAMANHO_BLOCO or pt.y < 0:
            return True
        # colide com o próprio corpo
        if pt in self.cobrinha[1:]:
            return True
        
        return False
        
    def atualiza_tela(self):
        self.tela.fill(PRETO)
        
        for ponto in self.cobrinha: # desenha todos os pontos (x,y) dentro da lista de pontos que é a cobrinha
            pygame.draw.rect(self.tela, AZUL1, pygame.Rect(ponto.x, ponto.y, TAMANHO_BLOCO, TAMANHO_BLOCO)) # desenha os pontos da cobrinha (lista) na tela
            pygame.draw.rect(self.tela, AZUL2, pygame.Rect(ponto.x+4, ponto.y+4, 12, 12)) # desenha pontos um pouco maiores para fazer de borda
            
        pygame.draw.rect(self.tela, VERMELHO, pygame.Rect(self.comida.x, self.comida.y, TAMANHO_BLOCO, TAMANHO_BLOCO)) # desenha a comida
        
        text = fonte.render("Pontos: " + str(self.pontuacao), True, BRANCO)
        self.tela.blit(text, [0, 0])
        pygame.display.flip()
        
    def _move(self, acao):
        # [reto, direita, esquerda]
        
        sentido_horario = [Direcao.DIREITA, Direcao.BAIXO, Direcao.ESQUERDA, Direcao.CIMA]
        index = sentido_horario.index(self.direcao)
        
        if np.array_equal(acao, [1, 0, 0]):
            nova_direcao = sentido_horario[index] # não muda
        elif np.array_equal(acao, [0, 1, 0]):
            novo_index = (index+1) % 4 
            nova_direcao = sentido_horario[novo_index] # vira para direita: d -> b -> e -> c 
        
        else: # [0, 1, 0]
            novo_index = (index-1) % 4 
            nova_direcao = sentido_horario[novo_index] # vira para esquerda: d -> c -> e -> b
        
        self.direcao = nova_direcao 
        
        x = self.cabeca.x
        y = self.cabeca.y
        if self.direcao == Direcao.DIREITA: # se ta movendo para direita
            x += TAMANHO_BLOCO # aumenta o valor da posição x por um bloco
        elif self.direcao == Direcao.ESQUERDA: # se a movendo para esquerda
            x -= TAMANHO_BLOCO # diminui o valor da posição x por um bloco
        elif self.direcao == Direcao.BAIXO: # se tá movendo para baixo
            y += TAMANHO_BLOCO # aumenta o valor da posição y por um bloco
        elif self.direcao == Direcao.CIMA: # se tá movendo par cima
            y -= TAMANHO_BLOCO # diminui o valor da posição y por um bloco
            
        self.cabeca = Ponto(x, y)
            
