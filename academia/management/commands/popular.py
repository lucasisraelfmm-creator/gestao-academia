"""
Comando para preencher o banco com dados de exemplo.
Uso:  python manage.py popular
"""
from datetime import date, time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand

from academia.models import (Aluno, Aula, AvaliacaoFisica, Cargo, Endereco,
                             Equipamento, Funcionario, Horario, Instrutor,
                             Matricula, Modalidade, Pagamento, Plano, Presenca,
                             Turma)


class Command(BaseCommand):
    help = "Cria dados de exemplo para as 15 entidades"

    def handle(self, *args, **options):
        if Cargo.objects.exists():
            self.stdout.write(self.style.WARNING("O banco já tem dados. Nada foi feito."))
            return

        hoje = date.today()

        # Cargo -> Funcionario -> Instrutor
        c_instrutor = Cargo.objects.create(nome="Instrutor")
        c_recepcao = Cargo.objects.create(nome="Recepcionista")
        c_gerente = Cargo.objects.create(nome="Gerente")

        f1 = Funcionario.objects.create(nome="Carlos Mendes", cpf="101.202.303-01", cargo=c_instrutor)
        f2 = Funcionario.objects.create(nome="Juliana Rocha", cpf="101.202.303-02", cargo=c_instrutor)
        f3 = Funcionario.objects.create(nome="Rafael Lima", cpf="101.202.303-03", cargo=c_instrutor)
        Funcionario.objects.create(nome="Ana Paula Souza", cpf="101.202.303-04", cargo=c_recepcao)
        Funcionario.objects.create(nome="Marcos Oliveira", cpf="101.202.303-05", cargo=c_gerente)

        carlos = Instrutor.objects.create(funcionario=f1, especialidade="Musculação", registro_profissional="012345-G/MT")
        juliana = Instrutor.objects.create(funcionario=f2, especialidade="Funcional e Spinning", registro_profissional="023456-G/MT")
        rafael = Instrutor.objects.create(funcionario=f3, especialidade="Cross Training", registro_profissional="034567-G/MT")

        # Equipamentos
        esteira = Equipamento.objects.create(nome="Esteira Movement 01", tipo="Cardio", status_manutencao="OK")
        bike = Equipamento.objects.create(nome="Bike de Spinning", tipo="Cardio", status_manutencao="OK")
        kettle = Equipamento.objects.create(nome="Kettlebells", tipo="Peso livre", status_manutencao="OK")
        rack = Equipamento.objects.create(nome="Rack de Agachamento", tipo="Musculação", status_manutencao="OK")
        Equipamento.objects.create(nome="Bike de Spinning 07", tipo="Cardio", status_manutencao="MANUTENCAO")
        Equipamento.objects.create(nome="Leg Press 45°", tipo="Musculação", status_manutencao="OK")

        # Modalidade -> Turma -> Horario -> Aula
        m_spin = Modalidade.objects.create(nome="Spinning")
        m_func = Modalidade.objects.create(nome="Funcional")
        m_cross = Modalidade.objects.create(nome="Cross Training")
        m_musc = Modalidade.objects.create(nome="Musculação")

        t_spin = Turma.objects.create(modalidade=m_spin, instrutor=juliana, nome="Spinning Manhã", capacidade_maxima=20)
        t_spin.equipamentos.set([bike])
        t_func = Turma.objects.create(modalidade=m_func, instrutor=juliana, nome="Funcional Noite", capacidade_maxima=15)
        t_func.equipamentos.set([kettle])
        t_cross = Turma.objects.create(modalidade=m_cross, instrutor=rafael, nome="Cross Avançado", capacidade_maxima=12)
        t_cross.equipamentos.set([kettle, rack])
        t_musc = Turma.objects.create(modalidade=m_musc, instrutor=carlos, nome="Musculação Iniciantes", capacidade_maxima=10)
        t_musc.equipamentos.set([rack, esteira])

        h_spin = Horario.objects.create(turma=t_spin, dia_semana="SEG", hora_inicio=time(7, 0), hora_fim=time(8, 0))
        h_func = Horario.objects.create(turma=t_func, dia_semana="TER", hora_inicio=time(18, 30), hora_fim=time(19, 30))
        h_cross = Horario.objects.create(turma=t_cross, dia_semana="QUA", hora_inicio=time(19, 0), hora_fim=time(20, 0))
        h_musc = Horario.objects.create(turma=t_musc, dia_semana="QUI", hora_inicio=time(9, 0), hora_fim=time(10, 0))

        a_hoje = Aula.objects.create(turma=t_spin, horario=h_spin, data=hoje, status="REALIZADA")
        a_ontem = Aula.objects.create(turma=t_func, horario=h_func, data=hoje - timedelta(days=1), status="REALIZADA")
        Aula.objects.create(turma=t_cross, horario=h_cross, data=hoje + timedelta(days=1), status="AGENDADA")
        Aula.objects.create(turma=t_musc, horario=h_musc, data=hoje + timedelta(days=2), status="AGENDADA")
        Aula.objects.create(turma=t_spin, horario=h_spin, data=hoje + timedelta(days=7), status="AGENDADA")

        # Endereco -> Aluno
        dados_alunos = [
            ("Bruno Costa", "111.222.333-44", date(2005, 3, 12), "bruno@email.com", ("Rua das Flores, 10", "Centro", "Várzea Grande", "MT")),
            ("Mariana Silva", "222.333.444-55", date(2000, 7, 25), "mariana@email.com", ("Av. do CPA, 200", "CPA I", "Cuiabá", "MT")),
            ("Pedro Santos", "333.444.555-66", date(1998, 11, 5), "pedro@email.com", ("Rua Pres. Kennedy, 30", "Cristo Rei", "Várzea Grande", "MT")),
            ("Larissa Pereira", "444.555.666-77", date(2003, 1, 18), "larissa@email.com", ("Rua 13 de Junho, 45", "Porto", "Cuiabá", "MT")),
            ("Gabriel Martins", "555.666.777-88", date(1995, 9, 30), "gabriel@email.com", ("Av. Couto Magalhães, 500", "Centro Norte", "Várzea Grande", "MT")),
        ]
        alunos = []
        for nome, cpf, nasc, email, (log, bairro, cidade, uf) in dados_alunos:
            end = Endereco.objects.create(logradouro=log, bairro=bairro, cidade=cidade, estado=uf)
            alunos.append(Aluno.objects.create(nome=nome, cpf=cpf, data_nascimento=nasc, email=email, endereco=end))

        # Plano -> Matricula -> Pagamento
        mensal = Plano.objects.create(nome="Mensal", valor_mensal=Decimal("99.90"), duracao_meses=1)
        trimestral = Plano.objects.create(nome="Trimestral", valor_mensal=Decimal("89.90"), duracao_meses=3)
        anual = Plano.objects.create(nome="Anual", valor_mensal=Decimal("74.90"), duracao_meses=12)

        for i, (aluno, plano) in enumerate(zip(alunos, [mensal, trimestral, anual, mensal, trimestral])):
            inicio = hoje - timedelta(days=20)
            mat = Matricula.objects.create(aluno=aluno, plano=plano, data_inicio=inicio,
                                           data_fim=inicio + timedelta(days=30 * plano.duracao_meses), status="ATIVA")
            Pagamento.objects.create(matricula=mat, valor=plano.valor_mensal, data_pagamento=hoje - timedelta(days=i),
                                     status="PENDENTE" if i == 3 else "PAGO")

        # Presenca (Aluno + Aula)
        for i, aluno in enumerate(alunos):
            Presenca.objects.create(aula=a_hoje, aluno=aluno, presente=i != 4)
        for aluno in alunos[:3]:
            Presenca.objects.create(aula=a_ontem, aluno=aluno, presente=True)

        # AvaliacaoFisica (Aluno + Instrutor)
        AvaliacaoFisica.objects.create(aluno=alunos[0], instrutor=carlos, data_avaliacao=hoje - timedelta(days=15),
                                       peso=Decimal("78.5"), altura=Decimal("1.78"))
        AvaliacaoFisica.objects.create(aluno=alunos[1], instrutor=carlos, data_avaliacao=hoje - timedelta(days=7),
                                       peso=Decimal("64.0"), altura=Decimal("1.65"))
        AvaliacaoFisica.objects.create(aluno=alunos[2], instrutor=rafael, data_avaliacao=hoje - timedelta(days=3),
                                       peso=Decimal("85.2"), altura=Decimal("1.82"))

        self.stdout.write(self.style.SUCCESS("Dados de exemplo criados com sucesso!"))
