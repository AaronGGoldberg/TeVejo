from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAutorDoGuia(BasePermission):
    """Escrita só para o Curador que criou o guia (usar junto com `IsCurador`)."""

    message = 'Você só pode alterar guias que você mesmo criou.'

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        curador = getattr(request.user, 'curador', None)
        return curador is not None and obj.curador_id == curador.pk
