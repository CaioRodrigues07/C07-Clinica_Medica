from mysql.connector import Error

from conexao import mensagem_de_erro
from interface import (
    confirmar,
    ler_inteiro,
    ler_opcao,
    ler_valor,
    mostrar_menu,
    mostrar_tabela,
)


def listar_todos(banco, entidade):
    sql = f"{entidade.consulta_listagem} ORDER BY {entidade.ordem}"
    colunas, linhas = banco.consultar(sql)
    print(f"\n--- {entidade.nome_plural}: todos os registros ---")
    mostrar_tabela(colunas, linhas)


def escolher_filtro(filtros):
    print("Filtrar por:")
    for numero, filtro in enumerate(filtros, start=1):
        print(f"{numero}. {filtro.rotulo}")
    opcao = ler_opcao([str(numero) for numero in range(1, len(filtros) + 1)])
    filtro = filtros[int(opcao) - 1]
    valor = ler_valor(filtro.tipo, filtro.rotulo)
    if filtro.parcial:
        return f"{filtro.expressao} LIKE %s", (f"%{valor}%",)
    return f"{filtro.expressao} = %s", (valor,)


def buscar_por_filtro(banco, entidade):
    condicao, parametros = escolher_filtro(entidade.filtros)
    sql = f"{entidade.consulta_listagem} WHERE {condicao} ORDER BY {entidade.ordem}"
    colunas, linhas = banco.consultar(sql, parametros)
    print(f"\n--- {entidade.nome_plural}: resultado da busca ---")
    mostrar_tabela(colunas, linhas)


def mostrar_referencia(banco, campo):
    if campo.referencia:
        colunas, linhas = banco.consultar(campo.referencia)
        mostrar_tabela(colunas, linhas)


def cadastrar(banco, entidade):
    print(f"\n--- Cadastrar {entidade.nome} ---")
    colunas, valores = [], []
    for campo in entidade.campos:
        mostrar_referencia(banco, campo)
        valor = ler_valor(campo.tipo, campo.rotulo, campo.obrigatorio, campo.tamanho)
        if valor is None and campo.padrao_do_banco:
            continue
        colunas.append(campo.coluna)
        valores.append(valor)

    if entidade.procedure_cadastro:
        resultado = banco.chamar_procedure(entidade.procedure_cadastro, valores)
        novo_id = resultado[0][0] if resultado else None
    else:
        marcadores = ", ".join(["%s"] * len(valores))
        sql = f"INSERT INTO {entidade.tabela} ({', '.join(colunas)}) VALUES ({marcadores})"
        _, novo_id = banco.executar(sql, valores)
    print(f"{entidade.nome} cadastrado(a) com ID {novo_id}.")


def contar(banco, entidade, condicao, parametros):
    sql = f"SELECT COUNT(*) FROM {entidade.tabela}"
    if condicao:
        sql += f" WHERE {condicao}"
    _, linhas = banco.consultar(sql, parametros)
    return linhas[0][0]


def atualizar(banco, entidade):
    print(f"\n--- Atualizar {entidade.nome_plural} ---")
    print("Quais registros serão atualizados?")
    print("1. Um registro, pelo ID")
    print("2. Os registros que atendem a um filtro")
    print("3. Todos os registros (sem filtro)")
    modo = ler_opcao(["1", "2", "3"])

    filtros = entidade.filtros_atualizacao or entidade.filtros
    if modo == "1":
        id_registro = ler_inteiro(f"ID do(a) {entidade.nome.lower()}")
        condicao, parametros = f"{entidade.chave} = %s", (id_registro,)
    elif modo == "2":
        condicao, parametros = escolher_filtro(filtros)
    else:
        condicao, parametros = None, ()

    quantidade = contar(banco, entidade, condicao, parametros)
    if quantidade == 0:
        print("Nenhum registro atende a essa condição.")
        return

    print("Qual campo será alterado?")
    for numero, campo in enumerate(entidade.campos, start=1):
        print(f"{numero}. {campo.rotulo}")
    opcao = ler_opcao([str(numero) for numero in range(1, len(entidade.campos) + 1)])
    campo = entidade.campos[int(opcao) - 1]
    mostrar_referencia(banco, campo)
    novo_valor = ler_valor(campo.tipo, f"Novo valor de {campo.rotulo}",
                           campo.obrigatorio, campo.tamanho)

    if not confirmar(f"Confirmar a alteração de {quantidade} registro(s)?"):
        print("Operação cancelada.")
        return

    sql = f"UPDATE {entidade.tabela} SET {campo.coluna} = %s"
    if condicao:
        sql += f" WHERE {condicao}"
    alterados, _ = banco.executar(sql, (novo_valor, *parametros))
    print(f"{alterados} registro(s) alterado(s).")


def remover(banco, entidade):
    print(f"\n--- Remover {entidade.nome} ---")
    print("A remoção é feita somente pelo ID, para evitar apagar vários registros por engano.")
    id_registro = ler_inteiro(f"ID do(a) {entidade.nome.lower()} a remover")

    sql = f"{entidade.consulta_listagem} WHERE {entidade.chave_listagem} = %s"
    colunas, linhas = banco.consultar(sql, (id_registro,))
    if not linhas:
        print("Nenhum registro com esse ID.")
        return
    mostrar_tabela(colunas, linhas)

    if not confirmar("Remover este registro?"):
        print("Operação cancelada.")
        return

    removidos, _ = banco.executar(
        f"DELETE FROM {entidade.tabela} WHERE {entidade.chave} = %s", (id_registro,)
    )
    print(f"{removidos} registro(s) removido(s).")


def menu_entidade(banco, entidade):
    acoes = {
        "1": listar_todos,
        "2": buscar_por_filtro,
        "3": cadastrar,
        "4": atualizar,
        "5": remover,
    }
    while True:
        opcao = mostrar_menu(entidade.nome_plural, [
            ("1", "Listar todos"),
            ("2", "Buscar por filtro"),
            ("3", "Cadastrar"),
            ("4", "Atualizar"),
            ("5", "Remover (por ID)"),
            ("0", "Voltar"),
        ])
        if opcao == "0":
            return
        try:
            acoes[opcao](banco, entidade)
        except Error as erro:
            print(f"Não foi possível concluir: {mensagem_de_erro(erro)}")
