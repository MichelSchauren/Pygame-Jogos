import os
import neat

# Display
LARGURA = 1200
ALTURA = 600
TITULO = 'Dino 3'
FONTE = 'gabriela'
FPS = 80

# Cores
FUNDO_DIA = (250, 250, 250)
FUNDO_NOITE = (25, 25, 30)
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
VERMELHO = (200, 10, 10)
VERDE = (10, 200, 10)
AZUL = (60, 80, 250)
AMARELO = (240, 240, 0)
LARANJA = (255, 150, 0)
ROXO = (180, 0, 180)
ROSA = (240, 40, 240)

# Diretorios
DIRETORIO_LOCAL = os.path.dirname(__file__)
DIRETORIO_IMAGENS = os.path.join(DIRETORIO_LOCAL, 'Imagens')
DIRETORIO_AUDIOS = os.path.join(DIRETORIO_LOCAL, 'Audios')

# Audios
AUDIO_PULO = os.path.join(DIRETORIO_AUDIOS, 'jump_sound.wav')
AUDIO_MORTE = os.path.join(DIRETORIO_AUDIOS, 'death_sound.wav')
AUDIO_PONTO = os.path.join(DIRETORIO_AUDIOS, 'score_sound.wav')

# SpriteSheet
SPRITESHEET = os.path.join(DIRETORIO_IMAGENS, 'spritesheet.png')

# Dino
PULO = 4
GRAVIDADE = 4

ALTURA_CHAO = 550
ALTURA_LIMITE = ALTURA_CHAO - 116
QUANT_CHOES = 4

VEL_MAX = 20
VEL_INICIAL = 5
ACELERACAO = 0.0005

# Obstaculos
CACTOS = ['t', 'Tt', 'tt', 'T', 'ttt', 'tTt', 'W', 'tTT', 'TtT', 'TTT', 'tW', 'Wt']
DISTANCIA_MIN = 300
DISTANCIA_MAX = 480
PORCENTAGEM_VOADOR = 30
PONTUACAO_VOADOR = 5
PORCENTAGEM_NUVEM = 1

# Configurações da IA
CAMINHO_CONFIG = os.path.join(DIRETORIO_LOCAL, 'config.txt')
CONFIG = neat.config.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        CAMINHO_CONFIG
    )
# Inteligencia artificial
PLAYER_JOGANDO = True
IA_JOGANDO = True
QUANT_BOTS = 1
# Treino
MOSTRAR_TREINO = True
MAX_GERACOES = 100
PONTUACAO_MAX = 200
SALVAR_CAMPEAO = False
CAMINHO_CAMPEAO = os.path.join(DIRETORIO_LOCAL, "campeao.pkl")
USAR_CHECKPOINT = True
SALVAR_CHECKPOINT = True

'''

'''