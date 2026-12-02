from django.db.models.deletion import ProtectedError
from rest_framework import status
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Categoria, Producto
from .permissions import EsEncargadoOLectura
from .serializers import CategoriaSerializer, ProductoSerializer, UsuarioMeSerializer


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


class CategoriaViewSet(ModelViewSet):
    queryset = Categoria.objects.all().order_by('nombre')
    serializer_class = CategoriaSerializer
    permission_classes = [EsEncargadoOLectura]

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {'detail': 'No se puede eliminar porque tiene registros asociados.'},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductoViewSet(ModelViewSet):
    queryset = Producto.objects.all().order_by('codigo')
    serializer_class = ProductoSerializer
    permission_classes = [EsEncargadoOLectura]
    search_fields = ['nombre', 'codigo']
    filterset_fields = ['categoria', 'disponible']

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {'detail': 'No se puede eliminar porque tiene registros asociados.'},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
