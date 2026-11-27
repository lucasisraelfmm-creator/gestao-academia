from django.contrib import admin

from .registry import ENTIDADES

admin.site.site_header = "Gestão de Academia"
admin.site.site_title = "Gestão de Academia"

for cfg in ENTIDADES.values():
    model = cfg["model"]
    m2m = {f.name for f in model._meta.many_to_many}
    colunas = [c for c in cfg["colunas"] if c not in m2m][:4]
    admin.site.register(model, list_display=["__str__"] + colunas,
                        search_fields=cfg["busca"], filter_horizontal=list(m2m))
