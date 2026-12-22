"""Guias e Rotinas Visuais de demonstração (issue #343), usados pelo `popular_banco`.

São exemplos para testar os três caminhos da aba. Não são orientação revisada: cada
um diz, em "Fontes e revisão", que precisa passar pela curadoria do TeVejo, com
participação de pessoas autistas, antes de uso real. O guia que envolve segurança
fica como rascunho até ter revisão profissional (regra do CDU-034).
"""

from guias.models import FonteGuia, Guia, PassoGuia
from guias.services import GuiaService

AVISO_REVISAO = (
    'Exemplo de demonstração para testar a aba. Precisa da revisão da curadoria do TeVejo, '
    'com participação de pessoas autistas, antes de uso real.'
)

# Fontes reutilizadas (tipo, título, organização, url).
NAS_TRANSPORTE = (
    FonteGuia.TIPO_PROGRAMA_TEA, 'Travelling by train or bus', 'National Autistic Society (Reino Unido)',
    'https://www.autism.org.uk/advice-and-guidance/transport/travelling-by-train-or-bus',
)
NAS_CRISES = (
    FonteGuia.TIPO_PROGRAMA_TEA, 'Meltdowns: a guide for all audiences', 'National Autistic Society (Reino Unido)',
    'https://www.autism.org.uk/advice-and-guidance/behaviour/meltdowns/all-audiences',
)
AUTISTICA_CRISES = (
    FonteGuia.TIPO_PROGRAMA_TEA, 'Supporting meltdowns', 'Autistica (Reino Unido)',
    'https://www.autistica.org.uk/what-is-autism/supporting-meltdowns',
)
REAACT_SOBRECARGA = (
    FonteGuia.TIPO_UNIVERSIDADE, 'ProTips: Overload', 'REAACT, Universidade de Pittsburgh',
    'https://reaact.pitt.edu/ProTips_Overload',
)
NCAEP_APOIOS_VISUAIS = (
    FonteGuia.TIPO_ESTUDO, 'Evidence-Based Practices for Children, Youth, and Young Adults with Autism (2020)',
    'NCAEP, Universidade da Carolina do Norte', 'https://ncaep.fpg.unc.edu/wp-content/uploads/EBP-Report-2020.pdf',
)
AFIRM_APOIOS_VISUAIS = (
    FonteGuia.TIPO_UNIVERSIDADE, 'Visual Supports: brief packet', 'AFIRM, Universidade da Carolina do Norte',
    'https://afirm.fpg.unc.edu/wp-content/uploads/Visual-Supports-Brief-Packet.pdf',
)
ESCOLA_TRANSICAO = (
    FonteGuia.TIPO_PROGRAMA_TEA, 'Getting ready for my new school', 'Raising Children Network',
    'https://raisingchildren.net.au/autism/school-play-work/school/getting-ready-for-my-new-school-kids-guide-template',
)
ASPECT_TRANSICOES = (
    FonteGuia.TIPO_PROGRAMA_TEA, 'Supporting Autistic people during times of change', 'Autism Spectrum Australia',
    'https://www.aspect.org.au/uploads/documents/Information-Sheets/Supporting_Autistic_people_during_transitions_May_2026.pdf',
)


def fonte(dados, o_que_sustenta):
    tipo, titulo, organizacao, url = dados
    return {'tipo': tipo, 'titulo': titulo, 'organizacao': organizacao, 'url': url, 'o_que_sustenta': o_que_sustenta}


def passo(tipo, titulo, texto, ilustracao):
    return {'tipo': tipo, 'titulo': titulo, 'texto': texto, 'ilustracao': ilustracao}


P = PassoGuia
GUIAS = [
    # ------------------------------------------------------------------ Preparar
    {
        'curador': 'rafael.tavares',
        'titulo': 'Andar de ônibus',
        'resumo': 'O que acontece numa viagem de ônibus, o que pode mudar e como pedir o que precisa.',
        'caminho': Guia.CAMINHO_PREPARAR,
        'para_quem': (
            'Para crianças, adolescentes e adultos autistas que vão andar de ônibus, sozinhos ou acompanhados. '
            'Adapte ao trajeto real: fotos do ponto e do ônibus ajudam mais do que desenhos genéricos.'
        ),
        'frases_busca': 'vamos andar de ônibus pela primeira vez\ncomo preparar para pegar ônibus\nmedo de transporte público',
        'passos': [
            passo(P.TIPO_PASSO, 'Veja o caminho antes', 'Antes de sair, vejam juntos qual ônibus pegar, onde descer e quanto tempo leva. Fotos do ponto e do trajeto ajudam.', 'relogio-rotina'),
            passo(P.TIPO_PASSO, 'Espere no ponto', 'No ponto, fique um pouco afastado da rua. Quando o ônibus certo chegar, faça sinal com a mão.', 'ponto-onibus'),
            passo(P.TIPO_PASSO, 'Entre com calma', 'Suba segurando no corrimão. Pague a passagem ou mostre o cartão.', 'onibus'),
            passo(P.TIPO_PASSO, 'Sente ou segure firme', 'Se tiver lugar, sente. Em pé, segure na barra enquanto o ônibus anda.', 'sentar-segurar'),
            passo(P.TIPO_PODE_MUDAR, 'O ônibus pode mudar', 'Ele pode atrasar, vir cheio ou fazer barulho. Se estiver cheio demais, dá para esperar o próximo.', 'mudanca-plano'),
            passo(P.TIPO_APOIO, 'Leve o que ajuda', 'Fone abafador, óculos escuros ou um objeto de conforto deixam a viagem mais tranquila.', 'fone-abafador'),
            passo(P.TIPO_COMUNICAR, 'Peça o que precisa', 'Um cartão com frases prontas ajuda a pedir um lugar, avisar que vai descer ou pedir ajuda ao motorista.', 'cartao-pausa'),
            passo(P.TIPO_PASSO, 'Desça no ponto certo', 'Perto do ponto, aperte o botão de parada. Espere o ônibus parar de vez para levantar.', 'ponto-onibus'),
        ],
        'fontes': [
            fonte(NAS_TRANSPORTE, 'Preparar a viagem antes, ter plano para atrasos e lotação e evitar horários de pico.'),
            fonte(NCAEP_APOIOS_VISUAIS, 'Apoios visuais (sequências com imagens) são prática baseada em evidência para pessoas autistas.'),
            fonte(
                (FonteGuia.TIPO_ORGAO_PUBLICO, 'Lei nº 14.624/2023 (cordão de girassol)', 'Câmara dos Deputados',
                 'https://www2.camara.leg.br/legin/fed/lei/2023/lei-14624-17-julho-2023-794443-publicacaooriginal-168489-pl.html'),
                'O cordão de girassol é um símbolo opcional para sinalizar uma deficiência oculta, como o autismo.',
            ),
        ],
        'divergencias': 'Algumas pessoas preferem companhia e conversa na viagem; outras precisam de silêncio e espaço. Pergunte a quem vai viajar.',
    },
    {
        'curador': 'marina.albuquerque',
        'titulo': 'Ir a uma consulta',
        'resumo': 'Como se preparar para uma consulta médica ou odontológica, passo a passo.',
        'caminho': Guia.CAMINHO_PREPARAR,
        'para_quem': (
            'Para pessoas autistas de qualquer idade e para quem as acompanha. Se a consulta tiver vacina, '
            'exame de sangue ou outro procedimento, adapte os cartões para aquele procedimento.'
        ),
        'frases_busca': 'tenho consulta amanhã\ncomo preparar para ir ao médico\nmedo de dentista',
        'passos': [
            passo(P.TIPO_PASSO, 'Conte o que vai acontecer', 'Alguns dias antes, mostre a sequência: sair de casa, esperar, conversar com o profissional e voltar.', 'relogio-rotina'),
            passo(P.TIPO_PASSO, 'Avise o local', 'Ao marcar, conte que a pessoa é autista. Pergunte se dá para esperar num lugar calmo ou pegar o primeiro horário.', 'ligar-ajuda'),
            passo(P.TIPO_PASSO, 'Na sala de espera', 'A espera pode demorar. Leve algo para fazer e um objeto de conforto.', 'sala-espera'),
            passo(P.TIPO_PASSO, 'No consultório', 'Peça que o profissional explique cada exame antes de tocar, um passo de cada vez.', 'consultorio'),
            passo(P.TIPO_COMUNICAR, 'Combine um sinal de pausa', 'Combine antes um gesto ou cartão para pedir pausa. Quando ele aparecer, parem e esperem.', 'cartao-pausa'),
            passo(P.TIPO_PODE_MUDAR, 'O que pode mudar', 'Pode haver atraso, outro profissional ou um exame que não estava previsto. Avise assim que souber.', 'mudanca-plano'),
            passo(P.TIPO_APOIO, 'Tudo bem parar', 'Se ficar difícil demais, tudo bem interromper e tentar em outro dia.', 'respirar-esperar'),
        ],
        'fontes': [
            fonte(
                (FonteGuia.TIPO_PROGRAMA_TEA, 'Appointments: autistic children', 'Raising Children Network (Austrália)',
                 'https://raisingchildren.net.au/autism/behaviour/common-concerns/appointments-asd'),
                'Histórias sociais lidas dias antes, fotos do local e combinar com a equipe com antecedência.',
            ),
            fonte(
                (FonteGuia.TIPO_UNIVERSIDADE, 'Visual supports: medical', 'TRIAD, Vanderbilt Kennedy Center',
                 'https://vkc.vumc.org/vkc/triad/visual-supports/medical'),
                'Sequências visuais e narrativas para visitas ao médico.',
            ),
            fonte(AFIRM_APOIOS_VISUAIS, 'Como montar e usar sequências visuais.'),
        ],
        'divergencias': 'Algumas fontes sugerem uma recompensa no fim da consulta; outras preferem só antecipar o que vai acontecer. Escolha com a pessoa.',
    },
    # ------------------------------------------------------------------ Rotina
    {
        'curador': 'rafael.tavares',
        'titulo': 'Arrumar a mochila',
        'resumo': 'Sequência para deixar a mochila da escola pronta na noite anterior.',
        'caminho': Guia.CAMINHO_ROTINA,
        'para_quem': 'Para estudantes autistas que estão ganhando autonomia. Junte ou separe cartões conforme a pessoa preferir.',
        'frases_busca': 'arrumar a mochila\nesquece o material da escola',
        'passos': [
            passo(P.TIPO_PASSO, 'Veja o quadro do dia', 'Confira no quadro quais aulas e atividades tem amanhã.', 'relogio-rotina'),
            passo(P.TIPO_PASSO, 'Cadernos e livros', 'Coloque os cadernos e livros das aulas de amanhã.', 'mochila'),
            passo(P.TIPO_PASSO, 'Estojo', 'Confira o estojo: lápis, borracha e o que mais for usar.', 'mochila'),
            passo(P.TIPO_PASSO, 'Garrafa e lanche', 'Separe a garrafa de água e o lanche, ou deixe um lembrete para pegar de manhã.', 'lanche'),
            passo(P.TIPO_PASSO, 'Material extra', 'Tem educação física ou atividade especial? Coloque a roupa ou o material.', 'trocar-roupa'),
            passo(P.TIPO_PASSO, 'Mochila na porta', 'Feche a mochila e deixe perto da porta. Pronto!', 'porta-casa'),
        ],
        'fontes': [
            fonte(NCAEP_APOIOS_VISUAIS, 'Agendas e sequências visuais ajudam a seguir rotinas com mais autonomia.'),
            fonte(AFIRM_APOIOS_VISUAIS, 'Uso de listas de verificação visuais (marcar o que já foi feito).'),
        ],
    },
    {
        'curador': 'marina.albuquerque',
        'titulo': 'Rotina da noite',
        'resumo': 'Passos previsíveis para a hora de dormir, sempre na mesma ordem.',
        'caminho': Guia.CAMINHO_ROTINA,
        'para_quem': 'Para crianças e adolescentes autistas. Ajuste a ordem e os horários ao que funciona na sua casa.',
        'frases_busca': 'não quer dormir\nhora de dormir é difícil\nrotina para dormir',
        'passos': [
            passo(P.TIPO_PASSO, 'Aviso de que a noite começou', 'Um aviso alguns minutos antes ajuda a terminar o que está fazendo. Um timer pode ajudar.', 'relogio-rotina'),
            passo(P.TIPO_PASSO, 'Banho e pijama', 'Tome banho, se for o combinado, e vista o pijama.', 'trocar-roupa'),
            passo(P.TIPO_PASSO, 'Escovar os dentes', 'Escove os dentes devagar, por todos os lados.', 'escovar-dentes'),
            passo(P.TIPO_PASSO, 'Preparar o amanhã', 'Separe a roupa e a mochila de amanhã.', 'mochila'),
            passo(P.TIPO_PASSO, 'Momento calmo', 'Algo tranquilo e sem telas: uma história, música baixa ou conversa sobre o dia.', 'cantinho-calmo'),
            passo(P.TIPO_PASSO, 'Luz baixa e cama', 'Luz baixa, quarto silencioso e cama no mesmo horário de sempre.', 'quarto-noite'),
        ],
        'fontes': [
            fonte(
                (FonteGuia.TIPO_PROGRAMA_TEA, 'Good sleep for autistic children', 'Raising Children Network (Austrália)',
                 'https://raisingchildren.net.au/autism/health-wellbeing/sleep/sleep-for-children-with-asd'),
                'Rotina regular que começa no mesmo horário e planejamento para mudanças na rotina.',
            ),
            fonte(
                (FonteGuia.TIPO_UNIVERSIDADE, 'Bedtime routines and sleep strategies help autistic kids sleep', 'Monash University',
                 'https://www.monash.edu/news/articles/bedtime-routines-and-sleep-strategies-help-autistic-kids-sleep,-study-reveals'),
                'Rotinas e estratégias de sono ajudam crianças autistas a dormir melhor.',
            ),
        ],
        'divergencias': 'Algumas famílias usam fotos, outras palavras ou só horários; a ordem de banho e jantar também varia. O que importa é ser previsível e combinado com a pessoa.',
    },
    # ------------------------------------------------------------------ Aconteceu agora
    {
        'curador': 'marina.albuquerque',
        'titulo': 'Começou a pular no ônibus andando',
        'resumo': 'Quando um movimento que costuma ser seguro vira risco de queda num ônibus em movimento.',
        'caminho': Guia.CAMINHO_ACONTECEU,
        'foco': Guia.FOCO_SEGURANCA,
        'envolve_saude_seguranca': True,
        'para_quem': (
            'Para quem acompanha uma pessoa autista em transporte. O foco é a segurança: o problema é o risco de queda, '
            'não o movimento em si. Em lugar seguro, pular pode ser uma forma legítima de regular o corpo.'
        ),
        'frases_busca': (
            'meu filho começou a pular no ônibus em movimento\nminha filha não quer sentar no ônibus\n'
            'está correndo dentro do ônibus\nvai cair no ônibus'
        ),
        'passos': [
            passo(P.TIPO_POR_ONDE_COMECAR, 'Primeiro, segurança', 'Chegue perto com calma e ofereça apoio firme: segurar na barra, sentar junto ou ficar entre a pessoa e o corredor.', 'sentar-segurar'),
            passo(P.TIPO_PASSO, 'Fale pouco e simples', 'Poucas palavras, em tom calmo: "Sentar. Segurar." Mostrar com o próprio corpo funciona melhor do que explicar.', 'respirar-esperar'),
            passo(P.TIPO_APOIO, 'Outro jeito de se mexer', 'Ofereça um movimento seguro: apertar as mãos, balançar sentado ou empurrar o encosto do banco.', 'sentar-segurar'),
            passo(P.TIPO_APOIO, 'Diminua o que incomoda', 'Se o barulho ou a lotação estiverem pesando, ofereça o fone abafador ou troquem de lugar.', 'fone-abafador'),
            passo(P.TIPO_EVITAR, 'O que evitar', 'Evite gritar, puxar com força ou dar bronca na frente de todos. Isso costuma aumentar a agitação.', 'olhares'),
            passo(P.TIPO_PASSO, 'Se não der para ficar seguro', 'Peça ao motorista para parar no próximo ponto e desçam para um lugar calmo.', 'ponto-onibus'),
            passo(P.TIPO_PROCURAR_AJUDA, 'Quando procurar ajuda', 'Se houver queda ou ferimento, ligue para o SAMU (192). Se isso se repete, converse com a equipe que acompanha a pessoa.', 'ligar-ajuda'),
        ],
        'fontes': [
            fonte(NAS_CRISES, 'Manter a calma, falar pouco, dar tempo e reduzir o que sobrecarrega os sentidos.'),
            fonte(NAS_TRANSPORTE, 'Lotação e barulho no transporte como fontes de sobrecarga; ter plano para descer e esperar.'),
            fonte(AUTISTICA_CRISES, 'Como apoiar sem aumentar a angústia da pessoa.'),
        ],
        'divergencias': 'As fontes concordam em reduzir estímulos e falar pouco. Não encontramos orientação específica sobre movimento em veículo: este guia precisa de revisão profissional.',
    },
    {
        'curador': 'fernanda.lopes',
        'titulo': 'Muito incomodado(a) com o barulho',
        'resumo': 'Quando o barulho de um lugar vira sobrecarga e a pessoa começa a ficar angustiada.',
        'caminho': Guia.CAMINHO_ACONTECEU,
        'foco': Guia.FOCO_DESCONFORTO,
        'para_quem': (
            'Para quem acompanha uma pessoa autista em lugares barulhentos, como festas, shoppings e eventos. '
            'Também serve para a própria pessoa autista usar como lembrete.'
        ),
        'frases_busca': (
            'minha filha está muito incomodada com o barulho\nele está tapando os ouvidos\n'
            'barulho demais na festa\nsobrecarga sensorial agora'
        ),
        'passos': [
            passo(P.TIPO_POR_ONDE_COMECAR, 'Diminua o barulho', 'Ofereça o fone abafador ou ajude a tampar os ouvidos. Diminuir o som vem antes de qualquer conversa.', 'fone-abafador'),
            passo(P.TIPO_PASSO, 'Vá para um lugar calmo', 'Procurem um canto mais silencioso, longe de caixas de som e de gente. Saiam juntos, sem pressa.', 'cantinho-calmo'),
            passo(P.TIPO_PASSO, 'Fale pouco', 'Fale baixo e pouco. Muitas perguntas na hora pesam ainda mais. Espere.', 'respirar-esperar'),
            passo(P.TIPO_COMUNICAR, 'Use o sinal combinado', 'Se vocês têm um cartão ou gesto para "preciso sair", ofereça. Respeite quando ele for usado.', 'cartao-pausa'),
            passo(P.TIPO_APOIO, 'E os olhares?', 'O foco é quem você acompanha. Uma frase curta basta, como "o barulho incomoda". Ninguém precisa de mais explicação.', 'olhares'),
            passo(P.TIPO_EVITAR, 'O que evitar', 'Evite segurar à força, insistir para ficar ou chamar de birra. É sobrecarga, não manha.', 'mudanca-plano'),
            passo(P.TIPO_PROCURAR_AJUDA, 'Quando procurar ajuda', 'Se a pessoa se machucar ou não conseguir se acalmar por muito tempo, procure atendimento. Se acontece com frequência, converse com a equipe de cuidado.', 'pedir-ajuda'),
        ],
        'fontes': [
            fonte(NAS_CRISES, 'Não julgar, dar tempo para se recuperar e reduzir a sobrecarga sensorial.'),
            fonte(
                (FonteGuia.TIPO_PROGRAMA_TEA, 'Sensory overload', 'Ambitious about Autism (Reino Unido)',
                 'https://www.ambitiousaboutautism.org.uk/understanding-autism/behaviour/sensory-overload'),
                'Sinais de sobrecarga sensorial e o que ajuda, com relatos de jovens autistas.',
            ),
            fonte(REAACT_SOBRECARGA, 'Dicas de autorregulação na sobrecarga, construídas com adultos autistas.'),
        ],
        'divergencias': 'Algumas pessoas preferem toque firme (como um abraço apertado) e outras não querem ser tocadas. Pergunte antes, quando a pessoa estiver bem.',
    },
    {
        'curador': 'rafael.tavares',
        'titulo': 'Conhecer uma escola nova',
        'resumo': 'Antecipe o trajeto e os espaços que você vai usar.',
        'caminho': Guia.CAMINHO_PREPARAR,
        'frases_busca': 'escola nova\nprimeiro dia de aula',
        'passos': [
            passo(P.TIPO_PASSO, 'Veja a entrada', 'Olhe uma foto da entrada e combine onde você vai encontrar a pessoa que vai receber você.', 'entrada-escolar'),
            passo(P.TIPO_PASSO, 'Faça um mapa curto', 'Marque a sala, o banheiro e um lugar onde você possa pedir ajuda.', 'mapa-da-escola'),
            passo(P.TIPO_PASSO, 'Combine o que fazer se mudar', 'Se a sala mudar, confira a nova informação e escolha se prefere ir acompanhado.', 'nova-sala'),
            passo(P.TIPO_PASSO, "Veja o trajeto", "Olhe no mapa por onde vai chegar e onde vai esperar antes de entrar.", "entrada-escolar"),
            passo(P.TIPO_PASSO, "Conheça os espaços", "Se puder visitar antes, encontre a sala, o banheiro e a saída no seu ritmo.", "mapa-da-escola"),
            passo(P.TIPO_PASSO, "Identifique uma pessoa de referência", "Combine com quem falar se não souber para onde ir.", "mapa-da-escola"),
            passo(P.TIPO_PASSO, "Combine como pedir uma pausa", "Escolha uma frase, um gesto ou um cartão que você possa usar na escola.", "mapa-da-escola"),
            passo(P.TIPO_PASSO, "Reveja o plano depois da visita", "Troque no mapa o que encontrou diferente e mantenha o que ajudou.", "nova-sala"),
        ],
        'fontes': [
            fonte(ESCOLA_TRANSICAO, 'Antecipar a transição escolar com informações sobre o novo ambiente e quem pode ajudar.'),
            fonte(NCAEP_APOIOS_VISUAIS, 'Usar apoios visuais para antecipar passos e organizar atividades.'),
        ],
    },
    {
        'curador': 'rafael.tavares',
        'titulo': 'Ir a uma festa',
        'resumo': 'Planeje a chegada, a pausa e a hora de voltar.',
        'caminho': Guia.CAMINHO_PREPARAR,
        'frases_busca': 'aniversário\nfesta barulhenta',
        'passos': [
            passo(P.TIPO_PASSO, 'Confira o convite', 'Veja com quem você vai, onde fica o lugar e como pode voltar antes, se quiser.', 'convite-festa'),
            passo(P.TIPO_PASSO, 'Combine uma pausa', 'Escolha um jeito de avisar que quer um pouco de sossego, como mostrar um cartão.', 'pausa-na-festa'),
            passo(P.TIPO_PASSO, 'Escolha como participar', 'Você pode cumprimentar de longe, ficar perto de alguém conhecido ou participar só de uma parte.', 'cumprimento-festa'),
            passo(P.TIPO_PASSO, "Confira como será o lugar", "Pergunte se a festa será ao ar livre ou em lugar fechado e como costuma ser o som.", "convite-festa"),
            passo(P.TIPO_PASSO, "Escolha uma hora de chegada", "Combine um horário e confira se você prefere chegar antes de a festa encher.", "convite-festa"),
            passo(P.TIPO_PASSO, "Combine o ponto de encontro", "Escolha com quem foi um lugar fácil de achar caso vocês se separem.", "cumprimento-festa"),
            passo(P.TIPO_PASSO, "Decida quando ir embora", "Avise se quer voltar mais cedo. Se mudar de ideia, pode combinar outra hora.", "pausa-na-festa"),
        ],
        'fontes': [
            fonte(ASPECT_TRANSICOES, 'Antecipar mudanças e considerar as diferenças sensoriais em ambientes novos.'),
            fonte(NCAEP_APOIOS_VISUAIS, 'Usar apoios visuais para antecipar passos e organizar atividades.'),
        ],
    },
    {
        'curador': 'rafael.tavares',
        'titulo': 'Esperar para ser atendido',
        'resumo': 'Monte um plano simples para uma espera de duração incerta.',
        'caminho': Guia.CAMINHO_PREPARAR,
        'frases_busca': 'esperar na fila\naguardar atendimento',
        'passos': [
            passo(P.TIPO_PASSO, 'Descubra como chamam', 'Pergunte se aparece um número no painel, se chamam pelo nome ou se alguém vai buscar você.', 'painel-atendimento'),
            passo(P.TIPO_PASSO, 'Escolha o que levar', 'Separe algo calmo que você queira usar enquanto espera.', 'passatempo-espera'),
            passo(P.TIPO_PASSO, 'Combine um plano para atrasos', 'Se a espera aumentar, pergunte se dá para aguardar perto da entrada ou voltar em um horário combinado.', 'horario-alternativo'),
            passo(P.TIPO_PASSO, "Pergunte quanto tempo pode levar", "Peça uma estimativa. Se ninguém souber, combine quando conferir de novo.", "painel-atendimento"),
            passo(P.TIPO_PASSO, "Escolha onde esperar", "Veja de qual lugar consegue acompanhar a chamada com menos barulho ou movimento.", "painel-atendimento"),
            passo(P.TIPO_PASSO, "Combine como receber o aviso", "Se esperar do lado de fora, confirme como vão avisar que chegou sua vez.", "horario-alternativo"),
        ],
        'fontes': [
            fonte(ASPECT_TRANSICOES, 'Conversar com antecedência sobre mudanças e combinar apoios com a própria pessoa.'),
            fonte(NCAEP_APOIOS_VISUAIS, 'Usar apoios visuais para antecipar passos e organizar atividades.'),
        ],
    },
    {
        'curador': 'rafael.tavares',
        'titulo': 'Preparar o lanche',
        'resumo': 'Uma sequência curta para separar e guardar o lanche.',
        'caminho': Guia.CAMINHO_ROTINA,
        'frases_busca': 'preparar lanche\norganizar lancheira',
        'passos': [
            passo(P.TIPO_PASSO, 'Escolha o lanche', 'Veja as opções que você conhece e escolha uma para colocar na lancheira.', 'escolher-lanche'),
            passo(P.TIPO_PASSO, 'Separe a bebida', 'Encha a garrafa ou escolha o que vai levar para beber.', 'garrafa-do-lanche'),
            passo(P.TIPO_PASSO, 'Deixe um lembrete', 'Guarde o lanche onde for adequado e marque na lista o que precisa pegar antes de sair.', 'lembrete-lancheira'),
            passo(P.TIPO_PASSO, "Confira antes de sair", "Pegue o lanche e a bebida, confira se os recipientes estão fechados e guarde-os na bolsa.", "lembrete-lancheira"),
        ],
        'fontes': [
            fonte(NCAEP_APOIOS_VISUAIS, 'Usar apoios visuais para antecipar passos e organizar atividades.'),
        ],
    },
    {
        'curador': 'rafael.tavares',
        'titulo': 'Organizar a saída de casa',
        'resumo': 'Confira o essencial antes de sair para um compromisso.',
        'caminho': Guia.CAMINHO_ROTINA,
        'frases_busca': 'sair de casa\nesquecer as chaves',
        'passos': [
            passo(P.TIPO_PASSO, 'Confira o compromisso', 'Veja a hora, o endereço e por onde você vai.', 'conferir-compromisso'),
            passo(P.TIPO_PASSO, 'Separe os itens', 'Coloque chaves, documento ou cartão de transporte perto da bolsa.', 'itens-da-saida'),
            passo(P.TIPO_PASSO, 'Faça a última conferência', 'Marque os itens da lista quando estiver com eles e leve a lista se quiser.', 'conferencia-na-porta'),
            passo(P.TIPO_PASSO, "Veja a previsão", "Confira se quer levar casaco ou guarda-chuva.", "conferir-compromisso"),
            passo(P.TIPO_PASSO, "Planeje a hora de sair", "Considere o tempo de trajeto e deixe um lembrete se for útil.", "conferir-compromisso"),
            passo(P.TIPO_PASSO, "Confira como chegar", "Separe o endereço ou deixe o mapa pronto no celular.", "conferir-compromisso"),
            passo(P.TIPO_PASSO, "Deixe a bolsa perto da saída", "Use um lugar combinado para encontrar os itens com facilidade.", "itens-da-saida"),
            passo(P.TIPO_PASSO, "Combine uma alternativa", "Veja o que pode fazer se perder o transporte ou se atrasar.", "conferir-compromisso"),
            passo(P.TIPO_PASSO, "Leve a confirmação do compromisso", "Confira se precisa mostrar um ingresso, documento ou mensagem ao chegar.", "itens-da-saida"),
        ],
        'fontes': [
            fonte(NCAEP_APOIOS_VISUAIS, 'Usar apoios visuais para antecipar passos e organizar atividades.'),
        ],
    },
    {
        'curador': 'rafael.tavares',
        'titulo': 'Separar a roupa do dia',
        'resumo': 'Escolha e organize as peças na ordem em que prefere vestir.',
        'caminho': Guia.CAMINHO_ROTINA,
        'frases_busca': 'escolher roupa\ntrocar de roupa',
        'passos': [
            passo(P.TIPO_PASSO, 'Escolha peças confortáveis', 'Olhe a previsão e escolha tecidos, cortes e etiquetas que sejam confortáveis para você.', 'roupa-confortavel'),
            passo(P.TIPO_PASSO, 'Deixe a sequência visível', 'Coloque as peças na ordem em que prefere usar ou faça cartões com as fotos delas.', 'ordem-das-roupas'),
            passo(P.TIPO_PASSO, 'Deixe uma alternativa', 'Se uma peça incomodar, troque pela alternativa que já deixou separada.', 'roupa-reserva'),
            passo(P.TIPO_PASSO, "Confira o que vai fazer", "Pense nos lugares que vai visitar e em quais peças funcionam para essas atividades.", "roupa-confortavel"),
            passo(P.TIPO_PASSO, "Separe os acessórios", "Se quiser levar um casaco, boné ou outra peça, deixe junto com a roupa escolhida.", "ordem-das-roupas"),
        ],
        'fontes': [
            fonte(NCAEP_APOIOS_VISUAIS, 'Usar apoios visuais para antecipar passos e organizar atividades.'),
        ],
    },
    {
        'curador': 'rafael.tavares',
        'titulo': 'O combinado mudou de repente',
        'resumo': 'Organize o que mudou e devolva espaço para escolher.',
        'caminho': Guia.CAMINHO_ACONTECEU,
        'frases_busca': 'mudaram o combinado\nplano cancelado',
        'foco': Guia.FOCO_DESCONFORTO,
        'passos': [
            passo(P.TIPO_POR_ONDE_COMECAR, 'Por onde começar', 'Diga em uma frase qual parte do plano mudou. Dê tempo para a pessoa processar antes de oferecer outro plano.', 'agenda-alterada'),
            passo(P.TIPO_PASSO, 'Mostre o que continua', 'Mostre no quadro o que segue valendo. Se a pessoa quiser escolher, ofereça duas opções reais.', 'plano-continua'),
            passo(P.TIPO_PASSO, 'Aceite uma pausa', 'Deixe a pessoa pedir mais tempo antes de decidir. Evite repetir a pergunta sem dar espaço para responder.', 'tempo-para-decidir'),
            passo(P.TIPO_PASSO, "Reconheça a mudança", "Dê espaço para a pessoa dizer como foi receber a notícia.", "agenda-alterada"),
            passo(P.TIPO_PASSO, "Separe o que já se sabe", "Diga o que está confirmado e o que ainda depende de resposta.", "agenda-alterada"),
            passo(P.TIPO_PASSO, "Apresente as opções por escrito", "Use cartões, desenho ou uma mensagem se esse formato for mais útil.", "plano-continua"),
            passo(P.TIPO_PASSO, "Combine quando falar de novo", "Pergunte quando a pessoa prefere retomar a conversa.", "tempo-para-decidir"),
            passo(P.TIPO_PASSO, "Ajuste apenas o necessário", "Retome o restante da sequência que ainda faz sentido.", "plano-continua"),
            passo(P.TIPO_PASSO, "Confira se a pessoa quer participar", "Deixe que ela decida se aceita o plano novo, se prefere outro ou se quer ficar de fora.", "plano-continua"),
            passo(P.TIPO_PASSO, "Atualize o lembrete", "Se a pessoa usa um quadro ou calendário, atualize o combinado com ela.", "agenda-alterada"),
        ],
        'fontes': [
            fonte(ASPECT_TRANSICOES, 'Comunicar mudanças e manter previsibilidade nas partes da rotina que continuam.'),
            fonte(AUTISTICA_CRISES, 'Reduzir demandas, oferecer espaço e usar comunicação simples quando a pessoa está sobrecarregada.'),
        ],
    },
    {
        'curador': 'rafael.tavares',
        'titulo': 'As pessoas ficaram olhando',
        'resumo': 'Reduza a exposição e respeite como a pessoa quer ser apoiada.',
        'caminho': Guia.CAMINHO_ACONTECEU,
        'frases_busca': 'todo mundo ficou olhando\ncomentários em público',
        'foco': Guia.FOCO_PRESSAO_SOCIAL,
        'passos': [
            passo(P.TIPO_POR_ONDE_COMECAR, 'Por onde começar', 'Fale com a pessoa diretamente e em voz baixa. Pergunte se prefere continuar onde está ou ir para um lugar com menos gente.', 'conversa-reservada'),
            passo(P.TIPO_PASSO, 'Dê espaço', 'Se ela concordar, peça que as outras pessoas deem espaço. Preserve a privacidade dela.', 'espaco-ao-redor'),
            passo(P.TIPO_PASSO, 'Siga a preferência dela', 'Se quiser ficar, ajude a retomar o que estava fazendo. Se quiser sair, acompanhe se ela pedir.', 'escolher-ficar-ou-sair'),
            passo(P.TIPO_PASSO, "Reduza as conversas ao redor", "Se várias pessoas tentarem ajudar, combine que só uma pessoa fale com ela de cada vez.", "conversa-reservada"),
            passo(P.TIPO_PASSO, "Pergunte quem ela quer por perto", "Ofereça companhia ou espaço conforme o que ela indicar.", "espaco-ao-redor"),
            passo(P.TIPO_PASSO, "Combine um sinal", "Se conversar for difícil, permita que ela aponte, mostre um cartão ou escreva o que prefere.", "conversa-reservada"),
            passo(P.TIPO_PASSO, "Responda a comentários sem expor ninguém", "Se for preciso falar com quem está por perto, diga apenas como podem dar espaço.", "espaco-ao-redor"),
            passo(P.TIPO_PASSO, "Proteja a privacidade", "Antes de compartilhar qualquer informação pessoal, pergunte o que ela quer que seja dito.", "espaco-ao-redor"),
            passo(P.TIPO_PASSO, "Escolha um lugar discreto", "Se ela preferir sair, indique opções próximas onde possa ir com calma.", "escolher-ficar-ou-sair"),
            passo(P.TIPO_PASSO, "Confira antes de chamar outra pessoa", "Pergunte se quer que alguém específico venha ajudar.", "conversa-reservada"),
            passo(P.TIPO_PASSO, "Converse depois, se ela quiser", "Quando estiver confortável, conversem sobre o que ajudou e o que pode mudar da próxima vez.", "escolher-ficar-ou-sair"),
        ],
        'fontes': [
            fonte(AUTISTICA_CRISES, 'Reduzir demandas, oferecer espaço e usar comunicação simples quando a pessoa está sobrecarregada.'),
        ],
    },
    {
        'curador': 'rafael.tavares',
        'titulo': 'A luz do lugar ficou incômoda',
        'resumo': 'Ofereça opções para diminuir o brilho sem impor uma decisão.',
        'caminho': Guia.CAMINHO_ACONTECEU,
        'frases_busca': 'luz muito forte\nclaridade incomoda',
        'foco': Guia.FOCO_DESCONFORTO,
        'passos': [
            passo(P.TIPO_POR_ONDE_COMECAR, 'Por onde começar', 'Pergunte se a pessoa quer mudar de lugar, baixar a luz ou fazer uma pausa.', 'ajuste-de-luz'),
            passo(P.TIPO_PASSO, 'Reduza o brilho quando possível', 'Se a pessoa concordar, apague a luz mais próxima ou procure um lugar com menos brilho.', 'baixar-o-brilho'),
            passo(P.TIPO_PASSO, 'Combine o retorno', 'Pergunte se quer voltar, fazer outra atividade ou esperar um pouco mais.', 'voltar-ou-esperar'),
            passo(P.TIPO_PASSO, "Descubra qual luz incomoda", "Pode ser a lâmpada direta, o reflexo ou o brilho da janela. Dê tempo para a pessoa indicar.", "ajuste-de-luz"),
            passo(P.TIPO_PASSO, "Ofereça uma posição diferente", "Veja se mudar de cadeira reduz o brilho sem interromper a atividade.", "ajuste-de-luz"),
            passo(P.TIPO_PASSO, "Pergunte sobre a janela", "Se for luz externa, pergunte se ela prefere fechar parcialmente a cortina ou ficar mais longe.", "baixar-o-brilho"),
            passo(P.TIPO_PASSO, "Evite mexer na luz sem avisar", "Diga primeiro o que você vai ajustar e espere a resposta.", "ajuste-de-luz"),
            passo(P.TIPO_PASSO, "Teste um ajuste por vez", "Depois de mudar uma coisa, pergunte se ficou melhor ou se prefere outra opção.", "baixar-o-brilho"),
            passo(P.TIPO_PASSO, "Combine um sinal para avisar", "Escolha com ela como indicar que o brilho voltou a incomodar.", "ajuste-de-luz"),
            passo(P.TIPO_PASSO, "Deixe preparar a volta", "Se ela quiser retornar, confirme quais ajustes precisam continuar.", "voltar-ou-esperar"),
            passo(P.TIPO_PASSO, "Ajude a falar com o responsável pelo local", "Se ela quiser, ajude a perguntar se é possível manter a iluminação mais confortável.", "baixar-o-brilho"),
            passo(P.TIPO_PASSO, "Revise o que funcionou", "Quando for conveniente, anote com a pessoa qual lugar ou ajuste funcionou para uma próxima visita.", "voltar-ou-esperar"),
        ],
        'fontes': [
            fonte(AUTISTICA_CRISES, 'Reduzir demandas, oferecer espaço e usar comunicação simples quando a pessoa está sobrecarregada.'),
        ],
    },
    {
        'curador': 'rafael.tavares',
        'titulo': 'Várias pessoas começaram a falar ao mesmo tempo',
        'resumo': 'Diminua as informações e devolva espaço para responder.',
        'caminho': Guia.CAMINHO_ACONTECEU,
        'frases_busca': 'muita gente falando\nvozes ao mesmo tempo',
        'foco': Guia.FOCO_DESCONFORTO,
        'passos': [
            passo(P.TIPO_POR_ONDE_COMECAR, 'Por onde começar', 'Pare de fazer novas perguntas. Se a pessoa quiser continuar a conversa, combine que fale uma pessoa por vez.', 'uma-voz-por-vez'),
            passo(P.TIPO_PASSO, 'Ofereça outro formato', 'Dê tempo para responder. Aceite que a pessoa prefira escrever, gesticular ou continuar depois.', 'resposta-por-escrito'),
            passo(P.TIPO_PASSO, 'Respeite a pausa', 'Se ela pedir para interromper, combine como retomar quando ela quiser.', 'pausa-na-conversa'),
            passo(P.TIPO_PASSO, "Reduza as perguntas", "Escolha uma pergunta necessária e dê tempo para a pessoa responder antes de continuar.", "uma-voz-por-vez"),
            passo(P.TIPO_PASSO, "Combine a ordem da conversa", "Diga quem vai falar primeiro e deixe as outras pessoas terminarem a vez de cada uma.", "uma-voz-por-vez"),
            passo(P.TIPO_PASSO, "Diminua conversas paralelas", "Se for possível, desligue o som ao fundo ou proponha conversar em outro lugar.", "pausa-na-conversa"),
            passo(P.TIPO_PASSO, "Permita que a pessoa indique sua vez", "Combine um gesto, um cartão ou uma mensagem para ela sinalizar quando quiser falar.", "resposta-por-escrito"),
            passo(P.TIPO_PASSO, "Resuma só o necessário", "Se a pessoa pedir, diga em poucas palavras o que já foi combinado.", "uma-voz-por-vez"),
            passo(P.TIPO_PASSO, "Deixe a informação disponível", "Escreva o combinado para que a pessoa possa ler mais tarde, se quiser.", "resposta-por-escrito"),
            passo(P.TIPO_PASSO, "Pergunte quanto da conversa ela quer retomar", "Combine se vale retomar um tópico por vez ou deixar o restante para depois.", "pausa-na-conversa"),
            passo(P.TIPO_PASSO, "Respeite quem prefere ouvir", "Permita que ela acompanhe a conversa sem obrigação de responder na hora.", "uma-voz-por-vez"),
            passo(P.TIPO_PASSO, "Confirme como enviar novidades", "Pergunte se ela prefere receber atualizações em texto ou conversar em outro momento.", "resposta-por-escrito"),
            passo(P.TIPO_PASSO, "Registre o que ajudou", "Se ela quiser, combinem como organizar a próxima conversa em grupo.", "pausa-na-conversa"),
        ],
        'fontes': [
            fonte(AUTISTICA_CRISES, 'Reduzir demandas, oferecer espaço e usar comunicação simples quando a pessoa está sobrecarregada.'),
        ],
    },
]


def criar_guias_demonstracao(curadores):
    """Cria os guias que ainda não existem (pelo título). Devolve quantos foram criados."""
    criados = 0
    for dados in GUIAS:
        dados = dict(dados)
        curador = curadores.get(dados.pop('curador'))
        if curador is None or Guia.objects.filter(titulo=dados['titulo']).exists():
            continue
        passos = dados.pop('passos')
        fontes = dados.pop('fontes')
        dados.setdefault('revisado_por', AVISO_REVISAO)
        guia = GuiaService.salvar(Guia(curador=curador), dados, passos=passos, fontes=fontes)
        if not GuiaService.erros_de_publicacao(guia):
            GuiaService.publicar(guia)
        criados += 1
    return criados
