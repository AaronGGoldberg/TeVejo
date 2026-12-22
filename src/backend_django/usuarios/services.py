"""CDU021 - Excluir Conta e Dados Pessoais (LGPD, art. 18, VI)."""

from django.contrib.auth import get_user_model
from django.db import transaction

USERNAME_REMOVIDO = 'usuario-removido'


class ExclusaoBloqueada(Exception):
    """A conta não pode ser excluída agora (a mensagem vai para o usuário)."""


def usuario_removido():
    """Autor fictício que assume as postagens mantidas de forma anônima.

    É inativo e sem senha utilizável: ninguém consegue entrar com ele.
    """
    Usuario = get_user_model()
    usuario, criado = Usuario.objects.get_or_create(
        username=USERNAME_REMOVIDO,
        defaults={'email': 'removido@tevejo.invalid', 'nome': 'Usuário removido', 'is_active': False},
    )
    if criado:
        usuario.set_unusable_password()
        usuario.save(update_fields=['password'])
    return usuario


def _excluir_comunidades(usuario):
    """Comunidades que o usuário modera são excluídas por completo junto com a conta."""
    from comunidades.models import Comunidade

    arquivos = []
    for comunidade in Comunidade.objects.filter(moderador=usuario):
        # Postagens, comentários, encontros, denúncias e histórico saem em cascata.
        imagens = [comunidade.icone, comunidade.banner]
        imagens += [encontro.img for encontro in comunidade.encontros.all()]
        arquivos += [(imagem.storage, imagem.name) for imagem in imagens if imagem]
        comunidade.delete()

    def apagar_arquivos():
        for storage, nome in arquivos:
            if storage.exists(nome):
                storage.delete(nome)

    # Só depois de confirmar no banco: se a transação falhar, as imagens continuam.
    transaction.on_commit(apagar_arquivos)


def _transferir_conteudos(usuario):
    """Conteúdo educacional não é dado pessoal: passa a outro curador."""
    from conteudos.models import ConteudoEducacional
    from usuarios.models import Curador

    conteudos = ConteudoEducacional.objects.filter(curador_id=usuario.pk)
    if not conteudos.exists():
        return
    outro = Curador.objects.filter(is_active=True).exclude(pk=usuario.pk).order_by('date_joined').first()
    if outro is None:
        raise ExclusaoBloqueada(
            'Você é o único curador e tem conteúdos publicados. '
            'Peça a um administrador para cadastrar outro curador antes de excluir sua conta.'
        )
    conteudos.update(curador=outro)


def _anonimizar_autoria(usuario):
    from comunidades.models import ComentarioPostagem, Postagem

    anonimo = usuario_removido()
    Postagem.objects.filter(autor=usuario).update(autor=anonimo)
    ComentarioPostagem.objects.filter(autor=usuario).update(autor=anonimo)


def excluir_conta(usuario, manter_postagens=False):
    """Exclui a conta e os dados pessoais em uma única transação.

    - Comunidades moderadas pelo usuário são excluídas, com postagens e comentários.
    - Conteúdos de curador passam a outro curador.
    - Com ``manter_postagens``, postagens e comentários ficam com o autor "Usuário removido";
      sem isso, são apagados junto com a conta.
    - Curtidas, participações, denúncias feitas e o aceite do termo saem com a conta.
    - Os tokens JWT deixam de valer porque o usuário não existe mais.
    """
    if usuario.username == USERNAME_REMOVIDO:
        raise ExclusaoBloqueada('Esta conta não pode ser excluída.')

    with transaction.atomic():
        _excluir_comunidades(usuario)
        _transferir_conteudos(usuario)
        if manter_postagens:
            _anonimizar_autoria(usuario)
        foto = usuario.foto.name if usuario.foto else None
        storage = usuario.foto.storage if usuario.foto else None
        usuario.delete()
        if foto:
            # Só depois de confirmar no banco: se a transação falhar, a foto continua.
            transaction.on_commit(lambda: storage.delete(foto))
