# Teste de carga com Locust

Simula vários usuários usando a API do TeVejo ao mesmo tempo e mede tempo de resposta, requisições por segundo e falhas. Os resultados e a análise estão em [doc/testes/relatorio-ferramentas-teste.md](../../doc/testes/relatorio-ferramentas-teste.md) (seção 3).

**Rode só no TeVejo local.** Não aponte para o Azure: centenas de usuários simulados podem derrubar o site publicado.

## 1. Preparar o backend

A partir de `src/backend_django`, com o venv do backend ativado:

```bash
python manage.py migrate
python manage.py popular_banco
python manage.py shell -c "from usuarios.models import Convivente; u, _ = Convivente.objects.get_or_create(username='carga', defaults={'email': 'carga@tevejo.local', 'nome': 'Usuario Carga'}); u.set_password('CargaLocal@2026'); u.save()"
python manage.py runserver 8000
```

O último comando antes do `runserver` cria a conta usada pelo convivente simulado. Para usar outra conta, defina as variáveis `CARGA_USUARIO` e `CARGA_SENHA`.

## 2. Instalar o Locust

Num ambiente separado do backend, a partir desta pasta (`testes/carga/`):

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt   # Linux/Mac: .venv/bin/pip
```

## 3. Rodar

Com interface no navegador (abre em http://localhost:8089):

```bash
.venv/Scripts/locust -f locustfile.py --host http://localhost:8000
```

Sem interface, gerando o relatório HTML (as rodadas do relatório):

```bash
.venv/Scripts/locust -f locustfile.py --headless -u 50 -r 5 -t 2m --host http://localhost:8000 --html resultados/relatorio-50-usuarios.html
.venv/Scripts/locust -f locustfile.py --headless -u 150 -r 10 -t 90s --host http://localhost:8000 --html resultados/relatorio-150-usuarios.html
```

`-u` é o número de usuários simultâneos, `-r` quantos entram por segundo e `-t` a duração. A pasta `resultados/` não vai para o repositório.

O login tem limite de 60 tentativas por minuto por IP (`DJANGO_THROTTLE_LOGIN`). Com muitos usuários logados entrando de uma vez, parte dos logins pode receber HTTP 429.
