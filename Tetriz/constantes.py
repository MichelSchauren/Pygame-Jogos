import pygame as pg

# Display
LARGURA = 620
ALTURA = 680
FUNDO = (30, 30, 30)
TITULO = 'TETRIZ'
FONTE = 'gabriela'
FPS = 5

# Cores
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
VERMELHO = (230, 20, 20)
VERDE = (20, 230, 20)
AZUL = (20, 20, 230)
AMARELO = (230, 230, 0)
LARANJA = (230, 115, 0)
ROXO = (230, 20, 230)

# Malha quadriculada
LARGURA_MALHA = 440

# Peças
# PECAS = [['OO', 'OO'], ['OX', 'OO'], ['XO', 'OO'], ['OO', 'XO'], ['OO', 'OX'], ['XOX', 'XOX', 'XOX']]
PECAS = [[['11', '11']],
          [['10', '11'], ['01', '11'], ['11', '01'], ['11', '10']],
          [['010', '010', '010'], ['000', '111', '000']],
          [['100', '110', '010'], ['000', '011', '110']],
          [['001', '011', '010'], ['000', '110', '011']],
          [['100', '110', '100'], ['000', '010', '111'], ['001', '011', '001'], ['111', '010', '000']]
        ]

# Coisas que talvez eu precise
'''
# Malha quadriculada
        for linha in range(const.LARGURA_MALHA//40):
            pg.draw.line(self.tela, const.PRETO, (linha*40, 0), (linha*40, const.ALTURA), 2)
        for linha in range(const.ALTURA//40):
            pg.draw.line(self.tela, const.PRETO, (0, linha*40), (const.LARGURA_MALHA, linha*40), 2)
        
'''