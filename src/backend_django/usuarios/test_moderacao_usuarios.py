"""Denúncia de contas e sanções (restringir/banir) no site inteiro, aplicadas por administradores."""

from datetime import timedelta

from django.conf import settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
from rest_framework_simplejwt.tokens import RefreshToken

from comunidades.models import Comunidade

from .models import Convivente, Curador, DenunciaUsuario, SancaoUsuario, Usuario

SENHA = 'SenhaForte@123'


def convivente(username, **extra):
    return Convivente.objects.create_user(
        username=username, email=f'{username}@tevejo.com', password=SENHA, nome=username.capitalize(),
        termo_versao_aceita=settings.TERMO_CONSENTIMENTO_VERSAO, **extra,
    )


class _Base(APITestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username='adm', email='adm@tevejo.com', password=SENHA, nome='Admin', is_staff=True,
        )
        self.outro_admin = Usuario.objects.create_user(
            username='adm2', email='adm2@tevejo.com', password=SENHA, nome='Admin Dois', is_staff=True,
        )
        self.ana = convivente('ana')
        self.bruno = convivente('bruno')
        self.curador = Curador.objects.create_user(
            username='cura', email='cura@tevejo.com', password=SENHA, nome='Cura', especialidade='Educação',
        )

    def denunciar(self, alvo, **dados):
        return self.client.post(
            reverse('usuarios:denunciar-usuario', args=[alvo.pk]),
            {'motivo': 'Ofensas', 'detalhe': 'Xingou outras pessoas.', **dados}, format='json',
        )

    def sancionar(self, alvo, tipo='banir', motivo='Ofendeu várias pessoas.', **dados):
        return self.client.post(
            reverse('usuarios:aplicar-sancao', args=[alvo.pk]),
            {'tipo': tipo, 'motivo': motivo, **dados}, format='json',
        )

    def login(self, usuario, senha=SENHA):
        return self.client.post(
            reverse('usuarios:login'), {'email': usuario.email, 'password': senha}, format='json',
        )


class DenunciarUsuarioTests(_Base):
    def test_convivente_denuncia_outra_conta(self):
        self.client.force_authenticate(self.ana)

        resposta = self.denunciar(self.bruno)

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        denuncia = DenunciaUsuario.objects.get()
        self.assertEqual(
            (denuncia.denunciante_id, denuncia.alvo_id, denuncia.status), (self.ana.pk, self.bruno.pk, 'pendente'),
        )
        self.assertEqual(denuncia.motivo, 'Ofensas')

    def test_nao_pode_denunciar_a_si_mesmo(self):
        self.client.force_authenticate(self.ana)

        self.assertEqual(self.denunciar(self.ana).status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(DenunciaUsuario.objects.count(), 0)

    def test_denuncia_repetida_enquanto_pendente_e_recusada(self):
        self.client.force_authenticate(self.ana)
        self.denunciar(self.bruno)

        resposta = self.denunciar(self.bruno)

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(DenunciaUsuario.objects.count(), 1)

    def test_motivo_e_obrigatorio(self):
        self.client.force_authenticate(self.ana)

        self.assertEqual(self.denunciar(self.bruno, motivo='').status_code, status.HTTP_400_BAD_REQUEST)

    def test_exige_convivente_logado(self):
        self.assertEqual(self.denunciar(self.bruno).status_code, status.HTTP_401_UNAUTHORIZED)
        self.client.force_authenticate(self.curador)
        self.assertEqual(self.denunciar(self.bruno).status_code, status.HTTP_403_FORBIDDEN)

    def test_conta_inexistente_ou_inativa_da_404(self):
        self.client.force_authenticate(self.ana)
        self.bruno.is_active = False
        self.bruno.save()

        self.assertEqual(self.denunciar(self.bruno).status_code, status.HTTP_404_NOT_FOUND)

    def test_limite_de_denuncias_por_dia(self):
        self.client.force_authenticate(self.ana)
        for i in range(10):
            self.assertEqual(self.denunciar(convivente(f'alvo{i}')).status_code, status.HTTP_201_CREATED)

        resposta = self.denunciar(convivente('alvo-extra'))

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)


class AplicarSancaoTests(_Base):
    def test_so_administrador_aplica_sancao(self):
        for usuario, codigo in [(None, 401), (self.ana, 403), (self.curador, 403)]:
            self.client.force_authenticate(usuario)
            with self.subTest(usuario=usuario):
                self.assertEqual(self.sancionar(self.bruno).status_code, codigo)

    def test_banir_bloqueia_a_conta_e_registra_no_log(self):
        self.client.force_authenticate(self.ana)
        self.denunciar(self.bruno)
        self.client.force_authenticate(self.admin)

        resposta = self.sancionar(self.bruno, motivo='Ofendeu várias pessoas.')

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.bruno.refresh_from_db()
        self.assertFalse(self.bruno.is_active)
        sancao = SancaoUsuario.objects.get()
        self.assertEqual(
            (sancao.tipo, sancao.aplicada_por_id, sancao.motivo), ('banir', self.admin.pk, 'Ofendeu várias pessoas.'),
        )
        self.assertIsNone(sancao.expira_em)
        self.assertEqual(resposta.data['situacao'], 'banida')
        self.assertEqual(resposta.data['sancoes'][0]['aplicada_por'], 'Admin')
        # A denúncia que estava pendente foi analisada.
        denuncia = DenunciaUsuario.objects.get()
        self.assertEqual((denuncia.status, denuncia.analisada_por_id), ('analisada', self.admin.pk))

    def test_banir_derruba_as_sessoes_abertas(self):
        refresh = RefreshToken.for_user(self.bruno)
        self.client.force_authenticate(self.admin)

        self.sancionar(self.bruno)

        self.assertTrue(BlacklistedToken.objects.filter(token__jti=refresh['jti']).exists())

    def test_conta_banida_ve_o_motivo_ao_entrar_mas_so_com_a_senha_certa(self):
        self.client.force_authenticate(self.admin)
        self.sancionar(self.bruno, motivo='Ofendeu várias pessoas.')
        self.client.force_authenticate(None)

        certa = self.login(self.bruno)
        errada = self.login(self.bruno, senha='errada')

        self.assertEqual(certa.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('Ofendeu várias pessoas.', certa.data['conta_suspensa'][0])
        # Senha errada continua com a mensagem genérica (não revela nada sobre a conta).
        self.assertEqual(errada.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertNotIn('conta_suspensa', errada.data)

    def test_conta_banida_some_para_conviventes_mas_o_administrador_ainda_ve(self):
        self.client.force_authenticate(self.admin)
        self.sancionar(self.bruno)
        detalhe = reverse('usuarios:detalhe-perfil', args=[self.bruno.pk])

        self.assertEqual(self.client.get(detalhe).status_code, status.HTTP_200_OK)
        self.client.force_authenticate(self.ana)
        self.assertEqual(self.client.get(detalhe).status_code, status.HTTP_404_NOT_FOUND)

    def test_restringir_deixa_ler_mas_nao_criar_comunidade(self):
        self.client.force_authenticate(self.admin)
        resposta = self.sancionar(self.bruno, tipo='restringir', motivo='Spam repetido.', duracao_dias=7)
        self.assertEqual(resposta.data['situacao'], 'restrita')
        self.client.force_authenticate(None)

        # Entra normalmente...
        self.assertEqual(self.login(self.bruno).status_code, status.HTTP_200_OK)
        self.client.force_authenticate(self.bruno)
        # ...lê...
        self.assertEqual(self.client.get(reverse('comunidades:listar')).status_code, status.HTTP_200_OK)
        # ...mas não cria comunidade.
        criar = self.client.post(reverse('comunidades:criar'), {
            'nome': 'Nova', 'descricao': 'Descrição.', 'categoria': 'Educação e escola',
        })
        self.assertEqual(criar.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('restrita até', criar.data['erro'])
        self.assertIn('Spam repetido.', criar.data['erro'])

    def test_restringir_bloqueia_postagem_e_comentario_em_comunidade(self):
        comunidade = Comunidade.objects.create(nome='Apoio', descricao='d', categoria='Apoio', moderador=self.ana)
        comunidade.membros.add(self.ana, self.bruno)
        self.client.force_authenticate(self.admin)
        self.sancionar(self.bruno, tipo='restringir', motivo='Spam repetido.', duracao_dias=3)
        self.client.force_authenticate(self.bruno)

        resposta = self.client.post(
            reverse('comunidades:postagens', args=[comunidade.pk]),
            {'titulo': 'Oi', 'conteudo': 'Olá'}, format='json',
        )

        self.assertEqual(resposta.status_code, status.HTTP_403_FORBIDDEN)

    def test_restricao_vencida_deixa_de_valer(self):
        self.client.force_authenticate(self.admin)
        self.sancionar(self.bruno, tipo='restringir', motivo='Spam repetido.', duracao_dias=1)
        SancaoUsuario.objects.update(expira_em=timezone.now() - timedelta(minutes=1))
        self.client.force_authenticate(self.bruno)

        criar = self.client.post(reverse('comunidades:criar'), {
            'nome': 'Nova', 'descricao': 'Descrição.', 'categoria': 'Educação e escola',
        })

        self.assertEqual(criar.status_code, status.HTTP_201_CREATED)

    def test_validacoes_da_sancao(self):
        self.client.force_authenticate(self.admin)
        casos = [
            ('motivo curto', dict(motivo='ok')),
            ('restrição sem dias', dict(tipo='restringir')),
            ('dias demais', dict(tipo='restringir', duracao_dias=366)),
            ('tipo inventado', dict(tipo='destruir')),
        ]
        for nome, dados in casos:
            with self.subTest(nome):
                self.assertEqual(self.sancionar(self.bruno, **dados).status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(SancaoUsuario.objects.count(), 0)

    def test_nao_sanciona_a_si_mesmo_nem_outro_administrador(self):
        self.client.force_authenticate(self.admin)

        self.assertEqual(self.sancionar(self.admin).status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(self.sancionar(self.outro_admin).status_code, status.HTTP_400_BAD_REQUEST)

    def test_nao_aplica_duas_sancoes_do_mesmo_tipo_ao_mesmo_tempo(self):
        self.client.force_authenticate(self.admin)
        self.sancionar(self.bruno)
        self.assertEqual(self.sancionar(self.bruno).status_code, status.HTTP_400_BAD_REQUEST)

        self.sancionar(self.ana, tipo='restringir', duracao_dias=2)
        repetida = self.sancionar(self.ana, tipo='restringir', duracao_dias=2)
        self.assertEqual(repetida.status_code, status.HTTP_400_BAD_REQUEST)


class RevogarSancaoTests(_Base):
    def test_revogar_o_banimento_reativa_a_conta_e_mantem_o_log(self):
        self.client.force_authenticate(self.admin)
        self.sancionar(self.bruno)
        sancao = SancaoUsuario.objects.get()

        resposta = self.client.post(
            reverse('usuarios:revogar-sancao', args=[sancao.pk]), {'motivo': 'Foi um engano.'}, format='json',
        )

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.bruno.refresh_from_db()
        self.assertTrue(self.bruno.is_active)
        self.assertEqual(resposta.data['situacao'], 'ativa')
        sancao.refresh_from_db()
        self.assertEqual((sancao.revogada_por_id, sancao.motivo_revogacao), (self.admin.pk, 'Foi um engano.'))
        # O registro continua lá: é o log.
        self.assertEqual(SancaoUsuario.objects.count(), 1)
        self.assertEqual(resposta.data['sancoes'][0]['revogada_por'], 'Admin')
        self.client.force_authenticate(None)
        self.assertEqual(self.login(self.bruno).status_code, status.HTTP_200_OK)

    def test_nao_revoga_duas_vezes_e_so_administrador_revoga(self):
        self.client.force_authenticate(self.admin)
        self.sancionar(self.bruno)
        url = reverse('usuarios:revogar-sancao', args=[SancaoUsuario.objects.get().pk])
        self.client.force_authenticate(self.ana)
        self.assertEqual(self.client.post(url, {}, format='json').status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.post(url, {}, format='json').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.post(url, {}, format='json').status_code, status.HTTP_400_BAD_REQUEST)


class PerfilParaAdministradorTests(_Base):
    def test_administrador_ve_situacao_log_e_denuncias_no_perfil(self):
        self.client.force_authenticate(self.ana)
        self.denunciar(self.bruno, motivo='Spam', detalhe='Mandou propaganda.')
        self.client.force_authenticate(self.admin)
        self.sancionar(self.bruno, tipo='restringir', motivo='Spam repetido.', duracao_dias=5)

        administracao = self.client.get(reverse('usuarios:detalhe-perfil', args=[self.bruno.pk])).data['administracao']

        self.assertEqual(administracao['situacao'], 'restrita')
        self.assertEqual(administracao['sancoes'][0]['motivo'], 'Spam repetido.')
        self.assertEqual(administracao['sancoes'][0]['aplicada_por'], 'Admin')
        self.assertTrue(administracao['sancoes'][0]['ativa'])
        self.assertEqual(administracao['denuncias'][0]['denunciante'], 'Ana')
        self.assertEqual(administracao['denuncias'][0]['detalhe'], 'Mandou propaganda.')

    def test_convivente_nao_ve_a_administracao(self):
        self.client.force_authenticate(self.admin)
        self.sancionar(self.bruno, tipo='restringir', motivo='Spam repetido.', duracao_dias=5)
        self.client.force_authenticate(self.ana)

        dados = self.client.get(reverse('usuarios:detalhe-perfil', args=[self.bruno.pk])).data

        self.assertNotIn('administracao', dados)

    def test_lista_do_administrador_mostra_a_situacao(self):
        self.client.force_authenticate(self.admin)
        self.sancionar(self.bruno)

        itens = {p['id']: p for p in self.client.get(reverse('usuarios:lista-perfis')).data['results']}

        self.assertEqual(itens[self.bruno.pk]['situacao'], 'banida')
        self.assertEqual(itens[self.ana.pk]['situacao'], 'ativa')

    def test_o_usuario_logado_sabe_se_e_administrador(self):
        self.client.force_authenticate(self.admin)
        self.assertTrue(self.client.get(reverse('usuarios:me')).data['is_admin'])
        self.client.force_authenticate(self.ana)
        self.assertFalse(self.client.get(reverse('usuarios:me')).data['is_admin'])
