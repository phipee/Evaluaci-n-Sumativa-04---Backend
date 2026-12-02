from datetime import time, timedelta
import re

from django.utils import timezone
from rest_framework import serializers

from .models import Categoria, DetallePedido, Pedido, Producto, Usuario


class UsuarioMeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'rol',
        )
        read_only_fields = fields


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = '__all__'


class ProductoSerializer(serializers.ModelSerializer):
    stock = serializers.IntegerField(min_value=0)
    categoria_nombre = serializers.CharField(
        source='categoria.nombre',
        read_only=True,
    )

    class Meta:
        model = Producto
        fields = (
            'id',
            'codigo',
            'nombre',
            'precio',
            'stock',
            'disponible',
            'categoria',
            'categoria_nombre',
        )

    def validate_codigo(self, value):
        if re.fullmatch(r'CAF-\d{3}', value) is None:
            raise serializers.ValidationError(
                'El código debe tener el formato CAF-001.'
            )
        return value

    def validate_precio(self, value):
        if not 100 <= value <= 20000:
            raise serializers.ValidationError(
                'El precio debe estar entre 100 y 20000.'
            )
        return value


class DetallePedidoSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(
        source='producto.nombre',
        read_only=True,
    )
    producto_codigo = serializers.CharField(
        source='producto.codigo',
        read_only=True,
    )

    class Meta:
        model = DetallePedido
        fields = (
            'id',
            'producto',
            'producto_nombre',
            'producto_codigo',
            'cantidad',
            'precio_unitario',
        )
        read_only_fields = fields


class PedidoSerializer(serializers.ModelSerializer):
    cliente_username = serializers.CharField(
        source='cliente.username',
        read_only=True,
    )
    detalles = DetallePedidoSerializer(many=True, read_only=True)

    class Meta:
        model = Pedido
        fields = (
            'id',
            'cliente',
            'cliente_username',
            'fecha_creacion',
            'hora_retiro',
            'observacion',
            'estado',
            'total',
            'detalles',
        )
        read_only_fields = fields


class ItemPedidoSerializer(serializers.Serializer):
    producto_id = serializers.IntegerField(min_value=1)
    cantidad = serializers.IntegerField(min_value=1, max_value=10)


class CrearPedidoSerializer(serializers.Serializer):
    hora_retiro = serializers.TimeField()
    observacion = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
    )
    items = ItemPedidoSerializer(many=True, allow_empty=False)

    def validate_hora_retiro(self, value):
        if not time(8, 0) <= value <= time(18, 0):
            raise serializers.ValidationError(
                'La hora de retiro debe estar entre 08:00 y 18:00.'
            )

        now = timezone.localtime()
        retiro = now.replace(
            hour=value.hour,
            minute=value.minute,
            second=value.second,
            microsecond=value.microsecond,
        )
        if retiro < now + timedelta(minutes=20):
            raise serializers.ValidationError(
                'La hora de retiro debe tener al menos 20 minutos de anticipación.'
            )
        return value

    def validate(self, attrs):
        total_unidades = sum(item['cantidad'] for item in attrs['items'])
        if total_unidades > 10:
            raise serializers.ValidationError({
                'items': 'El pedido no puede superar 10 unidades en total.'
            })
        return attrs
