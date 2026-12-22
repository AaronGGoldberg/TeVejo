from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name='MensagemSobreNos',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=100)),
                ('email', models.EmailField(max_length=254)),
                ('assunto', models.CharField(max_length=120)),
                ('mensagem', models.TextField(max_length=3000)),
                ('recebida_em', models.DateTimeField(auto_now_add=True)),
                ('lida', models.BooleanField(default=False)),
            ],
            options={
                'ordering': ['-recebida_em'],
                'verbose_name': 'Mensagem de Sobre nós',
                'verbose_name_plural': 'Mensagens de Sobre nós',
            },
        ),
    ]
