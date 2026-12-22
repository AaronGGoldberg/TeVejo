from django.db import models


class MensagemSobreNos(models.Model):
    nome = models.CharField(max_length=100)
    email = models.EmailField()
    assunto = models.CharField(max_length=120)
    mensagem = models.TextField(max_length=3000)
    recebida_em = models.DateTimeField(auto_now_add=True)
    lida = models.BooleanField(default=False)

    class Meta:
        ordering = ['-recebida_em']
        verbose_name = 'Mensagem de Sobre nós'
        verbose_name_plural = 'Mensagens de Sobre nós'

    def __str__(self):
        return self.assunto
