"""Gera uma versão estática (demonstração) do site para o GitHub Pages."""
import os, re, shutil, sys
sys.path.insert(0, os.getcwd())
os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
import django
django.setup()
from django.conf import settings
settings.ALLOWED_HOSTS = ["*"]
from django.test import Client
from academia.registry import ENTIDADES

OUT = sys.argv[1]
BASE = "/gestao-academia/"
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)

BANNER = ('<div class="demo-banner">🔎 <strong>Versão de demonstração</strong> no GitHub Pages: navegue por todas as telas. '
          'Para cadastrar, editar e excluir de verdade, rode o projeto Django '
          '(<a href="https://github.com/lucasisraelfmm-creator/gestao-academia" target="_blank">ver código no GitHub</a>).</div>')
SCRIPT = '''<script>
document.querySelectorAll("form").forEach(function(f){
  if (f.classList.contains("busca")) {
    f.addEventListener("submit", function(e){
      e.preventDefault();
      var q = (f.querySelector("input[name=q]").value || "").toLowerCase();
      document.querySelectorAll("tbody tr").forEach(function(tr){
        tr.style.display = tr.textContent.toLowerCase().indexOf(q) >= 0 ? "" : "none";
      });
    });
    return;
  }
  f.addEventListener("submit", function(e){
    e.preventDefault();
    var a = document.createElement("div");
    a.className = "alerta alerta-success";
    a.textContent = "Demonstração: nesta versão do GitHub Pages os dados não são salvos. Rode o projeto Django para usar o CRUD completo.";
    var c = document.querySelector(".conteudo");
    c.insertBefore(a, c.children[1]);
    window.scrollTo(0, 0);
  });
});
</script>'''
CSS = '''<style>
.demo-banner{background:rgba(198,244,50,.1);border:1px solid rgba(198,244,50,.35);color:#e8eaef;
padding:12px 16px;border-radius:10px;margin-bottom:22px;font-size:14px}
.demo-banner a{color:#c6f432;text-decoration:underline}
</style>'''

c = Client()
urls = ["/"]
for slug, cfg in ENTIDADES.items():
    urls += [f"/{slug}/", f"/{slug}/novo/"]
    for obj in cfg["model"].objects.all():
        urls += [f"/{slug}/{obj.pk}/editar/", f"/{slug}/{obj.pk}/excluir/"]

for u in urls:
    r = c.get(u)
    assert r.status_code == 200, (u, r.status_code)
    html = r.content.decode()
    html = re.sub(r'<input type="hidden" name="csrfmiddlewaretoken"[^>]*>', "", html)
    html = re.sub(r'<a href="/admin/"[^>]*>.*?</a>', "", html)
    html = re.sub(r'<p class="menu-grupo">Sistema</p>', "", html)
    html = re.sub(r'(href|src|action)="/(?!/)', rf'\1="{BASE}', html)
    html = html.replace('<main class="conteudo">', '<main class="conteudo">' + BANNER, 1)
    html = html.replace("</head>", CSS + "</head>", 1).replace("</body>", SCRIPT + "</body>", 1)
    path = os.path.join(OUT, u.strip("/"), "index.html") if u != "/" else os.path.join(OUT, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(html)

shutil.copytree("academia/static", os.path.join(OUT, "static"))
open(os.path.join(OUT, ".nojekyll"), "w").close()
print(len(urls), "páginas geradas")
