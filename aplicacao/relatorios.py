from mysql.connector import Error

from conexao import mensagem_de_erro
from interface import mostrar_menu, mostrar_tabela

RELATORIOS = [
    (
        "Pacientes e seus prontuários (JOIN 1:1)",
        "SELECT p.idPaciente AS ID, p.nome_paciente AS Paciente, "
        "pr.data_criacao AS Prontuario_criado_em, pr.observacao AS Observacao "
        "FROM Paciente p "
        "INNER JOIN Prontuario pr ON pr.Paciente_idPaciente = p.idPaciente "
        "ORDER BY p.nome_paciente",
    ),
    (
        "Especialidades e seus médicos (JOIN 1:N)",
        "SELECT e.nome_especialidade AS Especialidade, m.nome_medico AS Medico, m.crm AS CRM "
        "FROM Especialidade e "
        "LEFT JOIN Medico m ON m.Especialidade_idEspecialidade = e.idEspecialidade "
        "ORDER BY e.nome_especialidade, m.nome_medico",
    ),
    (
        "Consultas: pacientes e médicos (JOIN N:M)",
        "SELECT c.idconsulta AS Consulta, c.data_hora_consulta AS Data_hora, "
        "p.nome_paciente AS Paciente, m.nome_medico AS Medico "
        "FROM Consulta c "
        "INNER JOIN Paciente p ON p.idPaciente = c.Paciente_idPaciente "
        "INNER JOIN Medico m ON m.idMedico = c.Medico_idMedico "
        "ORDER BY c.data_hora_consulta",
    ),
    (
        "Agenda completa (view vw_agenda_consultas)",
        "SELECT idconsulta AS Consulta, data_hora_consulta AS Data_hora, "
        "nome_paciente AS Paciente, idade_paciente AS Idade, "
        "nome_medico AS Medico, nome_especialidade AS Especialidade "
        "FROM vw_agenda_consultas "
        "ORDER BY data_hora_consulta",
    ),
]


def menu_relatorios(banco):
    opcoes = [(str(numero), titulo) for numero, (titulo, _) in enumerate(RELATORIOS, start=1)]
    while True:
        opcao = mostrar_menu("Relatórios", opcoes + [("0", "Voltar")])
        if opcao == "0":
            return
        titulo, sql = RELATORIOS[int(opcao) - 1]
        print(f"\n--- {titulo} ---")
        try:
            colunas, linhas = banco.consultar(sql)
            mostrar_tabela(colunas, linhas)
        except Error as erro:
            print(f"Não foi possível concluir: {mensagem_de_erro(erro)}")
