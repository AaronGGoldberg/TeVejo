from django.db import models
from rest_framework import serializers


class ImagemUrlRelativa(serializers.ImageField):
    """ImageField que devolve a URL relativa ("/media/...").

    O DRF monta a URL absoluta com o Host do pedido, e atrás do nginx esse Host é o
    nome interno do backend (ex.: "https://backend/media/..."): o navegador não abre
    a imagem e o site mostra as iniciais no lugar da foto. A URL relativa funciona em
    qualquer domínio (Azure, servidor próprio, localhost).
    """

    def to_representation(self, value):
        if not value:
            return None
        return value.url


# Para ModelSerializer: os ImageField do model passam a usar a URL relativa.
MAPEAMENTO_IMAGEM_RELATIVA = {
    **serializers.ModelSerializer.serializer_field_mapping,
    models.ImageField: ImagemUrlRelativa,
}
