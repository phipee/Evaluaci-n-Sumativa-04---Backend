from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APITestCase

from .models import Categoria, Producto, Usuario


class ApiStatusTests(APITestCase):
    def test_root_requires_authentication(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 401)


class JwtAuthenticationTests(APITestCase):
    def setUp(self):
        self.user = Usuario.objects.create_user(
            username='jwt-client',
            password='KnownPassword123!',
            email='jwt-client@example.com',
            first_name='Test',
            last_name='Client',
        )

    def test_login_me_and_refresh(self):
        login_response = self.client.post(
            '/api/auth/login/',
            {'username': self.user.username, 'password': 'KnownPassword123!'},
            format='json',
        )

        self.assertEqual(login_response.status_code, 200)
        self.assertIn('access', login_response.data)
        self.assertIn('refresh', login_response.data)

        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {login_response.data["access"]}'
        )
        me_response = self.client.get('/api/me/')

        self.assertEqual(me_response.status_code, 200)
        self.assertEqual(me_response.data, {
            'id': self.user.pk,
            'username': 'jwt-client',
            'email': 'jwt-client@example.com',
            'first_name': 'Test',
            'last_name': 'Client',
            'rol': Usuario.Rol.CLIENTE,
        })

        self.client.credentials()
        refresh_response = self.client.post(
            '/api/auth/refresh/',
            {'refresh': login_response.data['refresh']},
            format='json',
        )

        self.assertEqual(refresh_response.status_code, 200)
        self.assertIn('access', refresh_response.data)

    def test_me_requires_authentication(self):
        response = self.client.get('/api/me/')

        self.assertEqual(response.status_code, 401)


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
