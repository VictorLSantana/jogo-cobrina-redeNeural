
import pygame
import random
from enum import Enum # todo:remover
from collections import namedtuple #todo:remover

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
FPS = 15

LARGURA = 1200 # largura da tela
ALTURA = 800   # altura da tela

class JogoDaCobrinha:
    def __init__(self, largura=LARGURA, altura=ALTURA):
        self.largura = largura
        self.altura = altura
        # tela inicial
        self.tela = pygame.display.set_mode((self.largura, self.altura))
        pygame.display.set_caption('Cobra')
        self.fps = pygame.time.Clock()
        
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
        
    def _gerar_comida(self):
        x = random.randint(0, (self.largura-TAMANHO_BLOCO )//TAMANHO_BLOCO )*TAMANHO_BLOCO # 
        y = random.randint(0, (self.altura-TAMANHO_BLOCO )//TAMANHO_BLOCO )*TAMANHO_BLOCO
        self.comida = Ponto(x, y)
        if self.comida in self.cobrinha: # conferir se não vai gerar a comida em cima do corpo da cobrinha
            self._gerar_comida()
        
    def play_step(self):
        # 1. pega teclas que o usuário pressionou
        for evento in pygame.event.get(): # checando se alguma tecla foi pressionou
            if evento.type == pygame.QUIT: # checando se clicou no "x" da janela para fechar o jogo
                pygame.quit() # fecha o jogo
                quit()
            if evento.type == pygame.KEYDOWN: # checando se alguma tecla do teclado foi pressionada
                if evento.key == pygame.K_LEFT: 
                    self.direcao = Direcao.ESQUERDA # move para esquerda
                elif evento.key == pygame.K_RIGHT:
                    self.direcao = Direcao.DIREITA  # move para direita
                elif evento.key == pygame.K_UP:
                    self.direcao = Direcao.CIMA     # move para cima
                elif evento.key == pygame.K_DOWN:
                    self.direcao = Direcao.BAIXO    # move para cima
        
        # 2. movimentacao
        self._move(self.direcao) # atualiza a cabeça da cobrinha
        self.cobrinha.insert(0, self.cabeca) # insere um ponto na primeira posicao da cabeça da cobrinha
        
        # 3. verifica se game over
        game_over = False
        if self._is_collision():
            game_over = True
            return game_over, self.pontuacao
            
        # 4. cria uma nova comida ou continua o movimento
        # se colidiu com a comida
        if self.cabeca == self.comida:
            self.pontuacao += 1
            self._gerar_comida()
        # se não tá colidindo com nada
        else:
            self.cobrinha.pop() #apaga o rabo da cobrinha conforme ela for andando
            #print(self.cobrinha.pop()) #apaga o rabo da cobrinha conforme ela for andando
        # 5. atualiza tela e o clock
        self.atualiza_tela()
        self.fps.tick(FPS)
        # 6. retorna game over e a pontuação
        return game_over, self.pontuacao
    
    def _is_collision(self):
        # colide com limite da tela
        if self.cabeca.x > self.largura - TAMANHO_BLOCO or self.cabeca.x < 0 or self.cabeca.y > self.altura - TAMANHO_BLOCO or self.cabeca.y < 0:
            return True
        # colide com o próprio corpo
        if self.cabeca in self.cobrinha[1:]:
            return True
        
        return False
        
    def atualiza_tela(self):
        self.tela.fill(PRETO)
        
        for pt in self.cobrinha: # desenha todos os pontos (x,y) dentro da lista de pontos que é a cobrinha
            pygame.draw.rect(self.tela, AZUL1, pygame.Rect(pt.x, pt.y, TAMANHO_BLOCO, TAMANHO_BLOCO)) # desenha os pontos da cobrinha (lista) na tela
            pygame.draw.rect(self.tela, AZUL2, pygame.Rect(pt.x+4, pt.y+4, 12, 12)) # desenha pontos um pouco maiores para fazer de borda
            
        pygame.draw.rect(self.tela, VERMELHO, pygame.Rect(self.comida.x, self.comida.y, TAMANHO_BLOCO, TAMANHO_BLOCO)) # desenha a comida
        
        text = fonte.render("Pontos: " + str(self.pontuacao), True, BRANCO)
        self.tela.blit(text, [0, 0])
        pygame.display.flip()
        
    def _move(self, direcao):
        x = self.cabeca.x
        y = self.cabeca.y
        if direcao == Direcao.DIREITA: # se ta movendo para direita
            x += TAMANHO_BLOCO # aumenta o valor da posição x por um bloco
        elif direcao == Direcao.ESQUERDA: # se a movendo para esquerda
            x -= TAMANHO_BLOCO # diminui o valor da posição x por um bloco
        elif direcao == Direcao.BAIXO: # se tá movendo para baixo
            y += TAMANHO_BLOCO # aumenta o valor da posição y por um bloco
        elif direcao == Direcao.CIMA: # se tá movendo par cima
            y -= TAMANHO_BLOCO # diminui o valor da posição y por um bloco
            
        self.cabeca = Ponto(x, y)
            

if __name__ == '__main__':
    jogo = JogoDaCobrinha()
    
    # loop do jogo
    while True:
        game_over, score = jogo.play_step()
        
        if game_over == True:
            break
        
    print('Pontuação Final:', score)
        
        
    pygame.quit()