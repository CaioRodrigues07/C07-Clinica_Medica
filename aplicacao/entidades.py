from dataclasses import dataclass, field


@dataclass
class Campo:
    coluna: str
    rotulo: str
    tipo: str = "texto"
    obrigatorio: bool = True
    tamanho: int | None = None
    padrao_do_banco: bool = False
    referencia: str | None = None


@dataclass
class Filtro:
    rotulo: str
    expressao: str
    tipo: str = "texto"
    parcial: bool = False


@dataclass
class Entidade:
    nome: str
    nome_plural: str
    tabela: str
    chave: str
    campos: list[Campo]
    filtros: list[Filtro]
    consulta_listagem: str
    chave_listagem: str
    procedure_cadastro: str | None = None
    ordem: str = ""
    filtros_atualizacao: list[Filtro] = field(default_factory=list)


ESPECIALIDADES_SQL = "SELECT idEspecialidade, nome_especialidade FROM Especialidade ORDER BY idEspecialidade"
MEDICOS_SQL = (
    "SELECT m.idMedico, m.nome_medico, e.nome_especialidade "
    "FROM Medico m JOIN Especialidade e ON e.idEspecialidade = m.Especialidade_idEspecialidade "
    "ORDER BY m.idMedico"
)
PACIENTES_SQL = "SELECT idPaciente, nome_paciente FROM Paciente ORDER BY idPaciente"


ESPECIALIDADE = Entidade(
    nome="Especialidade",
    nome_plural="Especialidades",
    tabela="Especialidade",
    chave="idEspecialidade",
    campos=[
        Campo("nome_especialidade", "Nome da especialidade", tamanho=45),
    ],
    filtros=[
        Filtro("ID", "idEspecialidade", "inteiro"),
        Filtro("Nome (contém)", "nome_especialidade", parcial=True),
    ],
    consulta_listagem=(
        "SELECT idEspecialidade AS ID, nome_especialidade AS Especialidade "
        "FROM Especialidade"
    ),
    chave_listagem="idEspecialidade",
    ordem="idEspecialidade",
)

MEDICO = Entidade(
    nome="Médico",
    nome_plural="Médicos",
    tabela="Medico",
    chave="idMedico",
    campos=[
        Campo("nome_medico", "Nome do médico", tamanho=100),
        Campo("crm", "CRM", tamanho=20),
        Campo("Especialidade_idEspecialidade", "ID da especialidade", "inteiro",
              referencia=ESPECIALIDADES_SQL),
    ],
    filtros=[
        Filtro("ID", "m.idMedico", "inteiro"),
        Filtro("Nome (contém)", "m.nome_medico", parcial=True),
        Filtro("CRM", "m.crm"),
        Filtro("ID da especialidade", "m.Especialidade_idEspecialidade", "inteiro"),
        Filtro("Nome da especialidade (contém)", "e.nome_especialidade", parcial=True),
    ],
    consulta_listagem=(
        "SELECT m.idMedico AS ID, m.nome_medico AS Nome, m.crm AS CRM, "
        "e.nome_especialidade AS Especialidade "
        "FROM Medico m "
        "JOIN Especialidade e ON e.idEspecialidade = m.Especialidade_idEspecialidade"
    ),
    chave_listagem="m.idMedico",
    ordem="m.idMedico",
    filtros_atualizacao=[
        Filtro("ID", "idMedico", "inteiro"),
        Filtro("Nome (contém)", "nome_medico", parcial=True),
        Filtro("CRM", "crm"),
        Filtro("ID da especialidade", "Especialidade_idEspecialidade", "inteiro"),
    ],
)

PACIENTE = Entidade(
    nome="Paciente",
    nome_plural="Pacientes",
    tabela="Paciente",
    chave="idPaciente",
    campos=[
        Campo("nome_paciente", "Nome do paciente", tamanho=100),
        Campo("data_nascimento", "Data de nascimento", "data"),
        Campo("telefone", "Telefone (opcional)", obrigatorio=False, tamanho=45),
    ],
    filtros=[
        Filtro("ID", "idPaciente", "inteiro"),
        Filtro("Nome (contém)", "nome_paciente", parcial=True),
        Filtro("Telefone (contém)", "telefone", parcial=True),
        Filtro("Data de nascimento", "data_nascimento", "data"),
    ],
    consulta_listagem=(
        "SELECT idPaciente AS ID, nome_paciente AS Nome, "
        "data_nascimento AS Nascimento, calcular_idade(data_nascimento) AS Idade, "
        "telefone AS Telefone "
        "FROM Paciente"
    ),
    chave_listagem="idPaciente",
    ordem="idPaciente",
)

PRONTUARIO = Entidade(
    nome="Prontuário",
    nome_plural="Prontuários",
    tabela="Prontuario",
    chave="idProntuario",
    campos=[
        Campo("Paciente_idPaciente", "ID do paciente", "inteiro", referencia=PACIENTES_SQL),
        Campo("data_criacao", "Data de criação (vazio = hoje)", "data",
              obrigatorio=False, padrao_do_banco=True),
        Campo("observacao", "Observação (opcional)", obrigatorio=False, tamanho=200),
    ],
    filtros=[
        Filtro("ID", "pr.idProntuario", "inteiro"),
        Filtro("ID do paciente", "pr.Paciente_idPaciente", "inteiro"),
        Filtro("Nome do paciente (contém)", "p.nome_paciente", parcial=True),
        Filtro("Observação (contém)", "pr.observacao", parcial=True),
    ],
    consulta_listagem=(
        "SELECT pr.idProntuario AS ID, p.nome_paciente AS Paciente, "
        "pr.data_criacao AS Criado_em, pr.observacao AS Observacao "
        "FROM Prontuario pr "
        "JOIN Paciente p ON p.idPaciente = pr.Paciente_idPaciente"
    ),
    chave_listagem="pr.idProntuario",
    ordem="pr.idProntuario",
    filtros_atualizacao=[
        Filtro("ID", "idProntuario", "inteiro"),
        Filtro("ID do paciente", "Paciente_idPaciente", "inteiro"),
        Filtro("Observação (contém)", "observacao", parcial=True),
    ],
)

CONSULTA = Entidade(
    nome="Consulta",
    nome_plural="Consultas",
    tabela="Consulta",
    chave="idconsulta",
    campos=[
        Campo("Paciente_idPaciente", "ID do paciente", "inteiro", referencia=PACIENTES_SQL),
        Campo("Medico_idMedico", "ID do médico", "inteiro", referencia=MEDICOS_SQL),
        Campo("data_hora_consulta", "Data e hora da consulta", "data_hora"),
    ],
    filtros=[
        Filtro("ID", "c.idconsulta", "inteiro"),
        Filtro("ID do paciente", "c.Paciente_idPaciente", "inteiro"),
        Filtro("ID do médico", "c.Medico_idMedico", "inteiro"),
        Filtro("Nome do paciente (contém)", "p.nome_paciente", parcial=True),
        Filtro("Nome do médico (contém)", "m.nome_medico", parcial=True),
        Filtro("Dia da consulta", "DATE(c.data_hora_consulta)", "data"),
    ],
    consulta_listagem=(
        "SELECT c.idconsulta AS ID, c.data_hora_consulta AS Data_hora, "
        "p.nome_paciente AS Paciente, m.nome_medico AS Medico "
        "FROM Consulta c "
        "JOIN Paciente p ON p.idPaciente = c.Paciente_idPaciente "
        "JOIN Medico m ON m.idMedico = c.Medico_idMedico"
    ),
    chave_listagem="c.idconsulta",
    procedure_cadastro="agendar_consulta",
    ordem="c.data_hora_consulta",
    filtros_atualizacao=[
        Filtro("ID", "idconsulta", "inteiro"),
        Filtro("ID do paciente", "Paciente_idPaciente", "inteiro"),
        Filtro("ID do médico", "Medico_idMedico", "inteiro"),
        Filtro("Dia da consulta", "DATE(data_hora_consulta)", "data"),
    ],
)

ENTIDADES = [ESPECIALIDADE, MEDICO, PACIENTE, PRONTUARIO, CONSULTA]
