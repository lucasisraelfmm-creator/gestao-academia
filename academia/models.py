"""
Models do Sistema de Gestão de Academia.

As 15 classes seguem o Diagrama de Classes do documento "Gestão de Academia"
(IFMT - Campus Várzea Grande):

 1. Cargo            6. Turma          11. Plano
 2. Funcionario      7. Horario        12. Matricula
 3. Instrutor        8. Aula           13. Pagamento
 4. Modalidade       9. Endereco       14. Presenca
 5. Equipamento     10. Aluno          15. AvaliacaoFisica
"""
from decimal import Decimal

from django.db import models


DIAS_SEMANA = [
    ("SEG", "Segunda-feira"),
    ("TER", "Terça-feira"),
    ("QUA", "Quarta-feira"),
    ("QUI", "Quinta-feira"),
    ("SEX", "Sexta-feira"),
    ("SAB", "Sábado"),
    ("DOM", "Domingo"),
]

STATUS_MANUTENCAO = [
    ("OK", "Funcionando"),
    ("MANUTENCAO", "Em manutenção"),
    ("QUEBRADO", "Quebrado"),
]

STATUS_AULA = [
    ("AGENDADA", "Agendada"),
    ("REALIZADA", "Realizada"),
    ("CANCELADA", "Cancelada"),
]

STATUS_MATRICULA = [
    ("ATIVA", "Ativa"),
    ("TRANCADA", "Trancada"),
    ("CANCELADA", "Cancelada"),
    ("ENCERRADA", "Encerrada"),
]

STATUS_PAGAMENTO = [
    ("PAGO", "Pago"),
    ("PENDENTE", "Pendente"),
    ("ATRASADO", "Atrasado"),
]


# ---------------------------------------------------------------
# 1. CARGO  (Cargo 1 --- classifica --- 0..* Funcionario)
# ---------------------------------------------------------------
class Cargo(models.Model):
    id_cargo = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=60)

    class Meta:
        verbose_name = "cargo"
        verbose_name_plural = "cargos"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


# ---------------------------------------------------------------
# 2. FUNCIONARIO
# ---------------------------------------------------------------
class Funcionario(models.Model):
    id_funcionario = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=100)
    cpf = models.CharField("CPF", max_length=14, unique=True)
    cargo = models.ForeignKey(Cargo, on_delete=models.PROTECT, related_name="funcionarios",
                              db_column="id_cargo")

    class Meta:
        verbose_name = "funcionário"
        verbose_name_plural = "funcionários"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


# ---------------------------------------------------------------
# 3. INSTRUTOR  (Funcionario 1 --- especializa --- 1 Instrutor)
# ---------------------------------------------------------------
class Instrutor(models.Model):
    id_instrutor = models.AutoField(primary_key=True)
    funcionario = models.OneToOneField(Funcionario, on_delete=models.CASCADE, related_name="instrutor",
                                       db_column="id_funcionario")
    especialidade = models.CharField(max_length=100)
    registro_profissional = models.CharField("registro profissional (CREF)", max_length=30)

    class Meta:
        verbose_name = "instrutor"
        verbose_name_plural = "instrutores"
        ordering = ["funcionario__nome"]

    def __str__(self):
        return self.funcionario.nome


# ---------------------------------------------------------------
# 4. MODALIDADE  (Modalidade 1 --- classifica --- 0..* Turma)
# ---------------------------------------------------------------
class Modalidade(models.Model):
    id_modalidade = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=60)

    class Meta:
        verbose_name = "modalidade"
        verbose_name_plural = "modalidades"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


# ---------------------------------------------------------------
# 5. EQUIPAMENTO
# ---------------------------------------------------------------
class Equipamento(models.Model):
    id_equipamento = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=100)
    tipo = models.CharField(max_length=60)
    status_manutencao = models.CharField("status de manutenção", max_length=12,
                                         choices=STATUS_MANUTENCAO, default="OK")

    class Meta:
        verbose_name = "equipamento"
        verbose_name_plural = "equipamentos"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


# ---------------------------------------------------------------
# 6. TURMA
#    Instrutor 1 --- ministra --- 0..* Turma
#    Turma 0..* --- utiliza --- 0..* Equipamento
# ---------------------------------------------------------------
class Turma(models.Model):
    id_turma = models.AutoField(primary_key=True)
    modalidade = models.ForeignKey(Modalidade, on_delete=models.PROTECT, related_name="turmas",
                                   db_column="id_modalidade")
    instrutor = models.ForeignKey(Instrutor, on_delete=models.PROTECT, related_name="turmas",
                                  db_column="id_instrutor")
    nome = models.CharField(max_length=100)
    capacidade_maxima = models.PositiveIntegerField("capacidade máxima")
    equipamentos = models.ManyToManyField(Equipamento, related_name="turmas", blank=True)

    class Meta:
        verbose_name = "turma"
        verbose_name_plural = "turmas"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


# ---------------------------------------------------------------
# 7. HORARIO  (Turma 1 --- possui --- 0..* Horario)
# ---------------------------------------------------------------
class Horario(models.Model):
    id_horario = models.AutoField(primary_key=True)
    turma = models.ForeignKey(Turma, on_delete=models.CASCADE, related_name="horarios",
                              db_column="id_turma")
    dia_semana = models.CharField("dia da semana", max_length=3, choices=DIAS_SEMANA)
    hora_inicio = models.TimeField("hora de início")
    hora_fim = models.TimeField("hora de fim")

    class Meta:
        verbose_name = "horário"
        verbose_name_plural = "horários"
        ordering = ["dia_semana", "hora_inicio"]

    def __str__(self):
        return f"{self.turma} - {self.get_dia_semana_display()} {self.hora_inicio:%H:%M}-{self.hora_fim:%H:%M}"


# ---------------------------------------------------------------
# 8. AULA
#    Turma 1 --- gera --- 0..* Aula
#    Horario 1 --- define --- 0..* Aula
# ---------------------------------------------------------------
class Aula(models.Model):
    id_aula = models.AutoField(primary_key=True)
    turma = models.ForeignKey(Turma, on_delete=models.CASCADE, related_name="aulas",
                              db_column="id_turma")
    horario = models.ForeignKey(Horario, on_delete=models.PROTECT, related_name="aulas",
                                db_column="id_horario")
    data = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_AULA, default="AGENDADA")

    class Meta:
        verbose_name = "aula"
        verbose_name_plural = "aulas"
        ordering = ["-data"]

    def __str__(self):
        return f"{self.turma} - {self.data:%d/%m/%Y}"


# ---------------------------------------------------------------
# 9. ENDERECO  (Aluno 1 --- possui --- 1 Endereco)
# ---------------------------------------------------------------
class Endereco(models.Model):
    id_endereco = models.AutoField(primary_key=True)
    logradouro = models.CharField(max_length=150)
    bairro = models.CharField(max_length=80)
    cidade = models.CharField(max_length=80)
    estado = models.CharField(max_length=2)

    class Meta:
        verbose_name = "endereço"
        verbose_name_plural = "endereços"
        ordering = ["cidade", "bairro"]

    def __str__(self):
        return f"{self.logradouro}, {self.bairro} - {self.cidade}/{self.estado}"


# ---------------------------------------------------------------
# 10. ALUNO
# ---------------------------------------------------------------
class Aluno(models.Model):
    id_aluno = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=100)
    cpf = models.CharField("CPF", max_length=14, unique=True)
    data_nascimento = models.DateField("data de nascimento")
    email = models.EmailField("e-mail")
    endereco = models.OneToOneField(Endereco, on_delete=models.PROTECT, related_name="aluno",
                                    db_column="id_endereco")

    class Meta:
        verbose_name = "aluno"
        verbose_name_plural = "alunos"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


# ---------------------------------------------------------------
# 11. PLANO
# ---------------------------------------------------------------
class Plano(models.Model):
    id_plano = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=60)
    valor_mensal = models.DecimalField("valor mensal", max_digits=8, decimal_places=2)
    duracao_meses = models.PositiveIntegerField("duração (meses)")

    class Meta:
        verbose_name = "plano"
        verbose_name_plural = "planos"
        ordering = ["valor_mensal"]

    def __str__(self):
        return f"{self.nome} (R$ {self.valor_mensal})"


# ---------------------------------------------------------------
# 12. MATRICULA
#     Aluno 1 --- realiza --- 0..* Matricula
#     Plano 1 --- define --- 0..* Matricula
# ---------------------------------------------------------------
class Matricula(models.Model):
    id_matricula = models.AutoField(primary_key=True)
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name="matriculas",
                              db_column="id_aluno")
    plano = models.ForeignKey(Plano, on_delete=models.PROTECT, related_name="matriculas",
                              db_column="id_plano")
    data_inicio = models.DateField("data de início")
    data_fim = models.DateField("data de fim", null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_MATRICULA, default="ATIVA")

    class Meta:
        verbose_name = "matrícula"
        verbose_name_plural = "matrículas"
        ordering = ["-data_inicio"]

    def __str__(self):
        return f"#{self.id_matricula} - {self.aluno} ({self.plano.nome})"


# ---------------------------------------------------------------
# 13. PAGAMENTO  (Matricula 1 --- gera --- 0..* Pagamento)
# ---------------------------------------------------------------
class Pagamento(models.Model):
    id_pagamento = models.AutoField(primary_key=True)
    matricula = models.ForeignKey(Matricula, on_delete=models.CASCADE, related_name="pagamentos",
                                  db_column="id_matricula")
    valor = models.DecimalField(max_digits=8, decimal_places=2)
    data_pagamento = models.DateField("data do pagamento")
    status = models.CharField(max_length=10, choices=STATUS_PAGAMENTO, default="PAGO")

    class Meta:
        verbose_name = "pagamento"
        verbose_name_plural = "pagamentos"
        ordering = ["-data_pagamento"]

    def __str__(self):
        return f"{self.matricula.aluno} - R$ {self.valor}"


# ---------------------------------------------------------------
# 14. PRESENCA
#     Aluno 1 --- marca --- 0..* Presenca
#     Aula 1 --- registra --- 0..* Presenca
# ---------------------------------------------------------------
class Presenca(models.Model):
    id_presenca = models.AutoField(primary_key=True)
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name="presencas",
                             db_column="id_aula")
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name="presencas",
                              db_column="id_aluno")
    presente = models.BooleanField(default=True)

    class Meta:
        verbose_name = "presença"
        verbose_name_plural = "presenças"
        ordering = ["-aula__data"]
        constraints = [
            models.UniqueConstraint(fields=["aula", "aluno"], name="presenca_unica_por_aula"),
        ]

    def __str__(self):
        return f"{self.aluno} - {self.aula}"


# ---------------------------------------------------------------
# 15. AVALIACAOFISICA
#     Aluno 1 --- realiza --- 0..* AvaliacaoFisica
#     Instrutor 1 --- aplica --- 0..* AvaliacaoFisica
# ---------------------------------------------------------------
class AvaliacaoFisica(models.Model):
    id_avaliacao = models.AutoField(primary_key=True)
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name="avaliacoes",
                              db_column="id_aluno")
    instrutor = models.ForeignKey(Instrutor, on_delete=models.PROTECT, related_name="avaliacoes",
                                  db_column="id_instrutor")
    data_avaliacao = models.DateField("data da avaliação")
    peso = models.DecimalField("peso (kg)", max_digits=5, decimal_places=2)
    altura = models.DecimalField("altura (m)", max_digits=3, decimal_places=2)
    imc = models.DecimalField("IMC", max_digits=5, decimal_places=2, blank=True, null=True)

    class Meta:
        verbose_name = "avaliação física"
        verbose_name_plural = "avaliações físicas"
        ordering = ["-data_avaliacao"]

    def save(self, *args, **kwargs):
        # IMC = peso / altura²  (calculado automaticamente)
        if self.peso and self.altura:
            self.imc = (Decimal(self.peso) / (Decimal(self.altura) ** 2)).quantize(Decimal("0.01"))
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.aluno} - {self.data_avaliacao:%d/%m/%Y}"
