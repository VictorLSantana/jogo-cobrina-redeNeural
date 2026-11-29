
import pygame
import random

# Configurações inicias
pygame.init() # iniciar jogo
pygame.display.set_caption("Jogo da Cobrinha") # titulo do jogo
largura, altura = 1200, 800 # largura e altura da tela
tela  = pygame.display.set_mode((largura, altura)) # configurando altura e largura
relogio = pygame.time.Clock()



# Cores
preto = (0, 0, 0)
branco = (255, 255, 255)
vermelho = (255, 0, 0)
verde = (0, 255, 0)
azul = (0, 0, 255)

# Parametros da cobrinha
tamanho_quadrado = 20
fps = 15

def gerar_comida():
    comida_x = round(random.randint(0, largura-tamanho_quadrado)/float(tamanho_quadrado)) * float(tamanho_quadrado)
    comida_y = round(random.randint(0, altura-tamanho_quadrado)/float(tamanho_quadrado)) * float(tamanho_quadrado)
    return comida_x, comida_y

def desenhar_comida(comida_x, comida_y):
    pygame.draw.rect(tela, verde, [comida_x, comida_y, tamanho_quadrado, tamanho_quadrado])


def desenhar_cobra(pixels):
    for pixel in pixels:
        pygame.draw.rect(tela, branco, [pixel[0], pixel[1], tamanho_quadrado, tamanho_quadrado])
        
def desenhar_pontuacao(pontuacao):
    fonte = pygame.font.SysFont("Helvetica", 35)
    texto = fonte.render(f"Pontos: {pontuacao}", True, vermelho)
    tela.blit(texto, [1,1])
    
    
def selecionar_velocidade(tecla):
    # Para baixo
    if tecla == pygame.K_DOWN:
        velocidade_x = 0  
        velocidade_y = tamanho_quadrado
    
    # Para cima
    if tecla == pygame.K_UP:
        velocidade_x = 0  
        velocidade_y = -tamanho_quadrado
    
    # Para direita
    if tecla == pygame.K_RIGHT:
        velocidade_x = tamanho_quadrado  
        velocidade_y = 0
    
    # Para cima
    if tecla == pygame.K_LEFT:
        velocidade_x = -tamanho_quadrado  
        velocidade_y = 0
    
    
    return velocidade_x, velocidade_y

def rodar_jogo():
    fim_jogo = False
    
    x = largura/2
    y = altura/2
    
    velocidade_x = 0
    velocidade_y = 0
    
    tamanho_cobra = 1
    pixels = []
    
    comida_x, comida_y = gerar_comida()
    
    
    while not fim_jogo: # loop infinito
        tela.fill(preto)
        
        for evento in pygame.event.get(): # pegando os eventos
            if evento.type == pygame.QUIT:
                fim_jogo = True
            elif evento.type == pygame.KEYDOWN:
                velocidade_x, velocidade_y = selecionar_velocidade(evento.key)
                
        desenhar_comida(comida_x, comida_y) # desenhando a comida
        
        # Condição de bater na borda
        if (x >= largura or x < 0) or (y >= altura or y < 0):
            fim_jogo = True
        
        # atualiza a posição da cobra
        x += velocidade_x
        y += velocidade_y
        
        # Desenhar cobra
        pixels.append([x, y])
        if len(pixels) > tamanho_cobra:
            del pixels[0]
        
        # se a cobrinha bateu no corpo (desconsiderando a cabeça da cobrinha)
        for pixel in pixels[:-1]:
            if pixel == [x, y]:
                fim_jogo = True
                
        desenhar_cobra(pixels)
        desenhar_pontuacao(tamanho_cobra-1)
                
        pygame.display.update()
        
        # criar uma nova comida
        if x == comida_x and y == comida_y:
            tamanho_cobra += 1
            comida_x, comida_y = gerar_comida()
        
        relogio.tick(fps)
        
        
rodar_jogo()