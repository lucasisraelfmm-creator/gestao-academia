from django.urls import path

from . import views

urlpatterns = [
    path("", views.painel, name="painel"),
    path("<slug:slug>/", views.listar, name="listar"),
    path("<slug:slug>/novo/", views.formulario, name="novo"),
    path("<slug:slug>/<int:pk>/editar/", views.formulario, name="editar"),
    path("<slug:slug>/<int:pk>/excluir/", views.excluir, name="excluir"),
]
