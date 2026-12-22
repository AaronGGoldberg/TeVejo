from django.contrib import admin

from .models import FavoritoGuia, FonteGuia, Guia, PassoGuia, ProgressoRotina


class PassoGuiaInline(admin.TabularInline):
    model = PassoGuia
    extra = 0


class FonteGuiaInline(admin.TabularInline):
    model = FonteGuia
    extra = 0


@admin.register(Guia)
class GuiaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'caminho', 'foco', 'status', 'curador', 'publicado_em')
    list_filter = ('caminho', 'foco', 'status', 'envolve_saude_seguranca')
    search_fields = ('titulo', 'resumo', 'frases_busca')
    readonly_fields = ('criado_em', 'atualizado_em', 'publicado_em')
    inlines = [PassoGuiaInline, FonteGuiaInline]


@admin.register(FavoritoGuia)
class FavoritoGuiaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'guia', 'criado_em')


@admin.register(ProgressoRotina)
class ProgressoRotinaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'guia', 'passo_atual', 'atualizado_em')
