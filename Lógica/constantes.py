import pygame as pg

import os

VERSAO = '1.0.0.0'

# Cores
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
CINZA = (100, 100, 100)
FUNDO = (20, 20, 30)
VERMELHO = (255, 0, 0)
VERDE = (0, 255, 0)
AZUL = (0, 0, 255)

COR_PRINCIPAL = (0, 178, 235)
COR_SECUNDARIA = (0, 48, 89)

COR_FIO_L = (210, 210, 20)
COR_FIO_D = (60, 60, 0)

# Diretórios
DIR = os.path.dirname(__file__)
DIR_ARQUIVOS = os.path.join(DIR, 'arquivos')
DIR_SPRITES = os.path.join(DIR, 'sprites')

# Registros
SECOES_PORTAS = os.path.join(DIR_ARQUIVOS, 'secoes.json')

# Imagens
BANNER = os.path.join(DIR_SPRITES, 'banner.png')
INTERRUPTOR_L = os.path.join(DIR_SPRITES, 'interruptor_ligado.png')
INTERRUPTOR_D = os.path.join(DIR_SPRITES, 'interruptor_desligado.png')
LAMPADA_L = os.path.join(DIR_SPRITES, 'lampada_ligada.png')
LAMPADA_D = os.path.join(DIR_SPRITES, 'lampada_desligada.png')
FIO = os.path.join(DIR_SPRITES, 'fio.png')
MENU = os.path.join(DIR_SPRITES, 'menu.png')
SALVAR = os.path.join(DIR_SPRITES, 'salvar.png')
CLICK = os.path.join(DIR_SPRITES, 'click.png')
APAGAR = os.path.join(DIR_SPRITES, 'apagar.png')
REINICIAR = os.path.join(DIR_SPRITES, 'reiniciar.png')