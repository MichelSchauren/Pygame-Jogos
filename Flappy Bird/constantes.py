import pygame as pg
import os

# Display
ESCALA = 1.2
LARGURA = 320
ALTURA = 512
TITULO = 'Flappy Bird'
FONTE = 'comicsansms'
FPS = 30

# Bird
VEL_BIRD = 7
TECLAS = [pg.K_UP, pg.K_DOWN]
# Chao
ALTURA_CHAO = 56
# Tubos
MIN_POS_ESPACO = 150
MAX_POS_ESPACO = -216
PROBABILIDADE_RED = 0.5
FREQUENCIA_TUBOS = 80

# Dificuldades
DIFICULDADES = {
    "Mole": {
        'pulo': 40,
        'duracao_paraquedas': 36,
        'tempo_paraquedas': 100,
        'vel_mapa': 5,
        'min_espaco': 110,
        'max_espaco': 150,
        'espaco_red': 76,
        'probabilidade_red': 0.2
    }, "Fácil": {
        'pulo': 46,
        'duracao_paraquedas': 34,
        'tempo_paraquedas': 200,
        'vel_mapa': 5,
        'min_espaco': 102,
        'max_espaco': 132,
        'espaco_red': 74,
        'probabilidade_red': 0.3
    }, "Médio": {
        'pulo': 52,
        'duracao_paraquedas': 32,
        'tempo_paraquedas': 220,
        'vel_mapa': 6,
        'min_espaco': 94,
        'max_espaco': 116,
        'espaco_red': 68,
        'probabilidade_red': 0.4
    }, "Difícil": {
        'pulo': 58,
        'duracao_paraquedas': 30,
        'tempo_paraquedas': 230,
        'vel_mapa': 6,
        'min_espaco': 86,
        'max_espaco': 100,
        'espaco_red': 62,
        'probabilidade_red': 0.5
    }, "Brutal": {
        'pulo': 64,
        'duracao_paraquedas': 28,
        'tempo_paraquedas': 240,
        'vel_mapa': 7,
        'min_espaco': 74,
        'max_espaco': 96,
        'espaco_red': 56,
        'probabilidade_red': 0.6
    }
}

# Cores
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
VERDE = (10, 190, 10)
VERMELHO = (240, 20, 20)
AZUL = (60, 60, 240)
AMARELO = (240, 240, 20)
CIANO = (20, 240, 240)
ROXO = (240, 20, 240)
# Cores tema
COR1 = (153, 152, 78)
COR2 = (180, 171, 84)
COR3 = (40, 35, 5)

# DIRETÓRIOS
DIR_LOCAL = os.path.dirname(__file__)
DIR_ARQUIVOS = os.path.join(DIR_LOCAL, 'arquivos')
DIR_CAMPEOES = os.path.join(DIR_ARQUIVOS, 'Campeoes')
DIR_CHECKPOINTS = os.path.join(DIR_ARQUIVOS, 'Checkpoints')
DIR_CONFIG = os.path.join(DIR_ARQUIVOS, 'configs')
DIR_SPRITES = os.path.join(DIR_LOCAL, 'sprites')
DIR_AUDIOS = os.path.join(DIR_LOCAL, 'audios')

# Arquivos
CONFIGURACOES = os.path.join(DIR_ARQUIVOS, 'configuracoes.json')
REGISTROS_BIRD = os.path.join(DIR_ARQUIVOS, 'registros_birds.json')
REGISTROS_CHECK = os.path.join(DIR_ARQUIVOS, 'registros_checkpoints.json')

# Audios
SOM_PULO = os.path.join(DIR_AUDIOS, 'wing.wav')
SOM_PONTO = os.path.join(DIR_AUDIOS, 'point.wav')
SOM_BATIDA = os.path.join(DIR_AUDIOS, 'hit.wav')
SOM_MORTE = os.path.join(DIR_AUDIOS, 'die.wav')
SOM_PARAQUEDAS = os.path.join(DIR_AUDIOS, 'swoosh.wav')

# Imagens
FUNDO_DIA = os.path.join(DIR_SPRITES, 'bg-dia.png')
FUNDO_NOITE = os.path.join(DIR_SPRITES, 'bg-noite.png')
IMAGEM_CHAO = os.path.join(DIR_SPRITES, 'base.png')
TUBO_VERDE = os.path.join(DIR_SPRITES, 'pipe-green.png')
TUBO_VERMELHO = os.path.join(DIR_SPRITES, 'pipe-red.png')
GAMEOVER = os.path.join(DIR_SPRITES, 'gameover.png')
MENSAGEM = os.path.join(DIR_SPRITES, 'message.png')
BOTOES = os.path.join(DIR_SPRITES, 'botoes.png')
BANDEIRA = os.path.join(DIR_SPRITES, 'bandeira.png')
LIXEIRA = os.path.join(DIR_SPRITES, 'lixeira.png')

IMAGENS_BIRD = {
    'blue': [
    os.path.join(DIR_SPRITES, 'bluebird-downflap.png'),
    os.path.join(DIR_SPRITES, 'bluebird-midflap.png'),
    os.path.join(DIR_SPRITES, 'bluebird-upflap.png'),
    os.path.join(DIR_SPRITES, 'bluebird-paraquedas.png')
],    'red': [
    os.path.join(DIR_SPRITES, 'redbird-downflap.png'),
    os.path.join(DIR_SPRITES, 'redbird-midflap.png'),
    os.path.join(DIR_SPRITES, 'redbird-upflap.png'),
    os.path.join(DIR_SPRITES, 'redbird-paraquedas.png')
],    'yellow': [
    os.path.join(DIR_SPRITES, 'yellowbird-downflap.png'),
    os.path.join(DIR_SPRITES, 'yellowbird-midflap.png'),
    os.path.join(DIR_SPRITES, 'yellowbird-upflap.png'),
    os.path.join(DIR_SPRITES, 'yellowbird-paraquedas.png')
]
}