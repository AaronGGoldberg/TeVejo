import json
from pathlib import Path

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


_HISTORIA = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def bastidores_sobre_nos(request):
    return Response(_HISTORIA, headers={"Cache-Control": "private, no-store"})
