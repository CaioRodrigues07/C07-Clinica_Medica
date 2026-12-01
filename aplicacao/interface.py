from datetime import date, datetime


def ler_texto(rotulo, obrigatorio=True, tamanho=None):
    while True:
        valor = input(f"{rotulo}: ").strip()
        if not valor:
            if obrigatorio:
                print("  Campo obrigatório.")
                continue
            return None
        if tamanho and len(valor) > tamanho:
            print(f"  Máximo de {tamanho} caracteres.")
            continue
        return valor


def ler_inteiro(rotulo, obrigatorio=True):
    while True:
        valor = input(f"{rotulo}: ").strip()
        if not valor:
            if obrigatorio:
                print("  Campo obrigatório.")
                continue
            return None
        if valor.isdigit():
            return int(valor)
        print("  Digite um número inteiro.")


def ler_data(rotulo, obrigatorio=True):
    while True:
        valor = input(f"{rotulo} (dd/mm/aaaa): ").strip()
        if not valor:
            if obrigatorio:
                print("  Campo obrigatório.")
                continue
            return None
        try:
            return datetime.strptime(valor, "%d/%m/%Y").date()
        except ValueError:
            print("  Data inválida. Use o formato dd/mm/aaaa.")


def ler_data_hora(rotulo, obrigatorio=True):
    while True:
        valor = input(f"{rotulo} (dd/mm/aaaa hh:mm): ").strip()
        if not valor:
            if obrigatorio:
                print("  Campo obrigatório.")
                continue
            return None
        try:
            return datetime.strptime(valor, "%d/%m/%Y %H:%M")
        except ValueError:
            print("  Data/hora inválida. Use o formato dd/mm/aaaa hh:mm.")


LEITORES = {
    "texto": ler_texto,
    "inteiro": ler_inteiro,
    "data": ler_data,
    "data_hora": ler_data_hora,
}


def ler_valor(tipo, rotulo, obrigatorio=True, tamanho=None):
    if tipo == "texto":
        return ler_texto(rotulo, obrigatorio, tamanho)
    return LEITORES[tipo](rotulo, obrigatorio)


def ler_opcao(opcoes_validas):
    while True:
        valor = input("> ").strip()
        if valor in opcoes_validas:
            return valor
        print("  Opção inválida.")


def confirmar(pergunta):
    resposta = input(f"{pergunta} (s/n): ").strip().lower()
    return resposta in ("s", "sim")


def mostrar_menu(titulo, opcoes):
    print()
    print(f"=== {titulo} ===")
    for chave, descricao in opcoes:
        print(f"{chave}. {descricao}")
    return ler_opcao([chave for chave, _ in opcoes])


def formatar(valor):
    if valor is None:
        return "-"
    if isinstance(valor, datetime):
        return valor.strftime("%d/%m/%Y %H:%M")
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    return str(valor)


def mostrar_tabela(colunas, linhas):
    if not linhas:
        print("Nenhum registro encontrado.")
        return
    textos = [[formatar(valor) for valor in linha] for linha in linhas]
    larguras = [
        max(len(str(coluna)), *(len(linha[i]) for linha in textos))
        for i, coluna in enumerate(colunas)
    ]
    separador = "-+-".join("-" * largura for largura in larguras)
    print(" | ".join(str(coluna).ljust(larguras[i]) for i, coluna in enumerate(colunas)))
    print(separador)
    for linha in textos:
        print(" | ".join(valor.ljust(larguras[i]) for i, valor in enumerate(linha)))
    print(f"({len(linhas)} registro(s))")
