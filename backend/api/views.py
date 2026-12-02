from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import UsuarioMeSerializer


class ApiStatusView(APIView):
    def get(self, request):
        return Response({
            'status': 'ok',
            'message': 'Django API en funcionamiento',
        })


class MeView(APIView):
    def get(self, request):
        serializer = UsuarioMeSerializer(request.user)
        return Response(serializer.data)
