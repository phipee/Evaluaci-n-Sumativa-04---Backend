import re

from rest_framework import serializers

from .models import Categoria, Producto, Usuario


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
