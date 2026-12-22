from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from config.throttles import ContatoThrottle
from .models import MensagemSobreNos


class ContatoSerializer(serializers.ModelSerializer):
    class Meta:
        model = MensagemSobreNos
        fields = ('nome', 'email', 'assunto', 'mensagem')


class ContatoSobreNosView(CreateAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ContatoThrottle]
    serializer_class = ContatoSerializer

    @extend_schema(responses={201: None})
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=status.HTTP_201_CREATED)
