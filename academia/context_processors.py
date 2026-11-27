from .registry import menu


def menu_lateral(request):
    return {"menu_grupos": menu()}
