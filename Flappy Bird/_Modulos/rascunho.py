import pygame as pg
import socket
import threading
import json
import traceback

import ecras

class Servidor:
    def __init__(self, ip: str="localhost", porta: int=5000, lim_clientes: int=50) -> None:
        self.lim_clientes = lim_clientes
        self.clientes = []
        self.estado = {}

        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.thread = threading.Thread(target=self.start, args=[ip, porta], daemon=True)
        self.thread.start()

    def start(self, ip, porta) -> None:
        try:
            self.server.bind((ip, porta))
            self.server.listen()
        except:
            print("\n\033[1;33mNão foi possível rodar o servidor!\033[0m\n")
        print("\n\033[1;33mServidor rodando... \033[0m\n")

        while True:
            if len(self.clientes) < self.lim_clientes:
                try:
                    cliente, addr = self.server.accept()
                    self.clientes.append(cliente)
                except Exception as e:
                    print(f"\n\033[1;33mServidor caiu! \nError: {e}\033[0m\n")
                    self.server.close()
                    break

                self.infos_iniciais(cliente)
                threading.Thread(target=self.tratar_mensagem, args=[cliente], daemon=True).start()

    def tratar_mensagem(self, cliente) -> None:
        while True:
            try:
                self.broadcast(cliente)
            except Exception as e:
                print("Erro na thread do cliente:", e)
                self.deletar_cliente(cliente)
                break

    def deletar_cliente(self, cliente) -> None:
        self.clientes.remove(cliente)

    def broadcast(self, cliente) -> None:
        pass

    def infos_iniciais(self, cliente) -> None:
        pass

class Cliente(ecras.Jogo):
    def __init__(self, titulo: str, largura: int, altura: int, escala=1, fps=15, fonte="consolas") -> None:
        super().__init__(titulo, largura, altura, escala, fps, fonte)

        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.estado = {}

    def conectar(self, ip_server: str="localhost", porta: int=5000) -> None:
        # garante que temos um socket válido; recria se necessário
        sock_is_valid = isinstance(self.client, socket.socket)
        try:
            sock_is_valid = sock_is_valid and (self.client.fileno() != -1)
        except Exception:
            sock_is_valid = False

        if not sock_is_valid:
            print("Soquete inválido!")
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        try:
            self.client.connect((ip_server, porta))
        except Exception as e:
            traceback.print_exc()
            print(f"\n\033[1;33mNão foi possível se conectar ao servidor! \nError: {e} \033[0m\n")
            return False
        
        print("\n\033[1;32mConectado\033[0m\n")
        return True

if __name__ == "__main__":
    class Game_server(Servidor):
        def __init__(self, ip, porta):
            super().__init__(ip, porta)

            self.estado = {
                "p1_jogada": 'NADA',
                "p2_jogada": 'NADA'
            }

        def infos_iniciais(self, cliente):
            super().infos_iniciais(cliente)

            cliente.send(json.dumps(self.estado).encode())
            cliente.send(str(len(self.clientes)).encode())

        def broadcast(self, cliente):
            super().broadcast(cliente)

            data = cliente.recv(2048).decode()
            self.estado = json.loads(data)

            while True:
                if not any([True if jogada == "NADA" else False for jogada in self.estado.values()]):
                    msg1, msg2 = self.verificar_vitoria(self.estado["p1_jogada"], self.estado["p2_jogada"])
                    self.clientes[0].send(str(f"{msg1} \n[ {self.estado["p1_jogada"]} x {self.estado["p2_jogada"]} ]"))
                    self.clientes[1].send(str(f"{msg2} \n[ {self.estado["p2_jogada"]} x {self.estado["p2_jogada"]} ]"))

                    self.estado = {
                        "p1_jogada": 'NADA',
                        "p2_jogada": 'NADA'
                    }

                    for c in self.clientes:
                        c.send(json.dumps(self.estado).encode())
                    break

        def verificar_vitoria(self, j1, j2):
            jogadas = ['PEDRA', 'PAPEL', 'TESOURA']
            if jogadas.index(j1) > jogadas.index(j2) or (j1 == 'PEDRA' and j2 == 'TESOURA'):
                return "\n\033[1;32mVitória\033[0m\n", "\n\033[1;31mDerrota\033[0m\n"
            else:
                return "\n\033[1;31mDerrota\033[0m\n", "\n\033[1;32mVitória\033[0m\n"

    class Game(Cliente):
        def __init__(self):
            super().__init__("Jogo", 600, 400)

            self.ecras = {
                "menu": Menu(self),
                "modo_campanha": Modo_campanha(self),
                "modo_online": Modo_online(self),
                "gameplay_online": Gameplay_online(self)
            }
            self.ecra_atual = self.ecras["menu"]

    class Menu(ecras.Ecra):
        def atualizar(self):
            print("\nmodo_online -> \nmodo_campanha \nsair ->")
            acao = input("Entrar: ")

            if acao == "modo_online": self.jogo.mudar_ecra("modo_online")
            if acao == "modo_campanha": self.jogo.mudar_ecra("modo_campanha")
            if acao == "sair": self.jogo.rodando = False

    class Modo_campanha(ecras.Ecra):
        pass

    class Modo_online(ecras.Ecra):
        def atualizar(self):
            acao = input("Digite sua ação [voltar / criar_server / entrar_server]: ")

            if acao == 'voltar':
                self.jogo.mudar_ecra('menu')

            elif acao == 'criar_server':
                self.criar_server()
            elif acao == 'entrar_server':
                self.entrar_server()
                

        def criar_server(self) -> None:
            try:
                ip = input("Digite o IP do server: ")
                if ip == "voltar": return

                porta = input("Digite a porta: ")
                if porta == "voltar": return
                else: porta = int(porta)
            except:
                return print("IP ou porta inválido!")

            self.server = Game_server(ip, porta)
            print("\n\033[1;33mServidor criado!\033[0m\n")

        def entrar_server(self) -> None:
            try:
                ip = input("Digite o IP do server: ")
                if ip == "voltar": return

                porta = input("Digite a porta: ")
                if porta == "voltar": return
                else: porta = int(porta)
            except:
                return print("IP ou porta inválido!")

            print("\n\033[1;33mEstabelecendo conexão com servidor!\033[0m\n")
            if self.jogo.conectar(ip, porta):
                self.jogo.mudar_ecra("gameplay_online")

    class Gameplay_online(ecras.Ecra):
        def __init__(self, jogo):
            super().__init__(jogo)
            self.client = jogo.client

            print("Aguardando resposta...")
            try:
                data = self.client.recv(2048)
                self.estado = json.loads(data.decode())   
                self.n = int(self.client.recv(32).decode()) 
            except:
                print("\nNão foi possível permanecer conectado ao servidor!\n")
                print("Pressione <Enter> para voltar ao Menu...")
                self.jogo.client.close()
                self.jogo.mudar_ecra("menu")

        def atualizar(self):
            jogada = input("[ PEDRA, PAPEL ou TESOURA]? ").upper()
            if jogada in ("PEDRA", "PAPEL", "TESOURA"):
                self.estado[f"p{self.n}_jogada"] = jogada
                try:
                    self.client.send(json.dumps(self.estado).encode())
                    print("Esperando andversário...")
                    resultado = str(self.client.recv(1024).decode())
                    print(resultado)
                except:
                    print("\nNão foi possível permanecer conectado ao servidor!\n")
                    print("Pressione <Enter> para voltar ao Menu...")
                    self.jogo.client.close()
                    self.jogo.mudar_ecra("menu")
            else:
                print("Inválido!")

    jogo = Game()
    jogo.loop()
