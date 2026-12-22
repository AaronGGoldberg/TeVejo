from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve
from rest_framework_simplejwt.views import TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from config.throttles import RefreshThrottle
from principal.bastidores import bastidores_sobre_nos
from principal.contato import ContatoSobreNosView
from principal.views import health, servicos_saude


class RenovarTokenView(TokenRefreshView):
    """Renova o access token (com limite de tentativas por IP)."""

    throttle_classes = [RefreshThrottle]


admin.site.site_header = "TeVejo · Administração"
admin.site.site_title = "TeVejo"
admin.site.index_title = "Painel de administração"

urlpatterns = [
    # Healthcheck (Docker, Playwright e App Service)
    path("api/sobre-nos/bastidores/", bastidores_sobre_nos, name="bastidores-sobre-nos"),
    path("api/sobre-nos/contato/", ContatoSobreNosView.as_view(), name="contato-sobre-nos"),
    path("api/health/", health, name="health"),
    path("api/servicos-saude/", servicos_saude, name="servicos-saude"),

    # Painel de administração em endereço configurável (DJANGO_ADMIN_URL).
    path(f"{settings.ADMIN_URL}/", admin.site.urls),
    # Renova o access token JWT emitido pelo Login (CDU001)
    path("api/token/refresh/", RenovarTokenView.as_view(), name="api_token_refresh"),

    path("api/comunidades/", include("comunidades.urls")),
    path('api/conteudos/', include('conteudos.urls')),
    path('api/guias/', include('guias.urls')),
    path('api/usuarios/', include('usuarios.urls')),


    # Uploads (fotos, ícones, banners). O `static()` do Django só funciona com
    # DEBUG=True; servimos sempre para a imagem Docker também exibir as mídias.
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]

# Swagger e esquema da API: só em desenvolvimento (ou com DJANGO_EXPOSE_DOCS=True).
if settings.EXPOR_DOCUMENTACAO_DA_API:
    urlpatterns += [
        path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
        path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    ]
