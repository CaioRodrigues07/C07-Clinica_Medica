import sys

from mysql.connector import Error

from conexao import BancoDeDados, mensagem_de_erro
from crud import menu_entidade
from entidades import ENTIDADES
from interface import mostrar_menu
from relatorios import menu_relatorios


def main():
    print("Sistema de Gestão - Clínica Médica")
    try:
        banco = BancoDeDados()
    except Error as erro:
        print(f"Não foi possível conectar ao MySQL: {mensagem_de_erro(erro)}")
        sys.exit(1)

    opcoes = [(str(numero), entidade.nome_plural)
              for numero, entidade in enumerate(ENTIDADES, start=1)]
    numero_relatorios = str(len(ENTIDADES) + 1)
    opcoes.append((numero_relatorios, "Relatórios (JOINs)"))
    opcoes.append(("0", "Sair"))

    try:
        while True:
            opcao = mostrar_menu("Clínica Médica", opcoes)
            if opcao == "0":
                break
            if opcao == numero_relatorios:
                menu_relatorios(banco)
            else:
                menu_entidade(banco, ENTIDADES[int(opcao) - 1])
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        banco.fechar()
        print("Até logo!")


if __name__ == "__main__":
    main()
