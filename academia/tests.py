"""
Testes do Sistema de Gestão de Academia.
Rode com:  python manage.py test
"""
from datetime import date, time
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import (Aluno, Aula, AvaliacaoFisica, Cargo, Endereco,
                     Equipamento, Funcionario, Horario, Instrutor, Matricula,
                     Modalidade, Pagamento, Plano, Presenca, Turma)
from .registry import ENTIDADES


class BaseDados(TestCase):
    """Cria um conjunto mínimo de dados com as 15 entidades."""

    @classmethod
    def setUpTestData(cls):
        cls.cargo = Cargo.objects.create(nome="Instrutor")
        cls.funcionario = Funcionario.objects.create(nome="Carlos", cpf="000.000.000-01", cargo=cls.cargo)
        cls.instrutor = Instrutor.objects.create(funcionario=cls.funcionario, especialidade="Musculação",
                                                 registro_profissional="012345-G/MT")
        cls.modalidade = Modalidade.objects.create(nome="Spinning")
        cls.equipamento = Equipamento.objects.create(nome="Bike", tipo="Cardio")
        cls.turma = Turma.objects.create(modalidade=cls.modalidade, instrutor=cls.instrutor,
                                         nome="Spinning Manhã", capacidade_maxima=20)
        cls.turma.equipamentos.add(cls.equipamento)
        cls.horario = Horario.objects.create(turma=cls.turma, dia_semana="SEG",
                                             hora_inicio=time(7, 0), hora_fim=time(8, 0))
        cls.aula = Aula.objects.create(turma=cls.turma, horario=cls.horario, data=date(2026, 11, 30))
        cls.endereco = Endereco.objects.create(logradouro="Rua A, 10", bairro="Centro",
                                               cidade="Várzea Grande", estado="MT")
        cls.aluno = Aluno.objects.create(nome="Bruno", cpf="111.111.111-11", data_nascimento=date(2005, 1, 1),
                                         email="bruno@email.com", endereco=cls.endereco)
        cls.plano = Plano.objects.create(nome="Mensal", valor_mensal=Decimal("99.90"), duracao_meses=1)
        cls.matricula = Matricula.objects.create(aluno=cls.aluno, plano=cls.plano, data_inicio=date(2026, 11, 1))
        cls.pagamento = Pagamento.objects.create(matricula=cls.matricula, valor=Decimal("99.90"),
                                                 data_pagamento=date(2026, 11, 1))
        cls.presenca = Presenca.objects.create(aula=cls.aula, aluno=cls.aluno)
        cls.avaliacao = AvaliacaoFisica.objects.create(aluno=cls.aluno, instrutor=cls.instrutor,
                                                       data_avaliacao=date(2026, 11, 10),
                                                       peso=Decimal("80"), altura=Decimal("1.80"))


class ModelosTest(BaseDados):
    def test_sao_15_entidades(self):
        self.assertEqual(len(ENTIDADES), 15)

    def test_imc_calculado_automaticamente(self):
        # 80 / 1,80² = 24,69
        self.assertEqual(self.avaliacao.imc, Decimal("24.69"))

    def test_relacionamentos_do_diagrama(self):
        self.assertEqual(self.funcionario.cargo, self.cargo)              # Cargo classifica Funcionario
        self.assertEqual(self.funcionario.instrutor, self.instrutor)      # Funcionario especializa Instrutor
        self.assertIn(self.turma, self.modalidade.turmas.all())           # Modalidade classifica Turma
        self.assertIn(self.turma, self.instrutor.turmas.all())            # Instrutor ministra Turma
        self.assertIn(self.equipamento, self.turma.equipamentos.all())    # Turma utiliza Equipamento
        self.assertIn(self.horario, self.turma.horarios.all())            # Turma possui Horario
        self.assertIn(self.aula, self.turma.aulas.all())                  # Turma gera Aula
        self.assertIn(self.aula, self.horario.aulas.all())                # Horario define Aula
        self.assertEqual(self.endereco.aluno, self.aluno)                 # Aluno possui Endereco
        self.assertIn(self.matricula, self.aluno.matriculas.all())        # Aluno realiza Matricula
        self.assertIn(self.matricula, self.plano.matriculas.all())        # Plano define Matricula
        self.assertIn(self.pagamento, self.matricula.pagamentos.all())    # Matricula gera Pagamento
        self.assertIn(self.presenca, self.aluno.presencas.all())          # Aluno marca Presenca
        self.assertIn(self.presenca, self.aula.presencas.all())           # Aula registra Presenca
        self.assertIn(self.avaliacao, self.instrutor.avaliacoes.all())    # Instrutor aplica Avaliacao

    def test_str_dos_modelos(self):
        self.assertEqual(str(self.aluno), "Bruno")
        self.assertEqual(str(self.instrutor), "Carlos")
        self.assertIn("Várzea Grande/MT", str(self.endereco))


class PaginasTest(BaseDados):
    def test_painel_abre(self):
        resp = self.client.get(reverse("painel"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Painel")

    def test_todas_as_telas_do_crud_abrem(self):
        for slug, cfg in ENTIDADES.items():
            pk = cfg["model"].objects.first().pk
            for url in (reverse("listar", args=[slug]),
                        reverse("novo", args=[slug]),
                        reverse("editar", args=[slug, pk]),
                        reverse("excluir", args=[slug, pk])):
                with self.subTest(url=url):
                    self.assertEqual(self.client.get(url).status_code, 200)

    def test_busca(self):
        resp = self.client.get(reverse("listar", args=["alunos"]), {"q": "Bru"})
        self.assertContains(resp, "Bruno")


class CrudTest(BaseDados):
    def test_create(self):
        resp = self.client.post(reverse("novo", args=["modalidades"]), {"nome": "Funcional"})
        self.assertRedirects(resp, reverse("listar", args=["modalidades"]))
        self.assertTrue(Modalidade.objects.filter(nome="Funcional").exists())

    def test_read(self):
        resp = self.client.get(reverse("listar", args=["turmas"]))
        self.assertContains(resp, "Spinning Manhã")
        self.assertContains(resp, "Bike")

    def test_update(self):
        resp = self.client.post(reverse("editar", args=["turmas", self.turma.pk]), {
            "modalidade": self.modalidade.pk, "instrutor": self.instrutor.pk,
            "nome": "Spinning Noite", "capacidade_maxima": 25, "equipamentos": [self.equipamento.pk],
        })
        self.assertRedirects(resp, reverse("listar", args=["turmas"]))
        self.turma.refresh_from_db()
        self.assertEqual(self.turma.nome, "Spinning Noite")
        self.assertEqual(self.turma.capacidade_maxima, 25)

    def test_delete(self):
        resp = self.client.post(reverse("excluir", args=["pagamentos", self.pagamento.pk]))
        self.assertRedirects(resp, reverse("listar", args=["pagamentos"]))
        self.assertFalse(Pagamento.objects.filter(pk=self.pagamento.pk).exists())

    def test_nao_exclui_registro_protegido(self):
        # Cargo tem funcionário ligado, então não pode ser excluído
        self.client.post(reverse("excluir", args=["cargos", self.cargo.pk]))
        self.assertTrue(Cargo.objects.filter(pk=self.cargo.pk).exists())

    def test_formulario_invalido_nao_salva(self):
        total = Aluno.objects.count()
        resp = self.client.post(reverse("novo", args=["alunos"]), {"nome": ""})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Aluno.objects.count(), total)

    def test_presenca_duplicada_bloqueada(self):
        resp = self.client.post(reverse("novo", args=["presencas"]),
                                {"aula": self.aula.pk, "aluno": self.aluno.pk, "presente": "on"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Presenca.objects.filter(aula=self.aula, aluno=self.aluno).count(), 1)
