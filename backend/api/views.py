from django.db import transaction
from django.db.models.deletion import ProtectedError
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.decorators import action
from rest_framework.mixins import CreateModelMixin, ListModelMixin, RetrieveModelMixin
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import GenericViewSet, ModelViewSet

from .models import Categoria, DetallePedido, Pedido, Producto, Usuario
from .permissions import (
    EsCliente,
    EsEncargadoOBarista,
    EsEncargadoOLectura,
)
from .serializers import (
    CategoriaSerializer,
    CrearPedidoSerializer,
    PedidoSerializer,
    ProductoSerializer,
    UsuarioMeSerializer,
)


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


class PedidoViewSet(
    CreateModelMixin,
    ListModelMixin,
    RetrieveModelMixin,
    GenericViewSet,
):
    queryset = Pedido.objects.all()
    serializer_class = PedidoSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        permissions = super().get_permissions()
        if self.action in ('create', 'cancelar'):
            permissions.append(EsCliente())
        elif self.action == 'avanzar_estado':
            permissions.append(EsEncargadoOBarista())
        return permissions

    def get_serializer_class(self):
        if self.action == 'create':
            return CrearPedidoSerializer
        return PedidoSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Pedido.objects.none()
        if user.rol == 'cliente':
            return (
                Pedido.objects.filter(cliente=user)
                .order_by('-fecha_creacion')
                .select_related('cliente')
                .prefetch_related('detalles__producto')
            )
        if user.rol in (Usuario.Rol.ENCARGADO, Usuario.Rol.BARISTA):
            queryset = (
                Pedido.objects.filter(
                    fecha_creacion__date=timezone.localdate()
                )
                .order_by('hora_retiro', '-fecha_creacion')
                .select_related('cliente')
                .prefetch_related('detalles__producto')
            )
            estado = self.request.query_params.get('estado')
            if estado:
                queryset = queryset.filter(estado=estado)
            return queryset
        return Pedido.objects.none()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        items = serializer.validated_data['items']
        cantidades_por_producto = {}
        for item in items:
            producto_id = item['producto_id']
            cantidades_por_producto[producto_id] = (
                cantidades_por_producto.get(producto_id, 0) + item['cantidad']
            )

        with transaction.atomic():
            productos = list(
                Producto.objects.select_for_update()
                .filter(pk__in=cantidades_por_producto)
                .order_by('pk')
            )
            productos_por_id = {producto.pk: producto for producto in productos}
            productos_faltantes = (
                set(cantidades_por_producto) - set(productos_por_id)
            )
            if productos_faltantes:
                ids = ', '.join(map(str, sorted(productos_faltantes)))
                raise serializers.ValidationError({
                    'items': f'No existen los productos con ID: {ids}.'
                })

            for producto_id, cantidad in cantidades_por_producto.items():
                producto = productos_por_id[producto_id]
                if not producto.disponible:
                    raise serializers.ValidationError({
                        'items': f'El producto {producto.codigo} no está disponible.'
                    })
                if producto.stock < cantidad:
                    raise serializers.ValidationError({
                        'items': f'Stock insuficiente para {producto.codigo}.'
                    })

            pedido = Pedido.objects.create(
                cliente=request.user,
                hora_retiro=serializer.validated_data['hora_retiro'],
                observacion=serializer.validated_data.get('observacion'),
            )
            total = 0
            for item in items:
                producto = productos_por_id[item['producto_id']]
                cantidad = item['cantidad']
                DetallePedido.objects.create(
                    pedido=pedido,
                    producto=producto,
                    cantidad=cantidad,
                    precio_unitario=producto.precio,
                )
                total += producto.precio * cantidad

            for producto_id, cantidad in cantidades_por_producto.items():
                producto = productos_por_id[producto_id]
                producto.stock -= cantidad
                producto.save(update_fields=['stock'])

            pedido.total = total
            pedido.save(update_fields=['total'])
            response_data = PedidoSerializer(pedido).data

        return Response(response_data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def cancelar(self, request, *args, **kwargs):
        pedido = self.get_object()
        with transaction.atomic():
            pedido = self.get_queryset().select_for_update().get(pk=pedido.pk)
            if pedido.estado != Pedido.Estado.PENDIENTE:
                return Response(
                    {'detail': 'Solo se pueden cancelar pedidos pendientes.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            detalles = list(pedido.detalles.all().order_by('producto_id', 'pk'))
            producto_ids = {detalle.producto_id for detalle in detalles}
            productos = {
                producto.pk: producto
                for producto in Producto.objects.select_for_update()
                .filter(pk__in=producto_ids)
                .order_by('pk')
            }
            for detalle in detalles:
                productos[detalle.producto_id].stock += detalle.cantidad
            for producto in productos.values():
                producto.save(update_fields=['stock'])

            pedido.estado = Pedido.Estado.CANCELADO
            pedido.save(update_fields=['estado'])
            response_data = PedidoSerializer(pedido).data
        return Response(response_data)

    @action(
        detail=True,
        methods=['patch'],
        url_path='avanzar-estado',
    )
    def avanzar_estado(self, request, *args, **kwargs):
        pedido = self.get_object()
        transiciones = {
            Pedido.Estado.PENDIENTE: Pedido.Estado.EN_PREPARACION,
            Pedido.Estado.EN_PREPARACION: Pedido.Estado.LISTO,
            Pedido.Estado.LISTO: Pedido.Estado.ENTREGADO,
        }

        with transaction.atomic():
            pedido = self.get_queryset().select_for_update().get(pk=pedido.pk)
            siguiente_estado = transiciones.get(pedido.estado)
            if siguiente_estado is None:
                return Response(
                    {'detail': 'No se puede avanzar más el estado de este pedido.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            pedido.estado = siguiente_estado
            pedido.save(update_fields=['estado'])
            response_data = PedidoSerializer(pedido).data
        return Response(response_data)
