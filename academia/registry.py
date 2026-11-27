"""
Registro das 15 entidades do sistema (Diagrama de Classes).
Cada entrada diz qual model usar, o ícone do menu, quais colunas
aparecem na listagem e em quais campos a busca funciona.
"""
from . import models as m

ENTIDADES = {
    # ---------- Alunos ----------
    "alunos": {
        "model": m.Aluno, "icone": "🧍", "grupo": "Alunos",
        "colunas": ["nome", "cpf", "data_nascimento", "email", "endereco"],
        "busca": ["nome", "cpf", "email"],
    },
    "enderecos": {
        "model": m.Endereco, "icone": "🏠", "grupo": "Alunos",
        "colunas": ["logradouro", "bairro", "cidade", "estado"],
        "busca": ["logradouro", "bairro", "cidade"],
    },
    "avaliacoes": {
        "model": m.AvaliacaoFisica, "icone": "📏", "grupo": "Alunos",
        "colunas": ["aluno", "instrutor", "data_avaliacao", "peso", "altura", "imc"],
        "busca": ["aluno__nome", "instrutor__funcionario__nome"],
    },
    # ---------- Financeiro ----------
    "planos": {
        "model": m.Plano, "icone": "📋", "grupo": "Financeiro",
        "colunas": ["nome", "valor_mensal", "duracao_meses"],
        "busca": ["nome"],
    },
    "matriculas": {
        "model": m.Matricula, "icone": "📝", "grupo": "Financeiro",
        "colunas": ["aluno", "plano", "data_inicio", "data_fim", "status"],
        "busca": ["aluno__nome", "plano__nome", "status"],
    },
    "pagamentos": {
        "model": m.Pagamento, "icone": "💰", "grupo": "Financeiro",
        "colunas": ["matricula", "valor", "data_pagamento", "status"],
        "busca": ["matricula__aluno__nome", "status"],
    },
    # ---------- Aulas ----------
    "modalidades": {
        "model": m.Modalidade, "icone": "🏷️", "grupo": "Aulas",
        "colunas": ["nome"],
        "busca": ["nome"],
    },
    "turmas": {
        "model": m.Turma, "icone": "👥", "grupo": "Aulas",
        "colunas": ["nome", "modalidade", "instrutor", "capacidade_maxima", "equipamentos"],
        "busca": ["nome", "modalidade__nome", "instrutor__funcionario__nome"],
    },
    "horarios": {
        "model": m.Horario, "icone": "🕒", "grupo": "Aulas",
        "colunas": ["turma", "dia_semana", "hora_inicio", "hora_fim"],
        "busca": ["turma__nome"],
    },
    "aulas": {
        "model": m.Aula, "icone": "🤸", "grupo": "Aulas",
        "colunas": ["turma", "horario", "data", "status"],
        "busca": ["turma__nome", "status"],
    },
    "presencas": {
        "model": m.Presenca, "icone": "✅", "grupo": "Aulas",
        "colunas": ["aula", "aluno", "presente"],
        "busca": ["aluno__nome", "aula__turma__nome"],
    },
    # ---------- Equipe ----------
    "cargos": {
        "model": m.Cargo, "icone": "🎖️", "grupo": "Equipe",
        "colunas": ["nome"],
        "busca": ["nome"],
    },
    "funcionarios": {
        "model": m.Funcionario, "icone": "🧑‍💼", "grupo": "Equipe",
        "colunas": ["nome", "cpf", "cargo"],
        "busca": ["nome", "cpf", "cargo__nome"],
    },
    "instrutores": {
        "model": m.Instrutor, "icone": "🏋️", "grupo": "Equipe",
        "colunas": ["funcionario", "especialidade", "registro_profissional"],
        "busca": ["funcionario__nome", "especialidade", "registro_profissional"],
    },
    # ---------- Estrutura ----------
    "equipamentos": {
        "model": m.Equipamento, "icone": "⚙️", "grupo": "Estrutura",
        "colunas": ["nome", "tipo", "status_manutencao"],
        "busca": ["nome", "tipo"],
    },
}


def menu():
    """Agrupa as entidades para o menu lateral."""
    grupos = {}
    for slug, cfg in ENTIDADES.items():
        grupos.setdefault(cfg["grupo"], []).append({
            "slug": slug,
            "icone": cfg["icone"],
            "nome": cfg["model"]._meta.verbose_name_plural.capitalize(),
        })
    return grupos
