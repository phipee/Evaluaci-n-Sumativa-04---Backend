from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Categoria, DetallePedido, Pedido, Producto, Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Rol en Cafetería Fiores', {'fields': ('rol',)}),
    )
    list_display = UserAdmin.list_display + ('rol',)
    list_filter = UserAdmin.list_filter + ('rol',)


admin.site.register(Categoria)
admin.site.register(Producto)
admin.site.register(Pedido)
admin.site.register(DetallePedido)
