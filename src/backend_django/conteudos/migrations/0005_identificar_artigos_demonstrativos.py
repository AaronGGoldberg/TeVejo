from django.db import migrations, models
from django.db.models import Q


TITULOS_DA_CARGA = (
    "Sinais precoces do autismo",
    "Seletividade alimentar e TEA",
    "Comunicação alternativa",
    "Direitos na inclusão escolar",
    "Crises sensoriais e acolhimento",
    "Autismo na vida adulta",
    "Como organizar uma rotina visual",
    "Avaliação diagnóstica do TEA",
    "Terapia ocupacional e autonomia",
    "Sensibilidade a sons e luzes",
    "Acompanhante especializado na escola",
    "Brincadeiras e desenvolvimento",
    "Sono e autismo",
    "Entrevista de emprego e autismo",
    "Mitos e verdades sobre autismo",
    "Autismo em meninas e mulheres",
    "Perguntas para levar ao médico",
    "Transição para a vida adulta",
    "Comunicação com pessoas não falantes",
    "Passeios e acessibilidade sensorial",
    "Conversando sobre o diagnóstico",
)


def marcar_artigos_da_carga(apps, schema_editor):
    artigos = apps.get_model('conteudos', 'ConteudoEducacional')
    origem_demonstrativa = (
        Q(fonte='Material demonstrativo')
        | ~Q(capa_editorial='')
        | Q(curador__email__iendswith='@exemplo.tevejo.com')
    )
    artigos.objects.using(schema_editor.connection.alias).filter(
        origem_demonstrativa, titulo__in=TITULOS_DA_CARGA,
    ).update(demonstrativo=True)


class Migration(migrations.Migration):
    dependencies = [('conteudos', '0004_conteudo_salvo')]
    operations = [
        migrations.AddField(
            model_name='conteudoeducacional',
            name='demonstrativo',
            field=models.BooleanField(default=False, editable=False),
        ),
        migrations.RunPython(marcar_artigos_da_carga, migrations.RunPython.noop),
    ]
