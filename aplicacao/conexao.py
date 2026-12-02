import configparser
import getpass
import os
import sys

import mysql.connector
from mysql.connector import Error

ARQUIVO_CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.ini")


def carregar_configuracao():
    caminho = os.environ.get("CLINICA_CONFIG", ARQUIVO_CONFIG)
    config = {
        "host": "localhost",
        "port": 3306,
        "user": None,
        "password": None,
        "database": "clinica_medica",
    }

    if os.path.exists(caminho):
        leitor = configparser.ConfigParser()
        leitor.read(caminho, encoding="utf-8")
        if leitor.has_section("mysql"):
            secao = leitor["mysql"]
            config["host"] = secao.get("host", config["host"])
            config["port"] = secao.getint("port", config["port"])
            config["user"] = secao.get("user", None)
            config["password"] = secao.get("password", None)
            config["database"] = secao.get("database", config["database"])

    if not config["user"]:
        config["user"] = input("Usuário do MySQL [root]: ").strip() or "root"
    if config["password"] is None:
        if sys.stdin.isatty():
            config["password"] = getpass.getpass("Senha do MySQL: ")
        else:
            config["password"] = input("Senha do MySQL: ")

    return config


class BancoDeDados:
    def __init__(self):
        config = carregar_configuracao()
        self.conexao = mysql.connector.connect(
            **config,
            charset="utf8mb4",
            collation="utf8mb4_0900_ai_ci",
            autocommit=False,
        )

    def consultar(self, sql, parametros=()):
        cursor = self.conexao.cursor()
        try:
            cursor.execute(sql, parametros)
            colunas = [descricao[0] for descricao in cursor.description]
            linhas = cursor.fetchall()
            return colunas, linhas
        finally:
            cursor.close()

    def executar(self, sql, parametros=()):
        cursor = self.conexao.cursor()
        try:
            cursor.execute(sql, parametros)
            self.conexao.commit()
            return cursor.rowcount, cursor.lastrowid
        except Error:
            self.conexao.rollback()
            raise
        finally:
            cursor.close()

    def chamar_procedure(self, nome, argumentos):
        cursor = self.conexao.cursor()
        try:
            cursor.callproc(nome, argumentos)
            resultados = []
            for resultado in cursor.stored_results():
                resultados.extend(resultado.fetchall())
            self.conexao.commit()
            return resultados
        except Error:
            self.conexao.rollback()
            raise
        finally:
            cursor.close()

    def fechar(self):
        if self.conexao.is_connected():
            self.conexao.close()


def mensagem_de_erro(erro):
    if erro.errno == 1644:
        return erro.msg
    mensagens = {
        1062: "Já existe um registro com esse valor (campo único).",
        1048: "Um campo obrigatório ficou vazio.",
        1406: "Um dos textos é maior do que o permitido.",
        1451: "Não é possível: existem outros registros ligados a este "
              "(por exemplo, consultas ou prontuário).",
        1452: "O ID informado para a referência não existe.",
        1142: "Seu usuário do MySQL não tem permissão para esta operação.",
        1370: "Seu usuário do MySQL não tem permissão para esta operação.",
        1044: "Seu usuário do MySQL não tem acesso ao banco informado (ou ele não existe).",
        1045: "Usuário ou senha do MySQL incorretos.",
        1049: "O banco clinica_medica não existe. Rode o script_completo.sql antes.",
        2003: "Não foi possível falar com o servidor MySQL. Verifique se ele está ligado "
              "e se o host e a porta estão corretos.",
    }
    return mensagens.get(erro.errno, f"Erro do MySQL ({erro.errno}): {erro.msg}")
