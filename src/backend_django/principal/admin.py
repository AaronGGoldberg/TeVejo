from django.contrib import admin

from .models import MensagemSobreNos


@admin.register(MensagemSobreNos)
class MensagemSobreNosAdmin(admin.ModelAdmin):
    list_display = ('assunto', 'nome', 'recebida_em', 'lida')
    list_filter = ('lida',)
    search_fields = ('assunto', 'nome', 'email')
    readonly_fields = ('nome', 'email', 'assunto', 'mensagem', 'recebida_em')

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return False
