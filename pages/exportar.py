"""Execute apenas em uma cópia isolada do backend, via manage.py shell."""
import json
import os
import shutil
from pathlib import Path

from django.conf import settings
from rest_framework.test import APIClient
from comunidades.models import Comunidade, Postagem, ComentarioPostagem, Encontro
from usuarios.models import Usuario

out = Path(os.environ["DEMO_OUT"])
assert settings.DEBUG and settings.DATABASES["default"]["ENGINE"].endswith("sqlite3")
client = APIClient()


def get(path):
    response = client.get("/api/" + path + "/")
    if response.status_code != 200:
        raise RuntimeError((path, response.status_code))
    return response.json()


def ids(relation):
    return list(relation.values_list("pk", flat=True))


users = []
for user in Usuario.objects.order_by("id"):
    if user.has_usable_password() or not user.email.endswith("@exemplo.tevejo.com"):
        raise ValueError("Banco não demonstrativo")
    client.force_authenticate(user)
    profile = get("usuarios/me")
    profile.update(precisa_aceitar_termo=False, mostrar_convite_guia=False)
    users.append(profile)

groups = []
for group in Comunidade.objects.all():
    client.force_authenticate(group.moderador)
    url = f"comunidades/{group.pk}"
    item = get(url)
    item.update(owner=group.moderador_id, members=ids(group.membros),
                mods=ids(group.moderadores), posts=get(url + "/postagens"))
    groups.append(item)

events = get("comunidades/encontros")
for event in events:
    event["going"] = ids(Encontro.objects.get(pk=event["id"]).confirmados)

guides = [dict(g, **get(f"guias/{g['id']}")) for g in get("guias")]
from guias.models import Guia
for draft in Guia.objects.filter(status="rascunho"):
    client.force_authenticate(Usuario.objects.get(pk=draft.curador_id))
    guides.append(get(f"guias/{draft.pk}"))
data = dict(users=users, groups=groups, events=events, guides=guides,
            articles=get("conteudos/conteudo-educacional"), tags=get("conteudos/tags"),
            likes={prefix + str(obj.pk): ids(obj.curtidas)
                   for model, prefix in [(Postagem, 'p'), (ComentarioPostagem, 'c')]
                   for obj in model.objects.all()}, reports=[], serial=100000)
raw = json.dumps(data, ensure_ascii=False).replace('http://testserver/media/', '/media/')
raw = raw.replace('"/media/', '"/TeVejo/media/').replace('"/assets/', '"/TeVejo/assets/')
assert all([users, groups, events, guides, data["articles"]]) and "testserver" not in raw
(out / "demo.json").write_text(raw, encoding="utf8")
shutil.copytree(settings.MEDIA_ROOT, out / "media")
