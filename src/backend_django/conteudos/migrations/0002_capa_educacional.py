from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('conteudos', '0001_initial')]
    operations = [
        migrations.AddField('conteudoeducacional', 'imagem', models.ImageField(blank=True, upload_to='conteudos/')),
        migrations.AddField('conteudoeducacional', 'imagem_alt', models.CharField(blank=True, max_length=250)),
        migrations.AddField('conteudoeducacional', 'capa_editorial', models.SlugField(blank=True, editable=False)),
    ]
