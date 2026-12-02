from datetime import time
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APITestCase

from .models import Categoria, DetallePedido, Pedido, Producto, Usuario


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


class CatalogoViewSetTests(APITestCase):
    def setUp(self):
        self.cliente = Usuario.objects.create_user(
            username='catalog-client',
            password='KnownPassword123!',
            rol=Usuario.Rol.CLIENTE,
        )
        self.encargado = Usuario.objects.create_user(
            username='catalog-manager',
            password='KnownPassword123!',
            rol=Usuario.Rol.ENCARGADO,
        )
        self.categoria = Categoria.objects.create(nombre='Café')
        self.producto = Producto.objects.create(
            codigo='CAF-001',
            nombre='Espresso',
            precio=1500,
            stock=5,
            categoria=self.categoria,
        )

    def test_catalog_requires_authentication(self):
        response = self.client.get('/api/categorias/')

        self.assertEqual(response.status_code, 401)

    def test_cliente_can_read_but_cannot_write(self):
        self.client.force_authenticate(user=self.cliente)

        self.assertEqual(self.client.get('/api/categorias/').status_code, 200)
        self.assertEqual(self.client.head('/api/categorias/').status_code, 200)
        self.assertEqual(
            self.client.options('/api/categorias/').status_code,
            200,
        )

        detail_url = f'/api/categorias/{self.categoria.pk}/'
        write_responses = (
            self.client.post(
                '/api/categorias/',
                {'nombre': 'Nueva categoría'},
                format='json',
            ),
            self.client.put(
                detail_url,
                {'nombre': 'Café modificado', 'descripcion': ''},
                format='json',
            ),
            self.client.patch(
                detail_url,
                {'nombre': 'Café modificado'},
                format='json',
            ),
            self.client.delete(detail_url),
        )
        self.assertTrue(
            all(response.status_code == 403 for response in write_responses)
        )

    def test_encargado_can_create_and_product_fields_are_validated(self):
        self.client.force_authenticate(user=self.encargado)
        category_response = self.client.post(
            '/api/categorias/',
            {'nombre': 'Pastelería', 'descripcion': 'Dulces'},
            format='json',
        )
        self.assertEqual(category_response.status_code, 201)

        valid_product = {
            'codigo': 'CAF-002',
            'nombre': 'Latte',
            'precio': 20000,
            'stock': 0,
            'disponible': True,
            'categoria': self.categoria.pk,
        }
        product_response = self.client.post(
            '/api/productos/',
            valid_product,
            format='json',
        )
        self.assertEqual(product_response.status_code, 201)
        self.assertEqual(product_response.data['categoria_nombre'], 'Café')

        invalid_values = (
            ('codigo', 'CAFE-003'),
            ('precio', 99),
            ('precio', 20001),
            ('stock', -1),
        )
        for field, value in invalid_values:
            payload = {
                **valid_product,
                'codigo': 'CAF-003',
                'nombre': 'Producto inválido',
                field: value,
            }
            response = self.client.post(
                '/api/productos/',
                payload,
                format='json',
            )
            self.assertEqual(response.status_code, 400)
            self.assertIn(field, response.data)

    def test_producto_search_and_exact_filters(self):
        otra_categoria = Categoria.objects.create(nombre='Bebidas frías')
        Producto.objects.create(
            codigo='CAF-002',
            nombre='Latte',
            precio=3000,
            stock=2,
            disponible=False,
            categoria=otra_categoria,
        )
        self.client.force_authenticate(user=self.cliente)

        response = self.client.get(
            '/api/productos/',
            {
                'search': 'CAF-001',
                'categoria': self.categoria.pk,
                'disponible': 'true',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['codigo'], 'CAF-001')

    def test_protected_deletes_return_conflict(self):
        self.client.force_authenticate(user=self.encargado)
        category_response = self.client.delete(
            f'/api/categorias/{self.categoria.pk}/'
        )
        self.assertEqual(category_response.status_code, 409)
        self.assertEqual(
            category_response.data['detail'],
            'No se puede eliminar porque tiene registros asociados.',
        )

        pedido = Pedido.objects.create(
            cliente=self.cliente,
            hora_retiro=time(hour=12),
        )
        DetallePedido.objects.create(
            pedido=pedido,
            producto=self.producto,
            cantidad=1,
            precio_unitario=self.producto.precio,
        )
        product_response = self.client.delete(
            f'/api/productos/{self.producto.pk}/'
        )
        self.assertEqual(product_response.status_code, 409)
        self.assertEqual(
            product_response.data['detail'],
            'No se puede eliminar porque tiene registros asociados.',
        )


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
