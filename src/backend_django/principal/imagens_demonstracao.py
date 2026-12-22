"""Associa mídias de IA aos registros identificáveis do popular_banco."""
from collections import Counter
from pathlib import Path

from django.core.files import File
from django.db.models import F, Value
from django.db.models.functions import Concat

from comunidades.models import Comunidade, Encontro
from usuarios.models import Usuario


CATALOGO = Path(__file__).parent / "imagens_demo"

# Nomes das personagens fictícias definidas no gerador.
NOMES_RETRATOS_F = set(
    "Ana Beatriz Carla Daniela Eduarda Fabiana Gabriela Helena Isabela Juliana "
    "Karina Larissa Mariana Natalia Olivia Priscila Renata Sabrina Tatiana Vanessa "
    "Vitoria Yasmin Claudia Rosana Sonia Lucia Adriana Elaine Simone Debora "
    "Marina Fernanda Camila Luciana Patrícia Aline".split()
)

COMUNIDADES = {
    "Famílias Atípicas do Nordeste": ("familias", "camila.souza"),
    "Escola para Todos": ("escola", "patricia.nunes"),
    "Adultos no Espectro": ("adultos", "joao.pereira"),
    "Direitos e Benefícios": ("direitos", "bruno.carvalho"),
    "Terapias e Evidências": ("terapias", "luciana.ribeiro"),
}

ENCONTROS = {
    ("familias", "Piquenique sensorial no parque"): "piquenique",
    ("adultos", "Roda de conversa: trabalho e autonomia"): "roda",
    ("escola", "Oficina: rotina visual na sala de aula"): "oficina",
}


def preencher(objeto, campo, arquivo, simular):
    """Um caminho por registro permite que o fluxo normal de exclusão apague a foto."""
    imagem = getattr(objeto, campo)
    pasta = imagem.field.upload_to
    destino = f"{pasta}demo-ia/{objeto.pk}/{arquivo.name}"

    if imagem and (imagem.name != destino or imagem.storage.exists(destino)):
        return 0
    if not arquivo.is_file():
        raise FileNotFoundError(arquivo)
    if simular:
        return 1

    if not imagem.storage.exists(destino):
        with arquivo.open("rb") as entrada:
            destino = imagem.storage.save(destino, File(entrada))

    setattr(objeto, campo, destino)
    objeto.save(update_fields=[campo])
    return 1


def popular_imagens(nomes_demo, simular=False):
    """Executar dentro da transação do comando. A simulação também preserva a mídia."""
    totais = dict(perfis=0, icones=0, banners=0, encontros=0)
    usuarios = Usuario.objects.select_for_update().filter(
        email=Concat(F("username"), Value("@exemplo.tevejo.com")),
    ).order_by("pk")
    grupos = {
        grupo: sorted((CATALOGO / "perfis" / grupo).glob("*.jpg"))
        for grupo in ("f", "m")
    }
    posicoes = Counter()
    demonstrativos = {}
    for usuario in usuarios:
        if usuario.username not in nomes_demo or usuario.has_usable_password():
            continue
        demonstrativos[usuario.username] = usuario.pk
        grupo = "f" if usuario.nome.partition(" ")[0] in NOMES_RETRATOS_F else "m"
        retratos = grupos[grupo]
        if not retratos:
            raise FileNotFoundError(CATALOGO / "perfis" / grupo)
        arquivo = retratos[posicoes[grupo] % len(retratos)]
        posicoes[grupo] += 1
        totais["perfis"] += preencher(usuario, "foto", arquivo, simular)

    for nome, (tema, moderador) in COMUNIDADES.items():
        if moderador not in demonstrativos:
            continue
        comunidades = Comunidade.objects.select_for_update().filter(
            nome=nome, moderador_id=demonstrativos[moderador]
        )
        for comunidade in comunidades:
            for campo in ("icone", "banner"):
                arquivo = CATALOGO / "comunidades" / f"{tema}-{campo}.jpg"
                totais[campo + "s"] += preencher(comunidade, campo, arquivo, simular)
            encontros = Encontro.objects.select_for_update().filter(
                comunidade=comunidade, criado_por_id=comunidade.moderador_id
            )
            for encontro in encontros:
                capa = ENCONTROS.get((tema, encontro.titulo))
                if capa and encontro.descricao.startswith(("Encontro fictício", "Oficina fictícia")):
                    arquivo = CATALOGO / "encontros" / f"{capa}.jpg"
                    totais["encontros"] += preencher(encontro, "img", arquivo, simular)
    return totais
