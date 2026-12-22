import random
import unicodedata
from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from comunidades.models import (
    Comunidade,
    ComentarioPostagem,
    Encontro,
    Postagem,
)
from conteudos.models import ConteudoEducacional, Tags
from principal.conteudos_curados import CONTEUDOS_CURADOS
from principal.guias_demonstracao import criar_guias_demonstracao
from principal.imagens_demonstracao import popular_imagens
from usuarios.models import Convivente, Curador


# ============================================================
# CONFIGURAÇÕES
# ============================================================

TOTAL_CURADORES = 40
TOTAL_CONVIVENTES = 100
SEMENTE = 42

TAGS = [
    "Artigo",
    "Vídeo",
    "Cartilha",
    "Guia prático",
    "Direitos",
    "Terapias",
    "Escola",
    "Sensorial",
]

# Todos os perfis gerados são fictícios.
# Não possuem senha utilizável nem representam profissionais reais.


# ============================================================
# USUÁRIOS PRINCIPAIS
# ============================================================

# username, nome, especialidade, biografia
CURADORES = [
    (
        "marina.albuquerque",
        "Marina Albuquerque",
        "Psicologia do desenvolvimento",
        "Perfil fictício de psicóloga dedicada à orientação de famílias.",
    ),
    (
        "rafael.tavares",
        "Rafael Tavares",
        "Educação inclusiva",
        "Perfil fictício de professor interessado em inclusão escolar.",
    ),
    (
        "fernanda.lopes",
        "Fernanda Lopes",
        "Fonoaudiologia",
        "Perfil fictício de profissional da comunicação alternativa.",
    ),
    (
        "henrique.matos",
        "Henrique Matos",
        "Neuropediatria",
        "Perfil fictício de profissional dedicado ao desenvolvimento infantil.",
    ),
]

# username, nome, biografia
CONVIVENTES = [
    (
        "camila.souza",
        "Camila Souza",
        "Mãe do Pedro. Aprendendo um pouquinho a cada dia.",
    ),
    (
        "joao.pereira",
        "João Pereira",
        "Autista adulto, programador e fã de tecnologia.",
    ),
    (
        "luciana.ribeiro",
        "Luciana Ribeiro",
        "Mãe da Alice e do Davi. Compartilhando experiências.",
    ),
    (
        "bruno.carvalho",
        "Bruno Carvalho",
        "Pai atípico em busca de informação e apoio.",
    ),
    (
        "patricia.nunes",
        "Patrícia Nunes",
        "Professora interessada em educação inclusiva.",
    ),
    (
        "thiago.lima",
        "Thiago Lima",
        "Autista, estudante de design e apaixonado por tipografia.",
    ),
    (
        "aline.moreira",
        "Aline Moreira",
        "Irmã de pessoa autista, aqui para aprender e ajudar.",
    ),
    (
        "marcos.dias",
        "Marcos Dias",
        "Avô que gosta de compartilhar experiências familiares.",
    ),
]


# ============================================================
# DADOS PARA GERAÇÃO DE USUÁRIOS
# ============================================================

NOMES = [
    "Ana", "Beatriz", "Carla", "Daniela", "Eduarda",
    "Fabiana", "Gabriela", "Helena", "Isabela", "Juliana",
    "Karina", "Larissa", "Mariana", "Natalia", "Olivia",
    "Priscila", "Renata", "Sabrina", "Tatiana", "Vanessa",
    "Vitoria", "Yasmin", "Claudia", "Rosana", "Sonia",
    "Lucia", "Adriana", "Elaine", "Simone", "Debora",
    "Andre", "Bernardo", "Caio", "Diego", "Eduardo",
    "Felipe", "Gustavo", "Henrique", "Igor", "Jorge",
    "Leonardo", "Mateus", "Nelson", "Otavio", "Paulo",
    "Rodrigo", "Sergio", "Tiago", "Vinicius", "Wagner",
    "Alexandre", "Fabio", "Gilberto", "Ricardo", "Samuel",
    "Davi", "Lucas", "Pedro", "Rafael",
]

SOBRENOMES = [
    "Almeida", "Barbosa", "Cardoso", "Correia", "Costa",
    "Cunha", "Duarte", "Farias", "Freitas", "Gomes",
    "Guimaraes", "Lacerda", "Macedo", "Medeiros",
    "Monteiro", "Nascimento", "Oliveira", "Pacheco",
    "Ramos", "Rocha", "Santana", "Teixeira", "Torres",
    "Vasconcelos", "Viana", "Araujo", "Batista",
    "Campos", "Dantas", "Fernandes", "Goncalves",
    "Machado", "Martins", "Mendes", "Miranda",
    "Moura", "Pinto", "Queiroz", "Ribeiro", "Siqueira",
]

ESPECIALIDADES = [
    "Psicologia comportamental",
    "Terapia ocupacional",
    "Pedagogia",
    "Psicopedagogia",
    "Neuropsicologia",
    "Psiquiatria",
    "Nutrição",
    "Musicoterapia",
    "Fisioterapia",
    "Assistência social",
    "Direitos da pessoa com deficiência",
    "Educação física adaptada",
    "Fonoaudiologia",
    "Integração sensorial",
    "Enfermagem",
    "Psicologia escolar",
]

BIOS_CONVIVENTES = [
    "Familiar de pessoa autista, aprendendo todos os dias.",
    "Autista adulto interessado em compartilhar experiências.",
    "Estudante interessado em inclusão e acessibilidade.",
    "Professor que busca uma educação mais inclusiva.",
    "Cuidador interessado em construir uma rede de apoio.",
    "Pessoa interessada em trocar experiências sobre o TEA.",
]

BIOS_CURADORES = [
    "Perfil fictício dedicado à divulgação de informação acessível.",
    "Perfil demonstrativo interessado em conhecimento e inclusão.",
    "Perfil fictício voltado à orientação de famílias e escolas.",
]


# ============================================================
# CONTEÚDOS EDUCACIONAIS
# ============================================================

# título, fonte, username do curador, tags, descrição
CONTEUDOS = [
    (
        "Sinais precoces do autismo",
        "Material demonstrativo",
        "henrique.matos",
        ["Artigo", "Guia prático"],
        "Introdução aos sinais do desenvolvimento que podem justificar uma avaliação profissional.",
    ),
    (
        "Seletividade alimentar e TEA",
        "Material demonstrativo",
        "marina.albuquerque",
        ["Artigo", "Sensorial"],
        "Discussão introdutória sobre alimentação e sensibilidade sensorial.",
    ),
    (
        "Comunicação alternativa",
        "Material demonstrativo",
        "fernanda.lopes",
        ["Vídeo", "Terapias"],
        "Apresentação de cartões, pranchas e outras formas de comunicação.",
    ),
    (
        "Direitos na inclusão escolar",
        "Material demonstrativo",
        "rafael.tavares",
        ["Cartilha", "Direitos", "Escola"],
        "Resumo introdutório sobre acessibilidade e inclusão escolar.",
    ),
    (
        "Crises sensoriais e acolhimento",
        "Material demonstrativo",
        "marina.albuquerque",
        ["Sensorial", "Guia prático"],
        "Orientações gerais sobre acolhimento e redução de estímulos.",
    ),
    (
        "Autismo na vida adulta",
        "Material demonstrativo",
        "henrique.matos",
        ["Artigo"],
        "Discussão sobre diagnóstico tardio e experiências de adultos autistas.",
    ),
    (
        "Como organizar uma rotina visual",
        "Material demonstrativo",
        "rafael.tavares",
        ["Guia prático", "Escola"],
        "Exemplos de organização visual de atividades cotidianas.",
    ),
]

# título, tags, descrição
CONTEUDOS_EXTRAS = [
    (
        "Avaliação diagnóstica do TEA",
        ["Guia prático"],
        "Introdução às etapas de avaliação multiprofissional.",
    ),
    (
        "Terapia ocupacional e autonomia",
        ["Terapias", "Artigo"],
        "Exemplos de atividades relacionadas à autonomia cotidiana.",
    ),
    (
        "Sensibilidade a sons e luzes",
        ["Sensorial", "Vídeo"],
        "Apresentação das diferenças de processamento sensorial.",
    ),
    (
        "Acompanhante especializado na escola",
        ["Direitos", "Escola"],
        "Discussão introdutória sobre apoio e acessibilidade escolar.",
    ),
    (
        "Brincadeiras e desenvolvimento",
        ["Guia prático"],
        "Ideias de atividades lúdicas para compartilhar em família.",
    ),
    (
        "Sono e autismo",
        ["Artigo"],
        "Discussão geral sobre rotina e hábitos relacionados ao sono.",
    ),
    (
        "Entrevista de emprego e autismo",
        ["Guia prático"],
        "Dicas de preparação para processos seletivos.",
    ),
    (
        "Mitos e verdades sobre autismo",
        ["Artigo", "Cartilha"],
        "Apresentação de dúvidas comuns sobre o espectro autista.",
    ),
    (
        "Autismo em meninas e mulheres",
        ["Artigo"],
        "Discussão introdutória sobre experiências e diagnóstico tardio.",
    ),
    (
        "Perguntas para levar ao médico",
        ["Guia prático"],
        "Sugestões de perguntas para organizar uma consulta.",
    ),
    (
        "Transição para a vida adulta",
        ["Direitos", "Guia prático"],
        "Planejamento de autonomia, trabalho e redes de apoio.",
    ),
    (
        "Comunicação com pessoas não falantes",
        ["Vídeo", "Terapias"],
        "Valorização de diferentes formas de comunicação.",
    ),
    (
        "Passeios e acessibilidade sensorial",
        ["Sensorial", "Guia prático"],
        "Cuidados ao planejar atividades em ambientes públicos.",
    ),
    (
        "Conversando sobre o diagnóstico",
        ["Guia prático"],
        "Sugestões para conversar sobre o autismo de maneira respeitosa.",
    ),
]


# ============================================================
# COMUNIDADES
# ============================================================

# nome, categoria, moderador, descrição, regras, membros
COMUNIDADES = [
    (
        "Famílias Atípicas do Nordeste",
        "Apoio familiar",
        "camila.souza",
        "Comunidade para troca de experiências entre famílias.",
        "1. Respeite os participantes.\n"
        "2. Não exponha informações pessoais.\n"
        "3. Evite recomendações sem fundamento.",
        [
            "camila.souza",
            "luciana.ribeiro",
            "bruno.carvalho",
            "aline.moreira",
            "marcos.dias",
            "marina.albuquerque",
            "fernanda.lopes",
        ],
    ),
    (
        "Escola para Todos",
        "Educação e escola",
        "patricia.nunes",
        "Espaço para conversar sobre inclusão escolar.",
        "1. Respeite as diferenças.\n"
        "2. Preserve a privacidade dos estudantes.\n"
        "3. Compartilhe experiências construtivas.",
        [
            "patricia.nunes",
            "camila.souza",
            "luciana.ribeiro",
            "thiago.lima",
            "rafael.tavares",
        ],
    ),
    (
        "Adultos no Espectro",
        "Adultos autistas",
        "joao.pereira",
        "Comunidade sobre trabalho, autonomia e experiências de adultos autistas.",
        "1. Respeite as experiências individuais.\n"
        "2. Evite julgamentos.\n"
        "3. Não divulgue informações privadas.",
        [
            "joao.pereira",
            "thiago.lima",
            "aline.moreira",
            "henrique.matos",
        ],
    ),
    (
        "Direitos e Benefícios",
        "Direitos e benefícios",
        "bruno.carvalho",
        "Espaço para compartilhar dúvidas e experiências sobre direitos.",
        "1. Compartilhe fontes confiáveis.\n"
        "2. Não publique documentos pessoais.\n"
        "3. Respeite os demais participantes.",
        [
            "bruno.carvalho",
            "camila.souza",
            "luciana.ribeiro",
            "marcos.dias",
            "rafael.tavares",
        ],
    ),
    (
        "Terapias e Evidências",
        "Saúde e terapias",
        "luciana.ribeiro",
        "Comunidade para discutir experiências relacionadas a terapias.",
        "1. Evite promessas de cura.\n"
        "2. Respeite diferentes experiências.\n"
        "3. Não substitua orientação profissional.",
        [
            "luciana.ribeiro",
            "camila.souza",
            "bruno.carvalho",
            "fernanda.lopes",
            "henrique.matos",
            "marina.albuquerque",
        ],
    ),
]


# ============================================================
# POSTAGENS DE EXEMPLO
# ============================================================

# comunidade -> [(autor, título, texto), ...]
POSTAGENS = {
    "Famílias Atípicas do Nordeste": [
        (
            "camila.souza",
            "Uma conquista especial do Pedro",
            "Hoje tivemos uma conquista muito importante em casa. "
            "Queria compartilhar essa alegria com vocês!",
        ),
        (
            "luciana.ribeiro",
            "Como organizar festas mais tranquilas?",
            "Gostaria de ouvir experiências sobre festas com menos "
            "barulho e espaços para descanso.",
        ),
        (
            "bruno.carvalho",
            "Primeira viagem de avião",
            "Vamos viajar em família. Alguém tem dicas para tornar "
            "a experiência mais confortável?",
        ),
    ],
    "Escola para Todos": [
        (
            "patricia.nunes",
            "Adaptações simples na sala de aula",
            "Compartilho algumas ideias: rotina visual, espaço "
            "tranquilo e avisos antes de mudanças de atividade.",
        ),
        (
            "camila.souza",
            "Dúvidas sobre matrícula escolar",
            "Gostaria de conversar sobre os direitos de estudantes "
            "com deficiência no ambiente escolar.",
        ),
    ],
    "Adultos no Espectro": [
        (
            "joao.pereira",
            "Diagnóstico na vida adulta",
            "Receber meu diagnóstico trouxe muitas reflexões. "
            "Como foi a experiência de vocês?",
        ),
        (
            "thiago.lima",
            "Adaptações no ambiente de trabalho",
            "Gostaria de trocar ideias sobre comunicação, "
            "rotina e conforto sensorial no trabalho.",
        ),
    ],
    "Direitos e Benefícios": [
        (
            "bruno.carvalho",
            "Experiências com o BPC",
            "Quero compartilhar dúvidas e experiências sobre "
            "o processo de solicitação do benefício.",
        ),
        (
            "luciana.ribeiro",
            "Dúvidas sobre cobertura de terapias",
            "Alguém gostaria de compartilhar experiências "
            "sobre atendimento e cobertura de planos de saúde?",
        ),
    ],
    "Terapias e Evidências": [
        (
            "luciana.ribeiro",
            "Como escolher uma abordagem terapêutica?",
            "Gostaria de ouvir experiências sobre avaliação "
            "de objetivos e respeito à autonomia.",
        ),
        (
            "camila.souza",
            "Terapia ocupacional e autonomia",
            "Quais mudanças vocês perceberam nas atividades "
            "cotidianas ao longo do acompanhamento?",
        ),
    ],
}

POSTAGENS_EXTRAS = {
    "Famílias Atípicas do Nordeste": [
        (
            "Rotina da manhã",
            "Quais estratégias ajudam a organizar a manhã em família?",
        ),
        (
            "Conversando com familiares",
            "Como vocês explicam necessidades de apoio aos parentes?",
        ),
        (
            "Uma conquista no dentista",
            "Hoje tivemos uma experiência positiva durante uma consulta.",
        ),
        (
            "Brinquedos sensoriais",
            "Quais brinquedos vocês costumam utilizar em casa?",
        ),
    ],
    "Escola para Todos": [
        (
            "Primeiro dia de aula",
            "Como preparar a chegada de um estudante a uma nova escola?",
        ),
        (
            "Recreio inclusivo",
            "Quais atividades podem tornar o recreio mais acolhedor?",
        ),
        (
            "Reunião com a coordenação",
            "Quais assuntos vocês consideram importantes nessa conversa?",
        ),
        (
            "Avaliações adaptadas",
            "Compartilhem experiências com diferentes formas de avaliação.",
        ),
    ],
    "Adultos no Espectro": [
        (
            "Trabalho remoto",
            "Como vocês equilibram trabalho remoto e convivência social?",
        ),
        (
            "Moradia independente",
            "Quais foram os maiores desafios ao morar sozinho?",
        ),
        (
            "Relacionamentos",
            "Como vocês conversam sobre necessidades de apoio?",
        ),
        (
            "Fones de ouvido",
            "Alguém tem experiências com fones de cancelamento de ruído?",
        ),
    ],
    "Direitos e Benefícios": [
        (
            "Isenções e benefícios",
            "Quais fontes vocês consultam para conhecer os direitos?",
        ),
        (
            "Transporte acessível",
            "Compartilhem experiências com serviços de transporte.",
        ),
        (
            "Carteira de identificação",
            "Quais dúvidas vocês tiveram ao solicitar a identificação?",
        ),
        (
            "Documentação de terapias",
            "Como vocês organizam comprovantes e relatórios?",
        ),
    ],
    "Terapias e Evidências": [
        (
            "Escolhendo profissionais",
            "Quais critérios vocês consideram importantes?",
        ),
        (
            "Musicoterapia",
            "Alguém gostaria de compartilhar experiências?",
        ),
        (
            "Equilíbrio entre terapias e lazer",
            "Como organizar uma rotina com espaço para brincar?",
        ),
        (
            "Comunicação alternativa",
            "Quais recursos de comunicação vocês conhecem?",
        ),
    ],
}

COMENTARIOS_GERAIS = [
    "Obrigado por compartilhar sua experiência!",
    "Passamos por uma situação parecida.",
    "Muito interessante. Vou pesquisar mais sobre isso.",
    "Que bom encontrar uma comunidade acolhedora!",
    "Gostaria de conhecer outras experiências.",
    "Excelente reflexão!",
    "Obrigado pelas informações.",
    "Aqui em casa também conversamos sobre esse assunto.",
    "Vou compartilhar essa ideia com minha família.",
    "Esse assunto merece mais atenção.",
    "Que bom poder trocar experiências!",
    "Tenho uma dúvida parecida.",
]

COMENTARIOS_CURADORES = [
    "É importante considerar as necessidades individuais.",
    "Vale buscar informações em fontes confiáveis.",
    "Uma avaliação profissional pode ajudar em situações específicas.",
    "Respeitar a autonomia da pessoa é fundamental.",
    "Cada experiência pode trazer aprendizados diferentes.",
]

RESPOSTAS = [
    "Obrigado pela resposta!",
    "Concordo com você.",
    "Muito boa essa ideia!",
    "Vou procurar mais informações.",
    "Obrigado por compartilhar!",
    "Isso ajudou bastante.",
    "Que interessante!",
]


# ============================================================
# ENCONTROS
# ============================================================

# comunidade, título, descrição, dias, endereço, tags
ENCONTROS = [
    (
        "Famílias Atípicas do Nordeste",
        "Piquenique sensorial no parque",
        "Encontro fictício de demonstração para famílias.",
        9,
        "Parque das Dunas, Natal - RN",
        "família, crianças, ar livre",
    ),
    (
        "Adultos no Espectro",
        "Roda de conversa: trabalho e autonomia",
        "Encontro fictício para troca de experiências.",
        15,
        "Natal - RN",
        "trabalho, adultos, conversa",
    ),
    (
        "Escola para Todos",
        "Oficina: rotina visual na sala de aula",
        "Oficina fictícia para demonstração da plataforma.",
        21,
        "Natal - RN",
        "escola, oficina, professores",
    ),
]


# ============================================================
# COMANDO DJANGO
# ============================================================

class Command(BaseCommand):
    """
    Popula o banco do TeVejo com dados fictícios.

    Características:
    - Contas novas sem senha utilizável.
    - Reaproveitamento de registros existentes.
    - Prevenção de duplicações por chaves de identificação.
    - Geração determinística com semente fixa.
    - Transação atômica.
    - Simulação com --dry-run.
    - Confirmação explícita em produção.
    """

    help = (
        "Popula o banco com usuários fictícios, comunidades, "
        "conteúdos, postagens, comentários e encontros."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--somente-imagens",
            action="store_true",
            help="Preenche mídias dos dados demonstrativos existentes, sem criar registros.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Simula a operação e desfaz as alterações.",
        )

        parser.add_argument(
            "--confirm-production",
            action="store_true",
            help="Autoriza explicitamente a execução em produção.",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        confirmar = options["confirm_production"]

        if not settings.DEBUG and not dry_run and not confirmar:
            raise CommandError(
                "Ambiente de produção detectado. "
                "Use --dry-run para simular ou "
                "--confirm-production para autorizar a gravação."
            )

        self.agora = timezone.now()
        self.rng = random.Random(SEMENTE)

        self.contadores = {
            "curadores": 0,
            "conviventes": 0,
            "conteudos": 0,
            "guias": 0,
            "comunidades": 0,
            "postagens": 0,
            "comentarios": 0,
            "encontros": 0,
        }

        self.stdout.write("Iniciando população do TeVejo...")

        with transaction.atomic():
            if not options["somente_imagens"]:
                self.usuarios = {}
                self.criar_usuarios()
                self.criar_tags()
                self.criar_conteudos()
                self.criar_guias()
                self.criar_comunidades()
                self.criar_encontros()

            nomes_demo = {item[0] for item in CURADORES + CONVIVENTES}
            nomes_demo.update(
                self.normalizar_username(f"{nome} {sobrenome}")
                for nome in NOMES for sobrenome in SOBRENOMES
            )
            imagens = popular_imagens(nomes_demo, simular=dry_run)

            if dry_run:
                transaction.set_rollback(True)

        if not options["somente_imagens"]:
            self.exibir_resumo(dry_run)
        status = "Simulação de imagens" if dry_run else "Imagens preenchidas"
        self.stdout.write(f"{status}: " + ", ".join(
            f"{chave}={valor}" for chave, valor in imagens.items()
        ))

    # --------------------------------------------------------
    # UTILITÁRIOS
    # --------------------------------------------------------

    @staticmethod
    def normalizar_username(nome):
        texto = unicodedata.normalize("NFKD", nome)
        texto = texto.encode("ascii", "ignore").decode("ascii")
        return texto.lower().replace(" ", ".")

    @staticmethod
    def ajustar_data(objeto, data):
        """
        Atualiza criado_em sem alterar outros campos.

        Utilizado apenas nos registros recém-criados.
        """
        type(objeto).objects.filter(pk=objeto.pk).update(
            criado_em=data
        )
        objeto.criado_em = data

    def registrar(self, chave, criado):
        if criado:
            self.contadores[chave] += 1

    # --------------------------------------------------------
    # USUÁRIOS
    # --------------------------------------------------------

    def criar_usuario(
        self,
        modelo,
        username,
        nome,
        biografia,
        **campos_extras,
    ):
        usuario = modelo.objects.filter(
            username=username
        ).first()

        if usuario is not None:
            return usuario

        usuario = modelo(
            username=username,
            nome=nome,
            biografia=biografia,
            email=f"{username}@exemplo.tevejo.com",
            **campos_extras,
        )

        # Não gera uma senha conhecida ou compartilhada.
        # O login por senha fica indisponível.
        usuario.set_unusable_password()
        usuario.save()

        chave = (
            "curadores"
            if modelo is Curador
            else "conviventes"
        )

        self.contadores[chave] += 1

        return usuario

    def criar_usuarios(self):
        self.stdout.write("Criando usuários fictícios...")

        for username, nome, especialidade, bio in CURADORES:
            self.usuarios[username] = self.criar_usuario(
                Curador,
                username,
                nome,
                bio,
                especialidade=especialidade,
            )

        for username, nome, bio in CONVIVENTES:
            self.usuarios[username] = self.criar_usuario(
                Convivente,
                username,
                nome,
                bio,
            )

        combinacoes = [
            (nome, sobrenome)
            for nome in NOMES
            for sobrenome in SOBRENOMES
        ]

        self.rng.shuffle(combinacoes)

        usados = set(self.usuarios.keys())

        # Considera também usuários que já existem no banco.
        usados.update(
            Curador.objects.values_list(
                "username", flat=True
            )
        )
        usados.update(
            Convivente.objects.values_list(
                "username", flat=True
            )
        )

        def proximo_usuario():
            while combinacoes:
                nome, sobrenome = combinacoes.pop()
                nome_completo = f"{nome} {sobrenome}"

                username = self.normalizar_username(
                    nome_completo
                )

                if username not in usados:
                    usados.add(username)
                    return username, nome_completo

            raise CommandError(
                "Não existem nomes suficientes "
                "para gerar os usuários."
            )

        self.curadores_gerados = [
            item[0] for item in CURADORES
        ]

        self.conviventes_gerados = [
            item[0] for item in CONVIVENTES
        ]

        for i in range(
            TOTAL_CURADORES - len(CURADORES)
        ):
            username, nome = proximo_usuario()

            especialidade = ESPECIALIDADES[
                i % len(ESPECIALIDADES)
            ]

            bio = self.rng.choice(BIOS_CURADORES)

            self.usuarios[username] = self.criar_usuario(
                Curador,
                username,
                nome,
                bio,
                especialidade=especialidade,
            )

            self.curadores_gerados.append(username)

        for _ in range(
            TOTAL_CONVIVENTES - len(CONVIVENTES)
        ):
            username, nome = proximo_usuario()

            bio = self.rng.choice(
                BIOS_CONVIVENTES
            )

            self.usuarios[username] = self.criar_usuario(
                Convivente,
                username,
                nome,
                bio,
            )

            self.conviventes_gerados.append(username)

    # --------------------------------------------------------
    # TAGS
    # --------------------------------------------------------

    def criar_tags(self):
        self.stdout.write("Criando tags...")

        self.tags = {}

        for nome in TAGS:
            tag, _ = Tags.objects.get_or_create(
                nome=nome
            )
            self.tags[nome] = tag

    # --------------------------------------------------------
    # CONTEÚDOS EDUCACIONAIS
    # --------------------------------------------------------

    def criar_conteudo(
        self,
        titulo,
        fonte,
        username_curador,
        nomes_tags,
        descricao,
        dias,
    ):
        fonte_curada, descricao_curada, capa, texto_alt = CONTEUDOS_CURADOS[titulo]
        curador = self.usuarios[username_curador]
        nomes_tags = ["Guia prático" if nome == "Vídeo" else nome for nome in nomes_tags]
        conteudo, criado = (
            ConteudoEducacional.objects.get_or_create(
                titulo=titulo,
                defaults={
                    "fonte": fonte_curada,
                    "capa_editorial": capa,
                    "demonstrativo": True,
                    "imagem_alt": texto_alt,
                    "descricao": descricao_curada,
                    "curador": curador,
                },
            )
        )

        atualizado = False
        if not criado:
            # Atualiza apenas a cópia demonstrativa que ainda tem o texto original.
            atualizado = ConteudoEducacional.objects.filter(
                pk=conteudo.pk, curador=curador, fonte=fonte, descricao=descricao,
                imagem="", imagem_alt="", capa_editorial="", atualizado_em__isnull=True,
            ).update(fonte=fonte_curada, descricao=descricao_curada, capa_editorial=capa, imagem_alt=texto_alt, demonstrativo=True)

        if not criado and not atualizado:
            # Renova a capa da edição demonstrativa anterior sem alterar o texto.
            ConteudoEducacional.objects.filter(
                pk=conteudo.pk, curador=curador, fonte=fonte_curada, descricao=descricao_curada,
                imagem="", atualizado_em__isnull=True,
                capa_editorial__in=("", "consulta", "comunicacao", "escola", "passeio", "trabalho", "sono"),
            ).exclude(capa_editorial=capa).update(capa_editorial=capa, imagem_alt=texto_alt)

        if criado or atualizado:
            conteudo.tipos.set(
                [
                    self.tags[nome]
                    for nome in nomes_tags
                ]
            )

        if criado:
            self.ajustar_data(
                conteudo,
                self.agora - timedelta(days=dias),
            )

        self.registrar("conteudos", criado)

    def criar_conteudos(self):
        self.stdout.write(
            "Criando conteúdos educacionais..."
        )

        for i, item in enumerate(CONTEUDOS):
            titulo, fonte, curador, tags, descricao = item

            self.criar_conteudo(
                titulo,
                fonte,
                curador,
                tags,
                descricao,
                dias=40 - i * 4,
            )

        for i, item in enumerate(
            CONTEUDOS_EXTRAS
        ):
            titulo, tags, descricao = item

            username_curador = (
                self.curadores_gerados[
                    i % len(self.curadores_gerados)
                ]
            )

            self.criar_conteudo(
                titulo,
                "Material demonstrativo",
                username_curador,
                tags,
                descricao,
                dias=self.rng.randint(1, 50),
            )

    def criar_guias(self):
        """Guias e Rotinas Visuais de demonstração (issue #343)."""
        self.stdout.write("Criando guias e rotinas visuais...")
        curadores = {
            curador.username: curador
            for curador in Curador.objects.filter(
                username__in=[item[0] for item in CURADORES]
            )
        }
        self.contadores["guias"] += criar_guias_demonstracao(curadores)

    # --------------------------------------------------------
    # COMUNIDADES
    # --------------------------------------------------------

    def criar_comunidades(self):
        self.stdout.write("Criando comunidades...")

        self.comunidades = {}

        for dados in COMUNIDADES:
            (
                nome,
                categoria,
                moderador,
                descricao,
                regras,
                membros,
            ) = dados

            comunidade, criada = (
                Comunidade.objects.get_or_create(
                    nome=nome,
                    defaults={
                        "categoria": categoria,
                        "descricao": descricao,
                        "regras": regras,
                        "moderador": self.usuarios[
                            moderador
                        ],
                    },
                )
            )

            self.comunidades[nome] = comunidade
            self.registrar("comunidades", criada)

            if criada:
                self.ajustar_data(
                    comunidade,
                    self.agora - timedelta(days=45),
                )

            # Adiciona membros sem remover os existentes.
            comunidade.membros.add(
                *[
                    self.usuarios[username]
                    for username in membros
                ]
            )

            self.adicionar_membros_extras(
                comunidade
            )

            self.criar_postagens(
                comunidade
            )

    def adicionar_membros_extras(self, comunidade):
        conviventes = self.rng.sample(
            self.conviventes_gerados,
            min(
                25,
                len(self.conviventes_gerados),
            ),
        )

        curadores = self.rng.sample(
            self.curadores_gerados,
            min(
                5,
                len(self.curadores_gerados),
            ),
        )

        usernames = conviventes + curadores

        comunidade.membros.add(
            *[
                self.usuarios[username]
                for username in usernames
            ]
        )

    # --------------------------------------------------------
    # POSTAGENS
    # --------------------------------------------------------

    def criar_postagem(
        self,
        comunidade,
        autor,
        titulo,
        texto,
        dias,
    ):
        postagem, criada = (
            Postagem.objects.get_or_create(
                comunidade=comunidade,
                titulo=titulo,
                defaults={
                    "autor": autor,
                    "conteudo": texto,
                },
            )
        )

        if criada:
            self.ajustar_data(
                postagem,
                self.agora - timedelta(days=dias),
            )

        self.registrar("postagens", criada)

        return postagem

    def criar_postagens(self, comunidade):
        nome = comunidade.nome

        principais = POSTAGENS.get(nome, [])

        for i, dados in enumerate(principais):
            username, titulo, texto = dados

            postagem = self.criar_postagem(
                comunidade,
                self.usuarios[username],
                titulo,
                texto,
                dias=20 - i * 4,
            )

            self.criar_interacoes(
                postagem,
                comunidade,
            )

        extras = POSTAGENS_EXTRAS.get(
            nome, []
        )

        membros = list(
            comunidade.membros.all()
        )

        if not membros:
            return

        for titulo, texto in extras:
            autor = self.rng.choice(membros)

            postagem = self.criar_postagem(
                comunidade,
                autor,
                titulo,
                texto,
                dias=self.rng.randint(1, 20),
            )

            self.criar_interacoes(
                postagem,
                comunidade,
            )

    # --------------------------------------------------------
    # CURTIDAS E COMENTÁRIOS
    # --------------------------------------------------------

    def adicionar_curtidas(
        self,
        objeto,
        membros,
        quantidade,
    ):
        existentes = set(
            objeto.curtidas.values_list(
                "pk",
                flat=True,
            )
        )

        candidatos = [
            membro
            for membro in membros
            if membro.pk not in existentes
        ]

        quantidade = min(
            quantidade,
            len(candidatos),
        )

        if quantidade <= 0:
            return

        selecionados = self.rng.sample(
            candidatos,
            quantidade,
        )

        objeto.curtidas.add(*selecionados)

    def criar_comentario(
        self,
        postagem,
        autor,
        texto,
        parent=None,
        momento=None,
    ):
        comentario, criado = (
            ComentarioPostagem.objects.get_or_create(
                postagem=postagem,
                autor=autor,
                conteudo=texto,
                parent=parent,
            )
        )

        if criado and momento is not None:
            self.ajustar_data(
                comentario,
                momento,
            )

        self.registrar(
            "comentarios",
            criado,
        )

        return comentario

    def criar_interacoes(
        self,
        postagem,
        comunidade,
    ):
        membros = list(
            comunidade.membros.all()
        )

        if not membros:
            return

        self.adicionar_curtidas(
            postagem,
            membros,
            self.rng.randint(
                3,
                min(20, len(membros)),
            ),
        )

        curadores = [
            membro
            for membro in membros
            if hasattr(membro, "curador")
        ]

        inicio = postagem.criado_em

        # Usa textos diferentes dentro de uma postagem
        # para evitar duplicação por get_or_create.
        textos_usados = set()

        quantidade = self.rng.randint(3, 7)

        for _ in range(quantidade):
            eh_curador = bool(
                curadores
            ) and self.rng.random() < 0.25

            if eh_curador:
                autor = self.rng.choice(curadores)
                opcoes = COMENTARIOS_CURADORES
            else:
                autor = self.rng.choice(membros)
                opcoes = COMENTARIOS_GERAIS

            disponiveis = [
                texto
                for texto in opcoes
                if (autor.pk, texto) not in textos_usados
            ]

            if not disponiveis:
                continue

            texto = self.rng.choice(disponiveis)

            textos_usados.add(
                (autor.pk, texto)
            )

            momento = inicio + timedelta(
                hours=self.rng.randint(1, 72),
                minutes=self.rng.randint(0, 59),
            )

            comentario = self.criar_comentario(
                postagem,
                autor,
                texto,
                momento=momento,
            )

            self.adicionar_curtidas(
                comentario,
                membros,
                self.rng.randint(0, 8),
            )

            quantidade_respostas = (
                self.rng.randint(0, 2)
            )

            for j in range(
                quantidade_respostas
            ):
                candidatos = [
                    membro
                    for membro in membros
                    if membro.pk != autor.pk
                ]

                if not candidatos:
                    break

                autor_resposta = self.rng.choice(
                    candidatos
                )

                texto_resposta = RESPOSTAS[
                    j % len(RESPOSTAS)
                ]

                resposta = self.criar_comentario(
                    postagem,
                    autor_resposta,
                    texto_resposta,
                    parent=comentario,
                    momento=momento + timedelta(
                        hours=j + 1
                    ),
                )

                self.adicionar_curtidas(
                    resposta,
                    membros,
                    self.rng.randint(0, 4),
                )

    # --------------------------------------------------------
    # ENCONTROS
    # --------------------------------------------------------

    def criar_encontros(self):
        self.stdout.write("Criando encontros...")

        for dados in ENCONTROS:
            (
                nome_comunidade,
                titulo,
                descricao,
                dias,
                endereco,
                etiquetas,
            ) = dados

            comunidade = self.comunidades.get(
                nome_comunidade
            )

            if comunidade is None:
                continue

            data_encontro = (
                self.agora + timedelta(days=dias)
            ).replace(
                hour=15,
                minute=0,
                second=0,
                microsecond=0,
            )

            _, criado = Encontro.objects.get_or_create(
                comunidade=comunidade,
                titulo=titulo,
                defaults={
                    "descricao": descricao,
                    "endereco": endereco,
                    "tags": etiquetas,
                    "data_hr_encontro": data_encontro,
                    "criado_por": comunidade.moderador,
                },
            )

            self.registrar(
                "encontros",
                criado,
            )

    # --------------------------------------------------------
    # RELATÓRIO
    # --------------------------------------------------------

    def exibir_resumo(self, dry_run):
        self.stdout.write("")
        self.stdout.write("=" * 50)

        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    "SIMULAÇÃO CONCLUÍDA — "
                    "NENHUMA ALTERAÇÃO FOI SALVA"
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    "POPULAÇÃO CONCLUÍDA COM SUCESSO"
                )
            )

        self.stdout.write("=" * 50)

        for nome, quantidade in self.contadores.items():
            self.stdout.write(
                f"{nome.capitalize()}: "
                f"{quantidade} novo(s)"
            )

        self.stdout.write("")
        self.stdout.write(
            "Os usuários fictícios novos "
            "não possuem senha utilizável."
        )

        self.stdout.write(
            "Registros existentes foram reaproveitados."
        )

        self.stdout.write(
            "Nenhuma senha de usuário existente "
            "foi modificada."
        )

        self.stdout.write("=" * 50)
