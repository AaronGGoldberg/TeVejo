from django import template

register = template.Library()

AREAS = {
    "usuarios": ("Pessoas", "Perfis e contas", "pessoas"),
    "comunidades": ("Comunidades", "Participação e moderação", "comunidades"),
    "conteudos": ("Conteúdos", "Curadoria educacional", "conteudos"),
    "encontros": ("Encontros", "Agenda das comunidades", "encontros"),
    "contato": ("Sobre nós", "Mensagens da equipe", "outros"),
    "seguranca": ("Acesso e segurança", "Permissões e auditoria", "seguranca"),
}


@register.simple_tag
def areas_admin(apps):
    grupos = {}
    for app in apps:
        for model in app["models"]:
            area = app["app_label"]
            if area == "comunidades" and model["object_name"] == "Encontro":
                area = "encontros"
            elif area == "principal" and model["object_name"] == "MensagemSobreNos":
                area = "contato"
            elif area == "guias":
                area = "conteudos"  # Guias e Rotinas Visuais também são curadoria educacional
            elif area in ("auth", "axes", "token_blacklist"):
                area = "seguranca"
            nome, descricao, icone = AREAS.get(area, (app["name"], "", "outros"))
            grupo = grupos.setdefault(area, dict(id=area, nome=nome, descricao=descricao, icone=icone, modelos=[]))
            grupo["modelos"].append(model)
    ordem = [*AREAS, *[area for area in grupos if area not in AREAS]]
    return [grupos[area] for area in ordem if area in grupos]
