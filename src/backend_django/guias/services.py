import re
import unicodedata

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import FavoritoGuia, FonteGuia, Guia, PassoGuia, ProgressoRotina


# ---------------------------------------------------------------------------
# Busca em linguagem comum ("Meu filho começou a pular no ônibus")
# ---------------------------------------------------------------------------

# Palavras que aparecem em quase toda descrição e não ajudam a achar o guia.
PALAVRAS_VAZIAS = {
    'a', 'as', 'o', 'os', 'um', 'uma', 'uns', 'umas', 'de', 'da', 'do', 'das', 'dos',
    'e', 'em', 'no', 'na', 'nos', 'nas', 'ao', 'aos', 'com', 'por', 'para', 'pra', 'pro',
    'que', 'se', 'eu', 'ele', 'ela', 'eles', 'elas', 'meu', 'minha', 'meus', 'minhas',
    'seu', 'sua', 'seus', 'suas', 'filho', 'filha', 'filhos', 'filhas', 'crianca',
    'esta', 'estou', 'estao', 'ta', 'tá', 'muito', 'muita', 'agora', 'ficou', 'fica',
    'comecou', 'começou', 'mas', 'mais', 'nao', 'não', 'sim', 'como', 'quando', 'onde',
    'faco', 'faço', 'fazer', 'oque', 'isso', 'esse', 'essa', 'aqui', 'ja', 'já', 'tem',
}

TAMANHO_RADICAL = 4
PESO_FRASES = 3
PESO_TITULO = 2
PESO_RESTO = 1


def normalizar(texto):
    """Minúsculas, sem acentos e só letras/números separados por espaço."""
    sem_acento = unicodedata.normalize('NFKD', texto or '').encode('ascii', 'ignore').decode('ascii')
    return re.sub(r'[^a-z0-9]+', ' ', sem_acento.lower()).strip()


def radicais(texto):
    """Radicais grosseiros (4 primeiras letras): "pulando" e "pular" viram "pula"."""
    vazias = {normalizar(p) for p in PALAVRAS_VAZIAS}
    return {
        palavra[:TAMANHO_RADICAL]
        for palavra in normalizar(texto).split()
        if len(palavra) >= 3 and palavra not in vazias
    }


def pontuar(guia, termos):
    if not termos:
        return 0
    frases = radicais(guia.frases_busca)
    titulo = radicais(guia.titulo)
    resto = radicais(' '.join(
        [guia.resumo] + [f'{p.titulo} {p.texto}' for p in guia.passos.all()]
    ))
    pontos = 0
    for termo in termos:
        if termo in frases:
            pontos += PESO_FRASES
        if termo in titulo:
            pontos += PESO_TITULO
        if termo in resto:
            pontos += PESO_RESTO
    return pontos


class GuiaService:
    @staticmethod
    def buscar(guias, texto):
        """Ordena os guias pela relevância para o texto; descarta os sem relação."""
        termos = radicais(texto)
        if not termos:
            return list(guias)
        pontuados = [(pontuar(g, termos), g) for g in guias]
        relevantes = [(p, g) for p, g in pontuados if p > 0]
        relevantes.sort(key=lambda par: -par[0])  # sort estável mantém a ordem original no empate
        return [g for _, g in relevantes]

    @staticmethod
    def erros_de_publicacao(guia):
        """Regras para um guia ficar visível ao público (CDU-034)."""
        erros = []
        passos = list(guia.passos.all())
        if len(passos) < 2:
            erros.append('O guia precisa de pelo menos 2 cartões.')
        if not guia.fontes.exists():
            erros.append('Inclua pelo menos 1 fonte em "Fontes e revisão".')
        if guia.caminho == Guia.CAMINHO_ACONTECEU:
            if not guia.foco:
                erros.append(
                    'No "Aconteceu agora", diga o foco: risco real, desconforto ou reação das pessoas ao redor.'
                )
            if passos and passos[0].tipo != PassoGuia.TIPO_POR_ONDE_COMECAR:
                erros.append('No "Aconteceu agora", o primeiro cartão deve ser "Por onde começar".')
        if guia.envolve_saude_seguranca and not guia.revisao_profissional:
            erros.append('Guias que envolvem saúde ou segurança precisam de revisão profissional.')
        return erros

    @staticmethod
    @transaction.atomic
    def salvar(guia, dados, passos=None, fontes=None):
        """Grava o guia e substitui a lista inteira de cartões e de fontes (quando enviadas)."""
        for campo, valor in dados.items():
            setattr(guia, campo, valor)
        if guia.caminho != Guia.CAMINHO_ACONTECEU:
            guia.foco = ''
        guia.save()

        if passos is not None:
            guia.passos.all().delete()
            PassoGuia.objects.bulk_create([
                PassoGuia(guia=guia, ordem=i, **passo) for i, passo in enumerate(passos, start=1)
            ])
            # Os ids dos cartões mudaram: o progresso salvo deixa de valer.
            guia.progressos.all().delete()
        if fontes is not None:
            guia.fontes.all().delete()
            FonteGuia.objects.bulk_create([
                FonteGuia(guia=guia, ordem=i, **fonte) for i, fonte in enumerate(fontes, start=1)
            ])

        # A instância pode vir com cartões/fontes pré-carregados (prefetch) da versão anterior.
        getattr(guia, '_prefetched_objects_cache', {}).clear()

        if guia.publicado:
            erros = GuiaService.erros_de_publicacao(guia)
            if erros:
                # Desfaz a transação: um guia publicado não pode ficar fora das regras.
                raise ValidationError({'publicacao': erros})
        return guia

    @staticmethod
    def publicar(guia):
        erros = GuiaService.erros_de_publicacao(guia)
        if erros:
            raise ValidationError({'publicacao': erros})
        guia.status = Guia.STATUS_PUBLICADO
        if not guia.publicado_em:
            guia.publicado_em = timezone.now()
        guia.save(update_fields=['status', 'publicado_em', 'atualizado_em'])
        return guia

    @staticmethod
    def despublicar(guia):
        guia.status = Guia.STATUS_RASCUNHO
        guia.save(update_fields=['status', 'atualizado_em'])
        return guia


class FavoritoService:
    @staticmethod
    def adicionar(usuario, guia):
        FavoritoGuia.objects.get_or_create(usuario=usuario, guia=guia)

    @staticmethod
    def remover(usuario, guia):
        FavoritoGuia.objects.filter(usuario=usuario, guia=guia).delete()


class ProgressoService:
    @staticmethod
    def obter(usuario, guia):
        return ProgressoRotina.objects.filter(usuario=usuario, guia=guia).first()

    @staticmethod
    def salvar(usuario, guia, passos_concluidos, passo_atual):
        if guia.caminho != Guia.CAMINHO_ROTINA:
            raise ValidationError({'erro': 'Só rotinas guardam progresso.'})
        ids_validos = set(guia.passos.values_list('id', flat=True))
        concluidos = sorted({int(i) for i in passos_concluidos})
        invalidos = [i for i in concluidos if i not in ids_validos]
        if invalidos:
            raise ValidationError({'passos_concluidos': 'Há cartões que não são desta rotina.'})
        if passo_atual >= max(len(ids_validos), 1):
            raise ValidationError({'passo_atual': 'Cartão fora da rotina.'})
        progresso, _ = ProgressoRotina.objects.update_or_create(
            usuario=usuario, guia=guia,
            defaults={'passos_concluidos': concluidos, 'passo_atual': passo_atual},
        )
        return progresso
