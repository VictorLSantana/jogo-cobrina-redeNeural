
import torch
import random
import os
import numpy as np
import pandas as pd
from collections import deque
from jogo_agente import JogoDaCobrinhaIA, Direcao, Ponto, TAMANHO_BLOCO
from modelo import Linear_QNet, QTrainer
from plot import plot


MAX_MEMORIA    = 100_000
TAMANHO_BATCH  = 1_000
LR             = 0.001

caminho_modelo = "modelo/modelo.pth"
caminho_versao_modelo = "modelo/versao_modelo.csv"
class Agent:
    def __init__(self):
        if os.path.exists(caminho_versao_modelo):
            # se modelo já foi treinado anteriormente não precisa treinar do 0
            self.n_jogos = pd.read_csv(caminho_versao_modelo, index_col=0, sep=",")["n_jogos"][0]
        else:
            self.n_jogos   = 0 # caso contrário, o treinamento será iniciado do jogo 0
        self.epsilon   = 0 # aleatoriedade
        self.gamma     = 0.97 # disconto
        self.memoria   = deque(maxlen=MAX_MEMORIA) # remove elementos do comeco da lista
        self.modelo    = Linear_QNet(11, 256, 3) # entrada da rede neural
        if os.path.exists(caminho_modelo): # se modelo já foi treinado anteriormente não precisa treinar do 0
            pesos = torch.load(caminho_modelo, weights_only=True)
            self.modelo.load_state_dict(pesos)
        self.trainador = QTrainer(self.modelo, lr=LR, gamma=self.gamma)
     
    def estado(self, jogo):
        cabeca  = jogo.cobrinha[0]
        ponto_e = Ponto(cabeca.x - TAMANHO_BLOCO, cabeca.y)
        ponto_d = Ponto(cabeca.x + TAMANHO_BLOCO, cabeca.y)
        ponto_c = Ponto(cabeca.x, cabeca.y - TAMANHO_BLOCO)
        ponto_b = Ponto(cabeca.x, cabeca.y + TAMANHO_BLOCO)
        
        dir_e   = jogo.direcao == Direcao.ESQUERDA
        dir_d   = jogo.direcao == Direcao.DIREITA
        dir_c   = jogo.direcao == Direcao.CIMA
        dir_b   = jogo.direcao == Direcao.BAIXO
        
        estado = [
            # perigo a frente
            (dir_e and jogo.is_collision(ponto_e)) or
            (dir_d and jogo.is_collision(ponto_d)) or
            (dir_c and jogo.is_collision(ponto_c)) or
            (dir_b and jogo.is_collision(ponto_b)),
            
            # perigo a direita
            (dir_c and jogo.is_collision(ponto_d)) or
            (dir_b and jogo.is_collision(ponto_e)) or
            (dir_e and jogo.is_collision(ponto_c)) or
            (dir_d and jogo.is_collision(ponto_b)),
            
            # perigo a esquerda
            (dir_b and jogo.is_collision(ponto_d)) or
            (dir_c and jogo.is_collision(ponto_e)) or
            (dir_d and jogo.is_collision(ponto_c)) or
            (dir_e and jogo.is_collision(ponto_b)),
            
            # direção do movimento
            dir_e,
            dir_d,
            dir_c,
            dir_b,
            
            # posição da comida
            jogo.comida.x < jogo.cabeca.x,  # comida a esquerda
            jogo.comida.x > jogo.cabeca.x,  # comida a direita
            jogo.comida.y < jogo.cabeca.y,  # comida a cima
            jogo.comida.y > jogo.cabeca.y,  # comida a baixo
        ]
            
        return np.array(estado, dtype=int) # converte t ou f para 1 ou 0
        
    def lembranca(self, estado, acao, recompensa, prox_estado, completo):
        self.memoria.append((estado, acao, recompensa, prox_estado, completo)) # remove a lembrança mais antiga se ultrapassar a memoria
    
    def treinando_memoria_longa(self):
        if len(self.memoria) > TAMANHO_BATCH:
            mini_amostra = random.sample(self.memoria, TAMANHO_BATCH) # lista de tuplas 
        else:
            mini_amostra = self.memoria
        estado, acao, recompensa, prox_estado, completo = zip(*mini_amostra)
        self.trainador.passo_treino(estado, acao, recompensa, prox_estado, completo)
    
    def treinando_memoria_curta(self, estado, acao, recompensa, prox_estado, completo):
        self.trainador.passo_treino(estado, acao, recompensa, prox_estado, completo)
    
    def acao(self,estado):
        # movimentos aleatórios tradeoff exploration / exploitation
        self.epsilon = 80 - self.n_jogos # tirar hard coded
        movimento_final = [0,0,0]
        if random.randint(0, 200) < self.epsilon:
            movimento = random.randint(0, 2)
            movimento_final[movimento] = 1
        else:
            state0 = torch.tensor(estado, dtype=torch.float)
            previsao = self.modelo(state0)
            movimento = torch.argmax(previsao).item()
            movimento_final[movimento] = 1
            
        return movimento_final
        
def treino():
    plot_pontuacao = []
    plot_media_pontuacao = []
    pontuacao_total = 0
    record = 0 
    agente = Agent()
    jogo = JogoDaCobrinhaIA()
    if os.path.exists(caminho_versao_modelo):
        # se modelo já foi treinado anteriormente não precisa treinar do 0
        record = pd.read_csv(caminho_versao_modelo, index_col=0, sep=",")["record"][0]
    while True:
        # pega o estado antigo
        estado_antigo = agente.estado(jogo)

        # pega o movimento
        movimento_final = agente.acao(estado_antigo)
        
        # faz o movimento e pega um novo estado
        recompensa, done, pontuacao = jogo.play_step(movimento_final)
        estado_novo = agente.estado(jogo)
        
        # trina memória curta
        agente.treinando_memoria_curta(estado_antigo, movimento_final, recompensa, estado_novo, done)
        
        # lembranca
        agente.lembranca(estado_antigo, movimento_final, recompensa, estado_novo, done)
        
        if done:
            # treina memoria longa, plota o resultado
            jogo.resetar()
            agente.n_jogos += 1
            agente.treinando_memoria_longa()
            
            if pontuacao > record: # só salva o modelo novo se bater o record anterior
                record = pontuacao
                agente.modelo.save(n_jogos=agente.n_jogos, record=record )
                
            print("Jogo", agente.n_jogos, "Pontuação", pontuacao, "Record", record)
            
            plot_pontuacao.append(pontuacao)
            pontuacao_total += pontuacao
            media_pontuacao = pontuacao_total / len(plot_pontuacao)
            plot_media_pontuacao.append(media_pontuacao)
            plot(plot_pontuacao, plot_media_pontuacao)
            
        
if __name__ == "__main__":
    treino()