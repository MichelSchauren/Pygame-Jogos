import pygame as pg
import string
import os

# Display
LARGURA = 800
ALTURA = 600
TITULO = 'ALFABETO'
FONTE = 'arial'
FUNDO = (160, 160, 235)

# Cores
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
CINZA = (100, 100, 100)
VERMELHO = (240, 10, 10)
VERMELHO_CLARO = (240, 150, 150)
VERDE = (10, 240, 10)
VERDE_CLARO = (150, 240, 150)
AZUL = (10, 10, 240)
AZUL_CLARO = (150, 150, 240)
AMARELO = (240, 240, 10)
LARANJA = (240, 120, 0)
ROXO = (240, 10, 240)

# Objetos
POS_VIDAS = (LARGURA-50, ALTURA-50)

# arquivos
DIRETORIO_LOCAL = os.path.dirname(__file__)
DIRETORIO_AUDIOS = os.path.join(DIRETORIO_LOCAL, 'audios')
DIRETORIO_IMAGENS = os.path.join(DIRETORIO_LOCAL, 'imagens')

ALFABETO = string.ascii_uppercase
# Audios
AUDIO_ACERTOU = os.path.join(DIRETORIO_AUDIOS, 'acertou.mp3')
AUDIO_ERROU = os.path.join(DIRETORIO_AUDIOS, 'errou.mp3')
AUDIO_COMPLETOU_FASE = os.path.join(DIRETORIO_AUDIOS, 'completou_fase.mp3')
# Imagens
IMAGEM_ABC = os.path.join(DIRETORIO_IMAGENS, 'ABC.png')
IMAGEM_DUOLINGO = os.path.join(DIRETORIO_IMAGENS, 'duolingo.png')
IMAGEM_SOM = os.path.join(DIRETORIO_IMAGENS, 'botao_som.png')
IMAGEM_VOLTAR = os.path.join(DIRETORIO_IMAGENS, 'botao_voltar.png')
IMAGEM_VIDA = os.path.join(DIRETORIO_IMAGENS, 'Vida.png')