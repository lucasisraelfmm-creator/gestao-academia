# Gestão de Academia — Python + Django

Sistema web de gerenciamento de academia feito em **Python** com **Django**,
seguindo o Diagrama de Classes do documento *Gestão de Academia* (IFMT – Campus Várzea Grande).

**Disciplina:** Programação Orientada a Objetos II — IFMT Campus Várzea Grande  
**Grupo:** Bruno Emanoel, Davi Filipe, Izadora Araujo, Lucas Israel e Pedro Henrique

📄 Documentação (Diagrama de Classes e DER): [`docs/Gestao_de_Academia.pdf`](docs/Gestao_de_Academia.pdf)

## 🌐 Ver o site

**Demonstração online (abre direto):** https://lucasisraelfmm-creator.github.io/gestao-academia/

A demonstração mostra todas as telas com dados de exemplo, mas não salva cadastros (o GitHub Pages não roda Python).

**Versão completa, com CRUD funcionando, direto pelo GitHub:**

[![Abrir no GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/lucasisraelfmm-creator/gestao-academia?quickstart=1)

Clique no botão acima (precisa estar logado no GitHub). O GitHub liga o site na nuvem,
instala tudo sozinho e abre o sistema no navegador em 1 a 2 minutos, já com dados de exemplo.
Se a aba do site não abrir sozinha, vá na aba **PORTAS** e clique no 🌐 da porta 8000.

## As 15 entidades (Diagrama de Classes)

| # | Classe | Relacionamentos |
|---|--------|-----------------|
| 1 | Cargo | Cargo 1 — *classifica* — N Funcionário |
| 2 | Funcionário | FK id_cargo |
| 3 | Instrutor | Funcionário 1 — *especializa* — 1 Instrutor |
| 4 | Modalidade | Modalidade 1 — *classifica* — N Turma |
| 5 | Turma | FK id_modalidade, id_instrutor (*ministra*) · N:N com Equipamento (*utiliza*) |
| 6 | Horário | Turma 1 — *possui* — N Horário |
| 7 | Aula | Turma 1 — *gera* — N Aula · Horário 1 — *define* — N Aula |
| 8 | Equipamento | usado pelas Turmas |
| 9 | Endereço | Aluno 1 — *possui* — 1 Endereço |
| 10 | Aluno | FK id_endereco |
| 11 | Plano | Plano 1 — *define* — N Matrícula |
| 12 | Matrícula | Aluno 1 — *realiza* — N Matrícula |
| 13 | Pagamento | Matrícula 1 — *gera* — N Pagamento |
| 14 | Presença | Aluno 1 — *marca* — N · Aula 1 — *registra* — N |
| 15 | Avaliação Física | Aluno 1 — *realiza* — N · Instrutor 1 — *aplica* — N (IMC calculado sozinho) |

Cada entidade tem tela de **listar, buscar, cadastrar, editar e excluir** (CRUD),
e há um **painel** com resumo (alunos, matrículas ativas, receita do mês, turmas, próximas aulas etc.).

## Como rodar

**Jeito fácil (Windows):** dê dois cliques em `iniciar.bat`.

**Pelo terminal do VS Code:**

```bash
python -m venv venv
venv\Scripts\activate          # no Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py popular        # cria dados de exemplo
python manage.py runserver
```

Depois abra http://127.0.0.1:8000/

## Testes

```bash
python manage.py test
```

São 14 testes: modelos e relacionamentos do diagrama, IMC automático, todas as telas do CRUD e as operações de cadastrar, listar, editar e excluir.

Para usar o painel administrativo do Django (`/admin`), crie um usuário:

```bash
python manage.py createsuperuser
```

## Estrutura

```
gestao_academia/
├── config/                 # configurações do projeto Django
├── academia/               # app principal
│   ├── models.py           # as 15 classes do diagrama
│   ├── registry.py         # configuração das telas de cada entidade
│   ├── views.py            # painel + CRUD
│   ├── urls.py
│   ├── admin.py
│   ├── management/commands/popular.py   # dados de exemplo
│   ├── templates/academia/ # páginas HTML
│   └── static/academia/style.css
├── docs/                   # PDF com o UML e o DER
├── manage.py
├── requirements.txt
└── iniciar.bat
```
