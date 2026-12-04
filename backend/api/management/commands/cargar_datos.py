from django.core.management.base import BaseCommand
from django.db import transaction

from api.models import Categoria, Producto, Usuario


USERS = (
    {
        'username': 'encargado1',
        'email': 'encargado1@cafeteriafiores.local',
        'rol': Usuario.Rol.ENCARGADO,
        'is_staff': True,
        'password': 'FioresEncargado123!',
    },
    {
        'username': 'cliente1',
        'email': 'cliente1@cafeteriafiores.local',
        'rol': Usuario.Rol.CLIENTE,
        'is_staff': False,
        'password': 'FioresCliente123!',
    },
    {
        'username': 'cliente2',
        'email': 'cliente2@cafeteriafiores.local',
        'rol': Usuario.Rol.CLIENTE,
        'is_staff': False,
        'password': 'FioresCliente123!',
    },
    {
        'username': 'barista',
        'email': 'barista@cafeteriafiores.local',
        'rol': Usuario.Rol.BARISTA,
        'is_staff': False,
        'password': 'FioresBarista123!',
    }
)

CATEGORIES = {
    'Cafés calientes': 'Preparaciones de café servidas calientes.',
    'Bebidas frías': 'Cafés y otras bebidas servidas frías.',
    'Pastelería': 'Productos dulces de pastelería.',
    'Sándwiches': 'Sándwiches preparados al momento.',
}

PRODUCTS = (
    ('CAF-001', 'Espresso', 2000, 25, True, 'Cafés calientes'),
    ('CAF-002', 'Americano', 2500, 20, True, 'Cafés calientes'),
    ('CAF-003', 'Cappuccino', 3500, 18, True, 'Cafés calientes'),
    ('CAF-004', 'Latte', 3800, 18, True, 'Cafés calientes'),
    ('CAF-005', 'Moka', 4200, 12, True, 'Cafés calientes'),
    ('CAF-006', 'Macchiato', 3000, 14, True, 'Cafés calientes'),
    ('CAF-007', 'Café filtrado', 2200, 12, True, 'Cafés calientes'),
    ('CAF-008', 'Chocolate caliente', 3200, 10, True, 'Cafés calientes'),
    ('CAF-009', 'Cold brew', 4000, 12, True, 'Bebidas frías'),
    ('CAF-010', 'Iced latte', 4200, 10, True, 'Bebidas frías'),
    ('CAF-011', 'Frappé moka', 4800, 8, True, 'Bebidas frías'),
    ('CAF-012', 'Té helado', 2500, 10, True, 'Bebidas frías'),
    ('CAF-013', 'Croissant', 2800, 10, True, 'Pastelería'),
    ('CAF-014', 'Brownie', 2500, 8, True, 'Pastelería'),
    ('CAF-015', 'Cheesecake', 4500, 0, False, 'Pastelería'),
    ('CAF-016', 'Muffin de arándano', 2500, 0, False, 'Pastelería'),
    ('CAF-017', 'Sándwich de jamón y queso', 5200, 5, False, 'Sándwiches'),
    ('CAF-018', 'Sándwich vegetariano', 4800, 5, False, 'Sándwiches'),
    ('CAF-019', 'Alfajor', 1500, 20, True, 'Pastelería'),
    ('CAF-020', 'Galleta de avena', 1200, 15, True, 'Pastelería'),
)


class Command(BaseCommand):
    help = 'Carga usuarios, categorías y productos de prueba de Cafetería Fiores.'

    @transaction.atomic
    def handle(self, *args, **options):
        for user_data in USERS:
            username = user_data['username']
            password = user_data['password']
            defaults = {
                key: value
                for key, value in user_data.items()
                if key not in {'username', 'password'}
            }
            user, created = Usuario.objects.get_or_create(
                username=username,
                defaults=defaults,
            )
            if created or username == 'barista':
                user.rol = user_data['rol']
                user.set_password(password)
                user.save(update_fields=['rol', 'password'])

        categories = {}
        for name, description in CATEGORIES.items():
            category, _ = Categoria.objects.get_or_create(
                nombre=name,
                defaults={'descripcion': description},
            )
            categories[name] = category

        for code, name, price, stock, available, category_name in PRODUCTS:
            Producto.objects.get_or_create(
                codigo=code,
                defaults={
                    'nombre': name,
                    'precio': price,
                    'stock': stock,
                    'disponible': available,
                    'categoria': categories[category_name],
                },
            )

        self.stdout.write(self.style.SUCCESS(
            'Datos de prueba de Cafetería Fiores cargados.'
        ))
        self.stdout.write(
            'Credenciales: encargado1 / FioresEncargado123!; '
            'cliente1 y cliente2 / FioresCliente123!'
        )
