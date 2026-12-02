from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Categoria, Producto, Usuario


class ApiStatusTests(TestCase):
    def test_root_returns_api_status(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            'status': 'ok',
            'message': 'Django API en funcionamiento',
        })


class CargarDatosTests(TestCase):
    def test_usuario_role_defaults_to_cliente(self):
        self.assertEqual(Usuario().rol, Usuario.Rol.CLIENTE)

    def test_command_is_idempotent_and_creates_required_fixtures(self):
        call_command('cargar_datos', stdout=StringIO())
        call_command('cargar_datos', stdout=StringIO())

        self.assertEqual(Usuario.objects.count(), 3)
        self.assertEqual(Categoria.objects.count(), 4)
        self.assertEqual(Producto.objects.count(), 20)

        encargado = Usuario.objects.get(username='encargado1')
        self.assertEqual(encargado.rol, Usuario.Rol.ENCARGADO)
        self.assertTrue(encargado.check_password('FioresEncargado123!'))
        self.assertEqual(
            Usuario.objects.filter(rol=Usuario.Rol.CLIENTE).count(),
            2,
        )
        for username in ('cliente1', 'cliente2'):
            cliente = Usuario.objects.get(username=username)
            self.assertTrue(cliente.check_password('FioresCliente123!'))
        self.assertEqual(
            set(Producto.objects.values_list('codigo', flat=True)),
            {f'CAF-{number:03d}' for number in range(1, 21)},
        )
        self.assertGreaterEqual(Producto.objects.filter(stock=0).count(), 2)
        self.assertGreaterEqual(
            Producto.objects.filter(disponible=False).count(),
            2,
        )
        self.assertTrue(
            all(
                1000 <= price <= 15000
                for price in Producto.objects.values_list('precio', flat=True)
            )
        )
