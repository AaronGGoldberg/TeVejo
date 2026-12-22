from django.db import migrations


GUIAS = (
    ("Conhecer uma escola nova", ("entrada-escolar", "mapa-da-escola", "nova-sala"), (
        ("Veja o trajeto", "Olhe no mapa por onde vai chegar e onde vai esperar antes de entrar.", "entrada-escolar"),
        ("Conheça os espaços", "Se puder visitar antes, encontre a sala, o banheiro e a saída no seu ritmo.", "mapa-da-escola"),
        ("Identifique uma pessoa de referência", "Combine com quem falar se não souber para onde ir.", "mapa-da-escola"),
        ("Combine como pedir uma pausa", "Escolha uma frase, um gesto ou um cartão que você possa usar na escola.", "mapa-da-escola"),
        ("Reveja o plano depois da visita", "Troque no mapa o que encontrou diferente e mantenha o que ajudou.", "nova-sala"),
    )),
    ("Ir a uma festa", ("convite-festa", "pausa-na-festa", "cumprimento-festa"), (
        ("Confira como será o lugar", "Pergunte se a festa será ao ar livre ou em lugar fechado e como costuma ser o som.", "convite-festa"),
        ("Escolha uma hora de chegada", "Combine um horário e confira se você prefere chegar antes de a festa encher.", "convite-festa"),
        ("Combine o ponto de encontro", "Escolha com quem foi um lugar fácil de achar caso vocês se separem.", "cumprimento-festa"),
        ("Decida quando ir embora", "Avise se quer voltar mais cedo. Se mudar de ideia, pode combinar outra hora.", "pausa-na-festa"),
    )),
    ("Esperar para ser atendido", ("painel-atendimento", "passatempo-espera", "horario-alternativo"), (
        ("Pergunte quanto tempo pode levar", "Peça uma estimativa. Se ninguém souber, combine quando conferir de novo.", "painel-atendimento"),
        ("Escolha onde esperar", "Veja de qual lugar consegue acompanhar a chamada com menos barulho ou movimento.", "painel-atendimento"),
        ("Combine como receber o aviso", "Se esperar do lado de fora, confirme como vão avisar que chegou sua vez.", "horario-alternativo"),
    )),
    ("Preparar o lanche", ("escolher-lanche", "garrafa-do-lanche", "lembrete-lancheira"), (
        ("Confira antes de sair", "Pegue o lanche e a bebida, confira se os recipientes estão fechados e guarde-os na bolsa.", "lembrete-lancheira"),
    )),
    ("Organizar a saída de casa", ("conferir-compromisso", "itens-da-saida", "conferencia-na-porta"), (
        ("Veja a previsão", "Confira se quer levar casaco ou guarda-chuva.", "conferir-compromisso"),
        ("Planeje a hora de sair", "Considere o tempo de trajeto e deixe um lembrete se for útil.", "conferir-compromisso"),
        ("Confira como chegar", "Separe o endereço ou deixe o mapa pronto no celular.", "conferir-compromisso"),
        ("Deixe a bolsa perto da saída", "Use um lugar combinado para encontrar os itens com facilidade.", "itens-da-saida"),
        ("Combine uma alternativa", "Veja o que pode fazer se perder o transporte ou se atrasar.", "conferir-compromisso"),
        ("Leve a confirmação do compromisso", "Confira se precisa mostrar um ingresso, documento ou mensagem ao chegar.", "itens-da-saida"),
    )),
    ("Separar a roupa do dia", ("roupa-confortavel", "ordem-das-roupas", "roupa-reserva"), (
        ("Confira o que vai fazer", "Pense nos lugares que vai visitar e em quais peças funcionam para essas atividades.", "roupa-confortavel"),
        ("Separe os acessórios", "Se quiser levar um casaco, boné ou outra peça, deixe junto com a roupa escolhida.", "ordem-das-roupas"),
    )),
    ("O combinado mudou de repente", ("agenda-alterada", "plano-continua", "tempo-para-decidir"), (
        ("Reconheça a mudança", "Dê espaço para a pessoa dizer como foi receber a notícia.", "agenda-alterada"),
        ("Separe o que já se sabe", "Diga o que está confirmado e o que ainda depende de resposta.", "agenda-alterada"),
        ("Apresente as opções por escrito", "Use cartões, desenho ou uma mensagem se esse formato for mais útil.", "plano-continua"),
        ("Combine quando falar de novo", "Pergunte quando a pessoa prefere retomar a conversa.", "tempo-para-decidir"),
        ("Ajuste apenas o necessário", "Retome o restante da sequência que ainda faz sentido.", "plano-continua"),
        ("Confira se a pessoa quer participar", "Deixe que ela decida se aceita o plano novo, se prefere outro ou se quer ficar de fora.", "plano-continua"),
        ("Atualize o lembrete", "Se a pessoa usa um quadro ou calendário, atualize o combinado com ela.", "agenda-alterada"),
    )),
    ("As pessoas ficaram olhando", ("conversa-reservada", "espaco-ao-redor", "escolher-ficar-ou-sair"), (
        ("Reduza as conversas ao redor", "Se várias pessoas tentarem ajudar, combine que só uma pessoa fale com ela de cada vez.", "conversa-reservada"),
        ("Pergunte quem ela quer por perto", "Ofereça companhia ou espaço conforme o que ela indicar.", "espaco-ao-redor"),
        ("Combine um sinal", "Se conversar for difícil, permita que ela aponte, mostre um cartão ou escreva o que prefere.", "conversa-reservada"),
        ("Responda a comentários sem expor ninguém", "Se for preciso falar com quem está por perto, diga apenas como podem dar espaço.", "espaco-ao-redor"),
        ("Proteja a privacidade", "Antes de compartilhar qualquer informação pessoal, pergunte o que ela quer que seja dito.", "espaco-ao-redor"),
        ("Escolha um lugar discreto", "Se ela preferir sair, indique opções próximas onde possa ir com calma.", "escolher-ficar-ou-sair"),
        ("Confira antes de chamar outra pessoa", "Pergunte se quer que alguém específico venha ajudar.", "conversa-reservada"),
        ("Converse depois, se ela quiser", "Quando estiver confortável, conversem sobre o que ajudou e o que pode mudar da próxima vez.", "escolher-ficar-ou-sair"),
    )),
    ("A luz do lugar ficou incômoda", ("ajuste-de-luz", "baixar-o-brilho", "voltar-ou-esperar"), (
        ("Descubra qual luz incomoda", "Pode ser a lâmpada direta, o reflexo ou o brilho da janela. Dê tempo para a pessoa indicar.", "ajuste-de-luz"),
        ("Ofereça uma posição diferente", "Veja se mudar de cadeira reduz o brilho sem interromper a atividade.", "ajuste-de-luz"),
        ("Pergunte sobre a janela", "Se for luz externa, pergunte se ela prefere fechar parcialmente a cortina ou ficar mais longe.", "baixar-o-brilho"),
        ("Evite mexer na luz sem avisar", "Diga primeiro o que você vai ajustar e espere a resposta.", "ajuste-de-luz"),
        ("Teste um ajuste por vez", "Depois de mudar uma coisa, pergunte se ficou melhor ou se prefere outra opção.", "baixar-o-brilho"),
        ("Combine um sinal para avisar", "Escolha com ela como indicar que o brilho voltou a incomodar.", "ajuste-de-luz"),
        ("Deixe preparar a volta", "Se ela quiser retornar, confirme quais ajustes precisam continuar.", "voltar-ou-esperar"),
        ("Ajude a falar com o responsável pelo local", "Se ela quiser, ajude a perguntar se é possível manter a iluminação mais confortável.", "baixar-o-brilho"),
        ("Revise o que funcionou", "Quando for conveniente, anote com a pessoa qual lugar ou ajuste funcionou para uma próxima visita.", "voltar-ou-esperar"),
    )),
    ("Várias pessoas começaram a falar ao mesmo tempo", ("uma-voz-por-vez", "resposta-por-escrito", "pausa-na-conversa"), (
        ("Reduza as perguntas", "Escolha uma pergunta necessária e dê tempo para a pessoa responder antes de continuar.", "uma-voz-por-vez"),
        ("Combine a ordem da conversa", "Diga quem vai falar primeiro e deixe as outras pessoas terminarem a vez de cada uma.", "uma-voz-por-vez"),
        ("Diminua conversas paralelas", "Se for possível, desligue o som ao fundo ou proponha conversar em outro lugar.", "pausa-na-conversa"),
        ("Permita que a pessoa indique sua vez", "Combine um gesto, um cartão ou uma mensagem para ela sinalizar quando quiser falar.", "resposta-por-escrito"),
        ("Resuma só o necessário", "Se a pessoa pedir, diga em poucas palavras o que já foi combinado.", "uma-voz-por-vez"),
        ("Deixe a informação disponível", "Escreva o combinado para que a pessoa possa ler mais tarde, se quiser.", "resposta-por-escrito"),
        ("Pergunte quanto da conversa ela quer retomar", "Combine se vale retomar um tópico por vez ou deixar o restante para depois.", "pausa-na-conversa"),
        ("Respeite quem prefere ouvir", "Permita que ela acompanhe a conversa sem obrigação de responder na hora.", "uma-voz-por-vez"),
        ("Confirme como enviar novidades", "Pergunte se ela prefere receber atualizações em texto ou conversar em outro momento.", "resposta-por-escrito"),
        ("Registre o que ajudou", "Se ela quiser, combinem como organizar a próxima conversa em grupo.", "pausa-na-conversa"),
    )),
)


def ampliar_cartoes(apps, schema_editor):
    banco = schema_editor.connection.alias
    Guia = apps.get_model('guias', 'Guia')
    Passo = apps.get_model('guias', 'PassoGuia')
    for titulo, ilustracoes, adicionais in GUIAS:
        guias = Guia.objects.using(banco).filter(
            titulo=titulo,
            curador__username='rafael.tavares',
            revisado_por__startswith='Exemplo de demonstração para testar a aba.',
        )
        for guia in guias:
            passos = Passo.objects.using(banco).filter(guia_id=guia.pk)
            atuais = tuple(passos.order_by('ordem').values_list('ordem', 'ilustracao'))
            if atuais != tuple(enumerate(ilustracoes, start=1)):
                continue
            Passo.objects.using(banco).bulk_create([
                Passo(guia_id=guia.pk, ordem=ordem, tipo='passo', titulo=nome, texto=texto, ilustracao=arte)
                for ordem, (nome, texto, arte) in enumerate(adicionais, start=4)
            ])


class Migration(migrations.Migration):
    dependencies = [('guias', '0002_ilustracoes_novos_guias')]
    operations = [migrations.RunPython(ampliar_cartoes, migrations.RunPython.noop)]
