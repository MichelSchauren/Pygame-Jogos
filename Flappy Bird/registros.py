import pygame as pg
from pygame.locals import *

import constantes as cst
import spr
from tela import *

import os
import sys

caminho = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(caminho)
from _Modulos.PGutilitarios import Caixa_Texto

# Tela para escolher os birds
class Tela_Birds(Tela):
    def criar_sprites(self):
        super().criar_sprites()
        self.criar_fundo_config()
        self.contorno_birds = pg.Rect(self.fundo_rect.x +10, self.fundo_rect.y +70, self.fundo_rect.width-20, self.fundo_rect.height-176)
        self.botoes = pg.sprite.Group()

        # Registros dos birds
        self.rects_registro = []
        self.caixas_texto = []
        self.lixeiras_rect = []
        for pos, registro in enumerate(self.jogo.registros_birds):
            rect = pg.Rect(self.contorno_birds.x +8, self.contorno_birds.y +8 + 54*pos, self.contorno_birds.width -16, 46)  # Espaço para cada bird
            caixa_texto = Caixa_Texto(rect.x +50, rect.centery - 12, 80, 'arial', 20, registro['nome'], cst.BRANCO, contorno=0, max_len=13)
            lixeira_rect = pg.Rect(rect.right -32 -4, rect.centery -16, 32, 32)

            self.rects_registro.append(rect)
            self.caixas_texto.append(caixa_texto)
            self.lixeiras_rect.append(lixeira_rect)

        # Botões
        self.novo_bird = spr.Botao_Caseiro(self.fundo_rect.x +20, self.fundo_rect.bottom -65, 120, 45, 'Novo Bird', cst.VERDE)
        self.voltar = spr.Botao((self.fundo_rect.right -96, self.fundo_rect.bottom -65), 'exit')

        self.botoes.add(self.voltar)

    def eventos(self):
        for event in self.jogo.eventos:
            self.eventos_padrao(event)

            for pos, caixa_texto in enumerate(self.caixas_texto):
                caixa_texto.eventos(event)
                if event.type == KEYDOWN:
                    self.jogo.registros_birds[pos]['nome'] = caixa_texto.texto

            if event.type == KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.jogo.mudar_tela("menu")

            if event.type == MOUSEBUTTONDOWN:
                pos_mouse = pg.mouse.get_pos()
                if self.novo_bird.rect.collidepoint(pos_mouse): self.novo_bird.pressionar()
                if self.voltar.rect.collidepoint(pos_mouse): self.voltar.pressionar()
                # Registros
                for pos, registro in enumerate(self.jogo.registros_birds):
                    # Excluir Bird
                    if self.lixeiras_rect[pos].collidepoint(pos_mouse) and \
                     self.jogo.mensagens['confirmacao'].rodar('Tem certeza que quer\nexcluir esse Bird?'):
                        self.jogo.registros_birds.pop(pos)
                        self.rects_registro.pop(pos)
                        self.caixas_texto.pop(pos)
                        self.lixeiras_rect.pop(pos)
                        try:
                            registros_campeao = [r for r in self.jogo.registros_birds if r['campeao'] == registro['campeao'] and r['bot']]
                            nome_check = registro['nome'].lower().replace(' ', '_')
                            if len(registros_campeao) == 0 and not registro['arquivo'][2:] in os.listdir(cst.DIR_CHECKPOINTS):
                                os.remove(registro['arquivo'])
                        except:
                            pass
                        break

            if event.type == MOUSEBUTTONUP:
                pos_mouse = pg.mouse.get_pos()
                for botao in self.botoes:
                    if botao.precionado:
                        botao.despressionar()
                # Botão de voltar
                if self.voltar.rect.collidepoint(pos_mouse): 
                    self.jogo.mudar_tela("menu")
                # Botão de criar bird
                if self.novo_bird.rect.collidepoint(pos_mouse):
                    self.jogo.mudar_tela("criar_bird")

    def desenhar(self):
        super().desenhar()

        self.desenhar_fundo_config('Birds')
        pg.draw.rect(self.tela, cst.PRETO, self.contorno_birds, 1, 2)

        for pos, registro in enumerate(self.jogo.registros_birds):
            rect = self.rects_registro[pos]
            caixa_texto = self.caixas_texto[pos]

            pg.draw.rect(self.tela, cst.COR2, rect, 0, 2)
            pg.draw.rect(self.tela, cst.PRETO, rect, 1, 2)
            self.mostrar_imagem(cst.IMAGENS_BIRD[registro['cor']][1], rect.x +25, rect.centery)
            self.mostrar_imagem(cst.LIXEIRA, self.lixeiras_rect[pos].centerx, self.lixeiras_rect[pos].centery)
            self.mostrar_texto('Bot' if registro['bot'] else 'Jogador', cst.BRANCO, rect.right - 90, rect.centery, 20, center=True)
            caixa_texto.desenhar(self.tela)

        self.botoes.draw(self.tela)
        self.novo_bird.desenhar(self.tela)

class Criar_Bird(Tela):
    def criar_sprites(self):
        super().criar_sprites()
        self.criar_fundo_config()
        self.cores = ['yellow', 'blue', 'red']
        self.cor_atual = 0
        self.botoes = pg.sprite.Group()

        # Caixa de texto do Nome
        self.nome_texto = Caixa_Texto(self.fundo_rect.x +140, self.fundo_rect.y +212, self.fundo_rect.width-40, 'arial', 20, 'Meu Bird', cst.BRANCO, contorno=0)

        # Definir Teclas de controle do Bird
        self.tecla_pular = {
            'texto': 'Pular: ',
            'rect': pg.Rect(self.fundo_rect.x +154, self.fundo_rect.y +308, 10*10 + 8, 24),
            'codigo': K_UP,
            'selecionado': False
        }
        self.tecla_paraquedas = {
            'texto': 'Paraquedas: ',
            'rect': pg.Rect(self.fundo_rect.x +204, self.fundo_rect.y +344, 10*10 + 8, 24),
            'codigo': K_DOWN,
            'selecionado': False
        }

        # Carregar campeões
        self.campeoes = ['Sem Rede Neural']
        self.campeao_atual = 0
        for arquivo in os.listdir(cst.DIR_CAMPEOES):
            arquivo = arquivo[2:-4].upper()
            self.campeoes.append(arquivo)

        # Botoes
        self.seta_esquerda = spr.Botao((self.fundo_rect.centerx -94, 150), 'seta')
        self.seta_direita = spr.Botao((self.fundo_rect.centerx +50, 150), 'seta', True)
        self.setaC_esquerda = spr.Botao((self.fundo_rect.centerx -144, self.fundo_rect.centery + 140), 'seta')
        self.setaC_direita = spr.Botao((self.fundo_rect.centerx +100, self.fundo_rect.centery + 140), 'seta', True)
        self.cancelar = spr.Botao_Caseiro(self.fundo_rect.x +20, self.fundo_rect.bottom -64, 120, 44, 'Cancelar', cst.VERMELHO, cst.BRANCO)
        self.criar = spr.Botao_Caseiro(self.fundo_rect.right -140, self.fundo_rect.bottom -62, 120, 44, 'Criar', cst.VERDE, cst.BRANCO)

        self.botoes.add(self.seta_esquerda, self.seta_direita, self.setaC_esquerda, self.setaC_direita)
        self.botoes_caseiro = [self.cancelar, self.criar]

    def eventos(self):
        for event in self.jogo.eventos:
            self.eventos_padrao(event)

            self.nome_texto.eventos(event)

            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    self.jogo.mudar_tela("birds")

                # Definir tecla
                if self.tecla_pular['selecionado']:
                    self.tecla_pular['codigo'] = event.key
                    self.tecla_pular['rect'].width = 10*len(str(event.key))+8
                if self.tecla_paraquedas['selecionado']:
                    self.tecla_paraquedas['codigo'] = event.key
                    self.tecla_paraquedas['rect'].width = 10*len(str(event.key))+8

            if event.type == MOUSEBUTTONDOWN:
                pos_mouse = pg.mouse.get_pos()
                for botao in self.botoes.sprites()+self.botoes_caseiro:
                    if botao.rect.collidepoint(pos_mouse):
                        botao.pressionar()

                # Selecionar tecla
                if self.tecla_pular['rect'].collidepoint(pos_mouse):
                    self.tecla_pular['selecionado'] = True
                    self.tecla_paraquedas['selecionado'] = False
                elif self.tecla_paraquedas['rect'].collidepoint(pos_mouse):
                    self.tecla_pular['selecionado'] = False
                    self.tecla_paraquedas['selecionado'] = True
                else:
                    self.tecla_pular['selecionado'] = False
                    self.tecla_paraquedas['selecionado'] = False

            if event.type == MOUSEBUTTONUP:
                pos_mouse = pg.mouse.get_pos()
                for botao in self.botoes.sprites()+self.botoes_caseiro:
                    if botao.precionado:
                        botao.despressionar()
                        # Setas
                        if botao is self.seta_esquerda:
                            self.cor_atual -= 1
                            if self.cor_atual < 0: self.cor_atual = len(self.cores)-1
                        if botao is self.seta_direita:
                            self.cor_atual += 1
                            if self.cor_atual > len(self.cores)-1: self.cor_atual = 0
                        if botao is self.setaC_esquerda:
                            self.campeao_atual -= 1
                            if self.campeao_atual < 0: self.campeao_atual = len(self.campeoes)-1
                        if botao is self.setaC_direita:
                            self.campeao_atual += 1
                            if self.campeao_atual > len(self.campeoes)-1: self.campeao_atual = 0
                        
                        if self.cancelar is botao:
                            self.jogo.mudar_tela("birds")
                        if self.criar is botao:
                            if self.nome_texto.texto not in [r['nome'] for r in self.jogo.registros_birds]:
                                arquivo = os.listdir(cst.DIR_CAMPEOES)[self.campeao_atual-1] if self.campeao_atual != 0 else ''
                                self.jogo.registros_birds.append({
                                    'nome': self.nome_texto.texto,
                                    'cor': self.cores[self.cor_atual],
                                    'teclas': [self.tecla_pular['codigo'], self.tecla_paraquedas['codigo']],
                                    "campeao": arquivo,
                                    'bot': True if self.campeao_atual != 0 else False
                                })
                                self.jogo.mudar_tela("birds")
                            else:
                                self.jogo.mensagens['alerta'].rodar('Esse nome já existe!\n Por favor, coloque outro nome.')
                
    def desenhar(self):
        super().desenhar()

        self.desenhar_fundo_config("Novo Bird")
        self.mostrar_imagem(cst.IMAGENS_BIRD[self.cores[self.cor_atual]][1], self.fundo_rect.centerx, self.fundo_rect.y +150, 1.8)

        self.botoes.draw(self.tela)
        for botao in self.botoes_caseiro:
            botao.desenhar(self.tela)

        self.mostrar_texto('Nome: ', cst.AMARELO, self.fundo_rect.x +60, self.fundo_rect.y +210, 20, bold=True)
        self.nome_texto.desenhar(self.tela)

        self.mostrar_texto('Teclas de movimentação:', cst.AMARELO, self.fundo_rect.x +60, self.fundo_rect.y +270, 20)
        
        self.mostrar_texto(self.tecla_pular['texto'], cst.BRANCO, self.fundo_rect.x +100, self.fundo_rect.y +310, 18, bold=True)
        self.mostrar_texto(str(self.tecla_pular['codigo']), cst.AZUL if self.tecla_pular['selecionado'] else cst.BRANCO, self.tecla_pular['rect'].centerx, self.tecla_pular['rect'].centery, 16, fonte='consolas', center=True)
        pg.draw.rect(self.tela, cst.AZUL if self.tecla_pular['selecionado'] else cst.BRANCO, self.tecla_pular['rect'], 1, 2)

        self.mostrar_texto(self.tecla_paraquedas['texto'], cst.BRANCO, self.fundo_rect.x +100, self.fundo_rect.y +346, 18, bold=True)
        self.mostrar_texto(str(self.tecla_paraquedas['codigo']), cst.AZUL if self.tecla_paraquedas['selecionado'] else cst.BRANCO, self.tecla_paraquedas['rect'].centerx, self.tecla_paraquedas['rect'].centery, 16, fonte='consolas', center=True)
        pg.draw.rect(self.tela, cst.AZUL if self.tecla_paraquedas['selecionado'] else cst.BRANCO, self.tecla_paraquedas['rect'], 1, 2)

        self.mostrar_texto('Rede Neural do Bot:', cst.AMARELO, self.fundo_rect.x +60, self.fundo_rect.centery + 98, 20)
        self.mostrar_texto(self.campeoes[self.campeao_atual], cst.BRANCO, self.fundo_rect.centerx, self.fundo_rect.centery + 160, 20, bold=True, center=True)

# Tela para selecionar os chekpoints
class Tela_Chekpoints(Tela):
    def criar_sprites(self):
        super().criar_sprites()
        self.criar_fundo_config()
        self.contorno_check = pg.Rect(self.fundo_rect.x +10, self.fundo_rect.y +70, self.fundo_rect.width -20, self.fundo_rect.height -176)
        self.botoes = pg.sprite.Group()

        # Registros dos checkpoints
        self.rects_registro = []
        self.caixas_texto = []
        self.marcadores = []
        self.lixeiras_rect = []
        for pos, registro in enumerate(self.jogo.registros_checks):
            rect = pg.Rect(self.contorno_check.x +8, self.contorno_check.y +8 +118*pos, self.contorno_check.width -16, 110)
            caixas_texto = {
                'nome': Caixa_Texto(rect.x +40, rect.top +12, 80, 'arial', 20, registro['nome'], cst.BRANCO, contorno=0, max_len=16),
                'max_geracoes': Caixa_Texto(rect.centerx +86, rect.top +60, 50, 'consolas', 14, str(registro['max_geracoes']), cst.VERMELHO, contorno=0, max_len=4),
                'intervalo_salvamento': Caixa_Texto(rect.centerx +100, rect.top +84, 50, 'consolas', 14, str(registro['intervalo_salvamento']), cst.VERMELHO, contorno=0, max_len=4)
            }
            marcador = spr.Marcador((rect.right -100, rect.top +4), registro['ativo'])
            lixeira_rect = pg.Rect(rect.right -32 -8, rect.top +8, 32, 32)

            self.rects_registro.append(rect)
            self.caixas_texto.append(caixas_texto)
            self.marcadores.append(marcador)
            self.lixeiras_rect.append(lixeira_rect)

        # Botões
        self.novo_check = spr.Botao_Caseiro(self.fundo_rect.x +20, self.fundo_rect.bottom -65, 150, 45, 'Novo Checkpoint', cst.VERDE)
        self.voltar = spr.Botao((self.fundo_rect.right -96, self.fundo_rect.bottom -65), 'exit')

        self.botoes.add(self.voltar)

    def eventos(self):
        for event in self.jogo.eventos:
            self.eventos_padrao(event)

            for pos, caixas_texto in enumerate(self.caixas_texto):
                for key, caixa_texto in caixas_texto.items():
                    caixa_texto.eventos(event)
                    if event.type == KEYDOWN and caixa_texto.selecionado:
                        if type(self.jogo.registros_checks[pos][key]) is str:
                            self.jogo.registros_checks[pos][key] = caixa_texto.texto
                        else:
                            self.jogo.registros_checks[pos][key] = int(caixa_texto.texto) if caixa_texto.texto != "" else 0

            if event.type == KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.jogo.mudar_tela("menu")

            if event.type == MOUSEBUTTONDOWN:
                pos_mouse = pg.mouse.get_pos()
                if self.novo_check.rect.collidepoint(pos_mouse): self.novo_check.pressionar()
                for botao in self.botoes.sprites():
                    if botao.rect.collidepoint(pos_mouse): 
                        botao.pressionar()
                # Marcadores
                for pos, registro in enumerate(self.jogo.registros_checks):
                    # Excluir checkpoints
                    if self.lixeiras_rect[pos].collidepoint(pos_mouse) and \
                     len(self.jogo.registros_checks) > 1 and \
                      self.jogo.mensagens['confirmacao'].rodar('Tem certeza que quer\nexcluir esse Checkpoint?'):
                        self.jogo.registros_checks.pop(pos)
                        self.rects_registro.pop(pos)
                        self.caixas_texto.pop(pos)
                        self.marcadores.pop(pos)
                        self.lixeiras_rect.pop(pos)

                        try:
                            os.remove(registro['check'])
                            os.remove(registro['config'])
                            excluir = True
                            for registro_bird in self.jogo.registros_birds:
                                if registro_bird['arquivo'] == registro['campeao']:
                                    excluir = False
                                    break
                            if excluir: os.remove(registro['campeao'])
                        except:
                            print(f'Não foi possível remover o arquivo {registro['check']}')

                        if registro['ativo']:
                            self.marcadores[0].pressionar()
                            self.jogo.registros_checks[0]['ativo'] = True
                            self.jogo.check_ativo = self.jogo.registros_checks[0]
                        break

                    if self.marcadores[pos].rect.collidepoint(pos_mouse) and not self.marcadores[pos].certo:
                        for i, marcador in enumerate(self.marcadores):
                            if marcador.certo: marcador.pressionar()
                            self.jogo.registros_checks[i]['ativo'] = False
                        
                        self.marcadores[pos].pressionar()
                        registro['ativo'] = True
                        self.jogo.check_ativo = registro

            if event.type == MOUSEBUTTONUP:
                pos_mouse = pg.mouse.get_pos()
                for botao in self.botoes.sprites() + self.marcadores:
                    if botao.precionado:
                        botao.despressionar()
                # Botão de voltar
                if self.voltar.rect.collidepoint(pos_mouse):
                    self.jogo.mudar_tela("menu")
                # Botão de criar checkpoint
                if self.novo_check.rect.collidepoint(pos_mouse):
                    self.jogo.mudar_tela("criar_checkpoint")

    def desenhar(self):
        super().desenhar()
        self.desenhar_fundo_config('Checkpoints')
        pg.draw.rect(self.tela, cst.PRETO, self.contorno_check, 1, 2)

        # Desenhar checkpoints
        for pos, registro in enumerate(self.jogo.registros_checks):
            rect = self.rects_registro[pos]
            caixas_texto = self.caixas_texto[pos]

            pg.draw.rect(self.tela, (171, 200, 84) if registro['ativo'] else cst.COR2, rect, 0, 2)
            pg.draw.rect(self.tela, cst.PRETO, rect, 1, 2)
            self.mostrar_imagem(cst.BANDEIRA, rect.x +25, rect.top +24, cor_fill=registro['cor'])
            self.mostrar_imagem(cst.LIXEIRA, self.lixeiras_rect[pos].centerx, self.lixeiras_rect[pos].centery)

            self.mostrar_texto('Geração: ', cst.AZUL, rect.x +20, rect.top +56, 14)
            self.mostrar_texto(str(registro['geracao']), cst.VERMELHO, rect.x +80, rect.top +60, 14, fonte='consolas')
            self.mostrar_texto('População: ', cst.AZUL, rect.x +20, rect.top +80, 14)
            self.mostrar_texto(str(registro['populacao']), cst.VERMELHO, rect.x +88, rect.top +84, 14, fonte='consolas')

            self.mostrar_texto('Máx geracões: ', cst.AZUL, rect.centerx -10, rect.top +56, 14)
            caixas_texto['max_geracoes'].desenhar(self.tela)
            self.mostrar_texto('Intervalo salvar: ', cst.AZUL, rect.centerx -10, rect.top +80, 14)
            caixas_texto['intervalo_salvamento'].desenhar(self.tela)

            caixas_texto['nome'].desenhar(self.tela)

        self.botoes.draw(self.tela)
        pg.sprite.Group(self.marcadores).draw(self.tela)
        self.novo_check.desenhar(self.tela)

class Criar_Checkpoint(Tela):
    def criar_sprites(self):
        super().criar_sprites()
        self.criar_fundo_config()
        self.cores = [cst.PRETO, cst.BRANCO, cst.VERMELHO, cst.VERDE, cst.AZUL, cst.AMARELO, cst.CIANO, cst.ROXO]
        self.cor_atual = 0
        self.botoes = pg.sprite.Group()

        # Caixa de texto do Nome
        self.caixas_texto = {
            'nome': Caixa_Texto(self.fundo_rect.x +130, self.fundo_rect.y +215, 160, 'arial', 20, 'Meu Checkpoint', cst.BRANCO, contorno=0, max_len=20),
            'populacao': Caixa_Texto(self.fundo_rect.x +228, self.fundo_rect.centery +5, 90, 'consolas', 18, '15', cst.AZUL, contorno=1),
            'max_fitness': Caixa_Texto(self.fundo_rect.x +204, self.fundo_rect.centery +45, 90, 'consolas', 18, '200', cst.AZUL, contorno=1),
            'max_geracoes': Caixa_Texto(self.fundo_rect.x +220, self.fundo_rect.centery +85, 90, 'consolas', 18, '30', cst.AZUL, contorno=1),
            'intervalo_salvamento': Caixa_Texto(self.fundo_rect.x +250, self.fundo_rect.centery +125, 90, 'consolas', 18, '4', cst.AZUL, contorno=1)
        }

        # Botoes
        self.seta_esquerda = spr.Botao((self.fundo_rect.centerx -94, self.fundo_rect.y +130), 'seta')
        self.seta_direita = spr.Botao((self.fundo_rect.centerx +50, self.fundo_rect.y +130), 'seta', True)
        self.cancelar = spr.Botao_Caseiro(self.fundo_rect.x +20, self.fundo_rect.bottom -64, 120, 44, 'Cancelar', cst.VERMELHO, cst.BRANCO)
        self.criar = spr.Botao_Caseiro(self.fundo_rect.right -140, self.fundo_rect.bottom -64, 120, 44, 'Criar', cst.VERDE, cst.BRANCO)

        self.botoes.add(self.seta_esquerda, self.seta_direita)
        self.botoes_caseiro = [self.cancelar, self.criar]

    def eventos(self):
        for event in self.jogo.eventos:
            self.eventos_padrao(event)
            for caixa in self.caixas_texto.values():
                caixa.eventos(event)

            if event.type == KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.jogo.mudar_tela("checkpoints")

            if event.type == MOUSEBUTTONDOWN:
                pos_mouse = pg.mouse.get_pos()
                for botao in self.botoes.sprites()+self.botoes_caseiro:
                    if botao.rect.collidepoint(pos_mouse):
                        botao.pressionar()

            if event.type == MOUSEBUTTONUP:
                pos_mouse = pg.mouse.get_pos()
                for botao in self.botoes.sprites()+self.botoes_caseiro:
                    if botao.precionado:
                        botao.despressionar()

                        if self.seta_esquerda is botao:
                            self.cor_atual -= 1
                            if self.cor_atual < 0: self.cor_atual = len(self.cores)-1
                        if self.seta_direita is botao:
                            self.cor_atual += 1
                            if self.cor_atual > len(self.cores)-1: self.cor_atual = 0
                        
                        if self.cancelar is botao:
                            self.jogo.mudar_tela("checkpoints")
                        if self.criar is botao:
                            nome = self.caixas_texto['nome'].texto
                            max_fit = int(self.caixas_texto['max_fitness'].texto) if self.caixas_texto['max_fitness'].texto != '' else 0
                            pop = int(self.caixas_texto['populacao'].texto) if self.caixas_texto['populacao'].texto != '' else 0
                            check = self.caixas_texto['nome'].texto.lower().replace(' ', '_') + '.pkl'
                            if nome not in [r['nome'] for r in self.jogo.registros_checks]:
                                self.jogo.registros_checks.append({
                                    "nome": nome,
                                    "cor": self.cores[self.cor_atual],
                                    "check": check,
                                    "campeao": f'C_{check}',
                                    "config": self.criar_config(nome, max_fit, pop),
                                    "ativo": False,
                                    "populacao": pop,
                                    "geracao": 0,
                                    "max_geracoes": int(self.caixas_texto['max_geracoes'].texto) if self.caixas_texto['max_geracoes'].texto != '' else 0,
                                    "intervalo_salvamento": int(self.caixas_texto['intervalo_salvamento'].texto) if self.caixas_texto['intervalo_salvamento'].texto != '' else 0
                                })
                                self.jogo.mudar_tela("checkpoints")
                            else:
                                self.jogo.mensagens['alerta'].rodar('Esse nome já existe!\n Por favor, coloque outro nome.')

    def desenhar(self):
        super().desenhar()
        self.desenhar_fundo_config('Novo Checkpoint')
        self.mostrar_imagem(cst.BANDEIRA, self.fundo_rect.centerx, self.fundo_rect.y +150, 2, cor_fill=self.cores[self.cor_atual])
        
        self.botoes.draw(self.tela)
        for botao in self.botoes_caseiro:
            botao.desenhar(self.tela)

        self.mostrar_texto('Nome: ', cst.AMARELO, self.fundo_rect.x +60, self.fundo_rect.y +210, 20, bold=True)
        self.mostrar_texto('Tamanho da População: ', cst.BRANCO, self.fundo_rect.x +30, self.fundo_rect.centery, 18, bold=True)
        self.mostrar_texto('Máximo de fitnees: ', cst.BRANCO, self.fundo_rect.x +30, self.fundo_rect.centery +40, 18, bold=True)
        self.mostrar_texto('Máximo de Gerações: ', cst.BRANCO, self.fundo_rect.x +30, self.fundo_rect.centery +80, 18, bold=True)
        self.mostrar_texto('Intervalo de Salvamento: ', cst.BRANCO, self.fundo_rect.x +30, self.fundo_rect.centery +120, 18, bold=True)

        for caixa in self.caixas_texto.values():
            caixa.desenhar(self.tela)

    def criar_config(self, nome=str, max_fit=int, pop=int):
        caminho = os.path.join(cst.DIR_CONFIG, f'{nome.lower().replace(' ', '_')}.txt')
        caminho_molde = os.path.join(cst.DIR_CONFIG, 'molde.txt')

        with open(caminho_molde, 'r') as molde:
            linhas = molde.readlines()
            with open(caminho, 'w') as config:
                linhas[3] = f'fitness_threshold     = {max_fit}\n'
                linhas[4] = f'pop_size              = {pop}\n'
                config.writelines(linhas)

        return caminho

class Confirmacao(Mensagem):
    def criar_sprites(self):
        super().criar_sprites()

        self.fundo_confirm = pg.Rect(0, 0, 300, 200)
        self.fundo_confirm.center = (self.largura//2, self.altura//2)

        # Botões
        self.confirmar = spr.Botao_Caseiro(self.fundo_confirm.centerx +30, self.fundo_confirm.centery +30, 90, 44, 'Confirmar')
        self.cancelar = spr.Botao_Caseiro(self.fundo_confirm.x +30, self.fundo_confirm.centery +30, 90, 44, 'Cancelar', cst.VERMELHO)

    def eventos(self):
        for event in pg.event.get():
            self.eventos_padrao(event)
            pos_mouse = pg.mouse.get_pos()
            if event.type == MOUSEBUTTONDOWN:
                if self.confirmar.rect.collidepoint(pos_mouse):
                    self.confirmado = True
                    self.rodando = False
                if self.cancelar.rect.collidepoint(pos_mouse):
                    self.rodando = False

    def desenhar(self):
        super().desenhar()

        pg.draw.rect(self.tela, cst.COR3, self.fundo_confirm, 0, 10)
        self.mostrar_texto(self.mensagem, cst.BRANCO, self.fundo_confirm.centerx, self.fundo_confirm.y +50, 16, 'consolas', center=True)
        self.confirmar.desenhar(self.tela)
        self.cancelar.desenhar(self.tela)

    def rodar(self, mensagem):
        self.mensagem = mensagem
        self.confirmado = False
        super().rodar()
        return self.confirmado

class Alerta(Mensagem):
    def criar_sprites(self):
        super().criar_sprites()

        self.fundo_confirm = pg.Rect(0, 0, 300, 200)
        self.fundo_confirm.center = (self.largura//2, self.altura//2)

        # Botões
        self.ok = spr.Botao_Caseiro(self.fundo_confirm.centerx -40, self.fundo_confirm.centery +28, 80, 44, 'OK')

    def eventos(self):
        for event in pg.event.get():
            self.eventos_padrao(event)
            pos_mouse = pg.mouse.get_pos()
            if event.type == MOUSEBUTTONDOWN:
                if self.ok.rect.collidepoint(pos_mouse):
                    self.rodando = False

    def desenhar(self):
        super().desenhar()

        pg.draw.rect(self.tela, cst.COR3, self.fundo_confirm, 0, 10)
        self.mostrar_texto(self.mensagem, cst.BRANCO, self.fundo_confirm.centerx, self.fundo_confirm.y +50, 16, 'consolas', center=True)
        self.ok.desenhar(self.tela)

    def rodar(self, mensagem):
        self.mensagem = mensagem
        super().rodar()
