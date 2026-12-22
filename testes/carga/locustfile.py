import os
import random

from locust import HttpUser, between, task

# Conta usada só no teste local (criada pelo comando do README).
USUARIO = os.environ.get('CARGA_USUARIO', 'carga@tevejo.local')
SENHA = os.environ.get('CARGA_SENHA', 'CargaLocal@2026')


class Visitante(HttpUser):
    """Pessoa sem login navegando pelas páginas públicas do TeVejo."""

    weight = 3
    wait_time = between(1, 3)

    def on_start(self):
        resposta = self.client.get('/api/comunidades/', name='/api/comunidades/')
        self.comunidades = [c['id'] for c in resposta.json()] if resposta.ok else []

    @task(3)
    def listar_comunidades(self):
        self.client.get('/api/comunidades/', name='/api/comunidades/')

    @task(3)
    def ver_postagens_de_uma_comunidade(self):
        if self.comunidades:
            pk = random.choice(self.comunidades)
            self.client.get(f'/api/comunidades/{pk}/postagens/', name='/api/comunidades/[id]/postagens/')

    @task(3)
    def listar_conteudos_educacionais(self):
        self.client.get('/api/conteudos/conteudo-educacional/', name='/api/conteudos/conteudo-educacional/')


class ConviventeLogado(HttpUser):
    """Convivente que entra uma vez e depois usa as telas que exigem login."""

    weight = 1
    wait_time = between(1, 3)

    def on_start(self):
        resposta = self.client.post('/api/usuarios/login/', json={'email': USUARIO, 'password': SENHA},
                                    name='/api/usuarios/login/')
        if resposta.ok:
            self.client.headers['Authorization'] = f"Bearer {resposta.json()['access']}"

    @task(2)
    def ver_meus_dados(self):
        self.client.get('/api/usuarios/me/', name='/api/usuarios/me/')

    @task(2)
    def ver_minhas_comunidades(self):
        self.client.get('/api/comunidades/minhas/', name='/api/comunidades/minhas/')

    @task(1)
    def listar_comunidades(self):
        self.client.get('/api/comunidades/', name='/api/comunidades/')

    @task(1)
    def ver_encontros(self):
        self.client.get('/api/comunidades/encontros/', name='/api/comunidades/encontros/')
