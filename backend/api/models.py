from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    class Rol(models.TextChoices):
        CLIENTE = 'cliente', 'Cliente'
        ENCARGADO = 'encargado', 'Encargado'
        BARISTA = 'barista', 'Barista'

    rol = models.CharField(
        max_length=9,
        choices=Rol.choices,
        default=Rol.CLIENTE,
    )

    def __str__(self):
        return self.username


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)
    precio = models.PositiveIntegerField()
    stock = models.PositiveIntegerField()
    disponible = models.BooleanField(default=True)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='productos',
    )

    def __str__(self):
        return f'{self.codigo} - {self.nombre}'


class Pedido(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = 'Pendiente', 'Pendiente'
        EN_PREPARACION = 'En preparación', 'En preparación'
        LISTO = 'Listo', 'Listo'
        ENTREGADO = 'Entregado', 'Entregado'
        CANCELADO = 'Cancelado', 'Cancelado'

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='pedidos',
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    hora_retiro = models.TimeField()
    observacion = models.TextField(blank=True, null=True)
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.PENDIENTE,
    )
    total = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f'Pedido {self.pk}'


class DetallePedido(models.Model):
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='detalles',
    )
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.PositiveIntegerField()

    def __str__(self):
        return f'{self.cantidad} x {self.producto}'
