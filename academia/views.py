from datetime import date

from django import forms
from django.contrib import messages
from django.db.models import ProtectedError, Q, Sum
from django.forms import modelform_factory
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .models import (Aluno, Aula, Equipamento, Horario, Instrutor,
                     Matricula, Pagamento, Presenca, Turma)
from .registry import ENTIDADES


def _config(slug):
    if slug not in ENTIDADES:
        raise Http404("Entidade não encontrada")
    return ENTIDADES[slug]


def _form_class(model):
    """Cria um formulário automático para o model, com widgets de data/hora."""
    campos = [f.name for f in model._meta.fields if not f.primary_key and f.name != "imc"]
    campos += [f.name for f in model._meta.many_to_many]

    def widget(field, **kwargs):
        tipo = field.get_internal_type()
        if tipo == "DateField":
            return forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
        if tipo == "TimeField":
            return forms.TimeInput(attrs={"type": "time"}, format="%H:%M")
        if tipo == "TextField":
            return forms.Textarea(attrs={"rows": 3})
        return None

    widgets = {}
    for f in model._meta.fields:
        w = widget(f)
        if w is not None:
            widgets[f.name] = w
    for f in model._meta.many_to_many:
        widgets[f.name] = forms.CheckboxSelectMultiple
    Base = modelform_factory(model, fields=campos, widgets=widgets)

    class Form(Base):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            for campo in self.fields.values():
                if hasattr(campo, "empty_label") and campo.empty_label is not None:
                    campo.empty_label = "Selecione..."
                elif isinstance(campo, forms.TypedChoiceField) and campo.choices and campo.choices[0][0] == "":
                    campo.choices = [("", "Selecione...")] + list(campo.choices)[1:]

    return Form


def model_field_is_m2m(obj, campo):
    return any(f.name == campo for f in obj._meta.many_to_many)


def _valor(obj, campo):
    """Pega o valor de um campo já formatado para exibir na tabela."""
    if hasattr(obj, f"get_{campo}_display"):
        return getattr(obj, f"get_{campo}_display")()
    if model_field_is_m2m(obj, campo):
        nomes = [str(x) for x in getattr(obj, campo).all()]
        return ", ".join(nomes) if nomes else "—"
    valor = getattr(obj, campo)
    if isinstance(valor, bool):
        return "Sim" if valor else "Não"
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    if hasattr(valor, "strftime"):
        return valor.strftime("%H:%M")
    if valor in (None, ""):
        return "—"
    return valor


# ---------------- Painel inicial ----------------

def painel(request):
    hoje = date.today()
    contexto = {
        "total_alunos": Aluno.objects.count(),
        "matriculas_ativas": Matricula.objects.filter(status="ATIVA").count(),
        "total_instrutores": Instrutor.objects.count(),
        "total_turmas": Turma.objects.count(),
        "receita_mes": Pagamento.objects.filter(
            status="PAGO", data_pagamento__year=hoje.year, data_pagamento__month=hoje.month
        ).aggregate(t=Sum("valor"))["t"] or 0,
        "pagamentos_pendentes": Pagamento.objects.exclude(status="PAGO").count(),
        "equip_manutencao": Equipamento.objects.exclude(status_manutencao="OK").count(),
        "presencas_hoje": Presenca.objects.filter(aula__data=hoje, presente=True).count(),
        "proximas_aulas": Aula.objects.filter(data__gte=hoje, status="AGENDADA")
                              .select_related("turma", "horario").order_by("data")[:5],
        "horarios": Horario.objects.select_related("turma__instrutor__funcionario")[:6],
    }
    return render(request, "academia/painel.html", contexto)


# ---------------- CRUD genérico ----------------

def listar(request, slug):
    cfg = _config(slug)
    model = cfg["model"]
    qs = model.objects.all()

    busca = request.GET.get("q", "").strip()
    if busca:
        filtro = Q()
        for campo in cfg["busca"]:
            filtro |= Q(**{f"{campo}__icontains": busca})
        qs = qs.filter(filtro)

    colunas = cfg["colunas"]
    cabecalhos = [model._meta.get_field(c).verbose_name.capitalize() for c in colunas]
    linhas = [{"pk": obj.pk, "valores": [_valor(obj, c) for c in colunas]} for obj in qs]

    return render(request, "academia/lista.html", {
        "slug": slug, "cfg": cfg, "titulo": model._meta.verbose_name_plural.capitalize(),
        "singular": model._meta.verbose_name, "cabecalhos": cabecalhos,
        "linhas": linhas, "busca": busca, "total": len(linhas),
    })


def formulario(request, slug, pk=None):
    cfg = _config(slug)
    model = cfg["model"]
    obj = get_object_or_404(model, pk=pk) if pk else None
    Form = _form_class(model)

    if request.method == "POST":
        form = Form(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, f"{model._meta.verbose_name.capitalize()} salvo(a) com sucesso!")
            return redirect("listar", slug=slug)
    else:
        form = Form(instance=obj)

    return render(request, "academia/form.html", {
        "slug": slug, "cfg": cfg, "form": form, "obj": obj,
        "titulo": ("Editar " if obj else "Cadastrar ") + model._meta.verbose_name,
        "voltar": model._meta.verbose_name_plural.capitalize(),
    })


def excluir(request, slug, pk):
    cfg = _config(slug)
    model = cfg["model"]
    obj = get_object_or_404(model, pk=pk)

    if request.method == "POST":
        try:
            obj.delete()
            messages.success(request, "Registro excluído.")
        except ProtectedError:
            messages.error(request, "Não dá para excluir: existem outros registros ligados a este.")
        return redirect("listar", slug=slug)

    return render(request, "academia/excluir.html", {
        "slug": slug, "cfg": cfg, "obj": obj,
        "singular": model._meta.verbose_name,
    })
