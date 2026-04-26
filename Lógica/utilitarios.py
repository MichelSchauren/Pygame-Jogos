def juntar_funcoes(principal: str, funcoes_param: list, i: int=0):
    n_params_final = 0
    corpo_funcoes_param = []
    
    # Colocar os parâmetros corretos nas funcoes_param
    for func in funcoes_param:
        if func == '[False]' or func.startswith('[i'):
            corpo_funcoes_param.append(f'({func[1:-1]})')
            continue
        
        corpo = f"{func.split(':')[-1].strip()}"
        n_params = eval(func).__code__.co_argcount

        novo_corpo = []
        for s in corpo.split():
            if s.startswith('p'):
                s = f'p{int(s[1]) + n_params_final}'
            novo_corpo.append(s)
        novo_corpo = f"({' '.join(novo_corpo)[1:-1]})"
            
        n_params_final += n_params
        corpo_funcoes_param.append(novo_corpo)

    # Substituir os parametros da funçao principal
    corpo_principal = f"{principal.split(':')[-1].strip()[1:-1]}".split(',')[i]

    corpo_final = []
    for s in corpo_principal.split():
        if s.startswith('p'):
            s = corpo_funcoes_param[int(s[1])-1]
        corpo_final.append(s)
    corpo_final = ' '.join(corpo_final)

    # Montar função final
    params_final = ', '.join([f'p{p}=False' for p in range(1, n_params_final+1)])
    func_final = f'lambda {params_final}: [{corpo_final}]'
    return func_final

def any_juntar_funcoes(funcs) -> None:
    n_params_final = 0
    corpo_funcoes = []
    
    # Colocar os parâmetros corretos nas funcoes_param
    for func in funcs:
        if func == '[False]' or func.startswith('[i'):
            corpo_funcoes.append(f"({func[1:-1]})")
            continue
        
        corpo = f"{func.split(':')[-1].strip()}"
        n_params = eval(func).__code__.co_argcount

        novo_corpo = []
        for s in corpo.split():
            if s.startswith('p'):
                s = f'p{int(s[1]) + n_params_final}'
            novo_corpo.append(s)
        novo_corpo = f"({' '.join(novo_corpo)[1:-1]})"
            
        n_params_final += n_params
        corpo_funcoes.append(novo_corpo)

    return f"lambda {', '.join(f'p{i}=False' for i in range(1, n_params_final +1))}: [any([{', '.join(corpo_funcoes)}])]"

def get_funcao_circuito(interruptores: list, lampadas: list):
    params = ', '.join(f'p{i}=False' for i in range(1, len(interruptores)+1))
    corpo = ', '.join([lampada.get_funcao().split(':')[-1].strip()[1:-1] for lampada in lampadas])
    return f'lambda {params}: [{corpo.replace('i', 'p')}]'

if __name__ == "__main__":
    print(juntar_funcoes('lambda p1=False, p2=False: [p1 or p2, p1 and p2]', ['lambda p1=False: not p1', 'lambda p1=False, p2=False: p1 and p2']))
    print(juntar_funcoes('lambda p1=False, p2=False: [p1 or p2]', ['lambda p1=False: not p1', 'False']))

    print(juntar_funcoes('lambda p1=False, p2=False: [p1 or p2]', ['lambda p1=False, p2=False: p1 or p2', 'i1']))
