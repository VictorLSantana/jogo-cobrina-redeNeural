# Jogo da Cobrinha com Rede Neural

Um jogo da cobrinha feito em Python com `pygame-ce`, no qual uma rede neural aprende a jogar sozinha por **aprendizado por reforço** (Deep Q-Learning).

## Treinamento

![Gráfico do treinamento](codigo/modelo/grafico/grafico_treinamento.png)

O gráfico mostra a pontuação de cada partida (azul) e a média (laranja), **apenas da execução atual**.

## Inspiração

Este projeto foi inspirado na [série de vídeos](https://www.youtube.com/watch?v=PJl4iabBEz0&list=PLqnslRFeH2UrDh7vUmJ60YrmWd64mTTKV) de [Patrick Löber](https://www.linkedin.com/in/patrick-l%C3%B6ber-403022137/), Member of Technical Staff no Google DeepMind.

## Minha melhoria: o treinamento não começa mais do zero

Antes, sempre que o código era interrompido e executado novamente, o modelo começava do zero e todo o aprendizado era perdido.

Agora, **a cada novo recorde** o projeto salva:

- os pesos da rede em `codigo/modelo/modelo.pth`;
- o número de jogos e o recorde em `codigo/modelo/versao_modelo.csv`.

Na execução seguinte, esses dados são carregados automaticamente e a cobrinha parte dos parâmetros do último recorde. Assim, o treinamento se acumula ao longo do tempo. O que foi aprendido depois do último recorde não é salvo.

## A rede neural: `Linear_QNet`

O modelo foi construído com **PyTorch** e tem duas camadas lineares:

```
Estado (11) → Linear → ReLU (256) → Linear → Ações (3)
```

**Entrada (11 valores 0 ou 1):**

- perigo à frente, à direita e à esquerda;
- direção atual do movimento (esquerda, direita, cima, baixo);
- posição da comida em relação à cabeça (esquerda, direita, acima, abaixo).

**Saída (3 valores):** o valor estimado (Q) de seguir reto, virar à direita ou virar à esquerda. A cobrinha escolhe o maior.

### Ativações da rede

![Ativações da rede em duas situações](codigo/modelo/grafico/ativacoes.png)

Ativações calculadas com os pesos salvos do modelo, em duas situações. Cada quadrado da camada oculta é um dos 256 neurônios, e a barra vermelha é a ação escolhida.

- **Caminho livre:** com a comida à direita e a cobrinha indo para a direita, o maior valor é seguir reto.
- **Perigo à frente:** o valor de seguir reto fica negativo e a rede prefere virar à direita.

A imagem é um retrato do modelo em um momento do treinamento e muda conforme ele aprende.

## Como ela aprende

| Evento | Recompensa |
|---|---|
| Comer a comida | +10 |
| Bater na parede, no corpo ou demorar demais | -10 |
| Qualquer outro movimento | 0 |

- **Memória curta:** treino a cada movimento.
- **Memória longa:** ao fim de cada partida, treino com até 1.000 jogadas sorteadas da memória.
- **Exploração:** nos primeiros 80 jogos, parte das jogadas é aleatória, e essa chance diminui a cada partida.
- **Treino:** otimizador Adam (taxa de 0,001), perda MSE e fator de desconto de 0,97.

## Estrutura

```
codigo/
├── main.py          # agente e loop de treinamento
├── modelo.py        # rede Linear_QNet e treinador
├── jogo_agente.py   # jogo controlado pela rede
├── jogo_humano.py   # versão para jogar no teclado
├── plot.py          # gráfico do treinamento
└── modelo/          # pesos, progresso e gráfico salvos
```
