from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('conteudos', '0002_capa_educacional')]
    operations = [
        migrations.AddField(
            model_name='conteudoeducacional',
            name='atualizado_em',
            field=models.DateTimeField(null=True, editable=False),
        ),
    ]
