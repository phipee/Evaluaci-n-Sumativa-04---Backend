from datetime import datetime, time, timedelta
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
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

    def test_me_returns_barista_role(self):
        barista = Usuario.objects.create_user(
            username='barista',
            password='KnownPassword123!',
            rol=Usuario.Rol.BARISTA,
        )
        login_response = self.client.post(
            '/api/auth/login/',
            {'username': barista.username, 'password': 'KnownPassword123!'},
            format='json',
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {login_response.data["access"]}'
        )

        response = self.client.get('/api/me/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['rol'], Usuario.Rol.BARISTA)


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
        self.barista = Usuario.objects.create_user(
            username='catalog-barista',
            password='KnownPassword123!',
            rol=Usuario.Rol.BARISTA,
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

    def test_barista_can_read_but_cannot_write_catalog(self):
        self.client.force_authenticate(user=self.barista)
        category_url = f'/api/categorias/{self.categoria.pk}/'
        product_url = f'/api/productos/{self.producto.pk}/'
        product_data = {
            'codigo': 'CAF-002',
            'nombre': 'Latte',
            'precio': 2000,
            'stock': 5,
            'disponible': True,
            'categoria': self.categoria.pk,
        }

        self.assertEqual(self.client.get('/api/categorias/').status_code, 200)
        self.assertEqual(self.client.get('/api/productos/').status_code, 200)
        write_responses = (
            self.client.post(
                '/api/categorias/',
                {'nombre': 'Nueva categoría'},
                format='json',
            ),
            self.client.put(
                category_url,
                {'nombre': 'Café modificado', 'descripcion': ''},
                format='json',
            ),
            self.client.patch(
                category_url,
                {'nombre': 'Café modificado'},
                format='json',
            ),
            self.client.delete(category_url),
            self.client.post(
                '/api/productos/',
                product_data,
                format='json',
            ),
            self.client.put(product_url, product_data, format='json'),
            self.client.patch(
                product_url,
                {'nombre': 'Espresso modificado'},
                format='json',
            ),
            self.client.delete(product_url),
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


class PedidoViewSetTests(APITestCase):
    def setUp(self):
        self.cliente = Usuario.objects.create_user(
            username='pedido-client',
            password='KnownPassword123!',
            rol=Usuario.Rol.CLIENTE,
        )
        self.otro_cliente = Usuario.objects.create_user(
            username='other-client',
            password='KnownPassword123!',
            rol=Usuario.Rol.CLIENTE,
        )
        self.encargado = Usuario.objects.create_user(
            username='pedido-manager',
            password='KnownPassword123!',
            rol=Usuario.Rol.ENCARGADO,
        )
        self.barista = Usuario.objects.create_user(
            username='pedido-barista',
            password='KnownPassword123!',
            rol=Usuario.Rol.BARISTA,
        )
        self.categoria = Categoria.objects.create(nombre='Café para pedidos')
        self.producto = Producto.objects.create(
            codigo='CAF-101',
            nombre='Espresso para pedido',
            precio=1500,
            stock=10,
            categoria=self.categoria,
        )
        self.otro_producto = Producto.objects.create(
            codigo='CAF-102',
            nombre='Latte para pedido',
            precio=2500,
            stock=5,
            categoria=self.categoria,
        )
        self.no_disponible = Producto.objects.create(
            codigo='CAF-103',
            nombre='Producto no disponible',
            precio=1000,
            stock=5,
            disponible=False,
            categoria=self.categoria,
        )
        self.stock_bajo = Producto.objects.create(
            codigo='CAF-104',
            nombre='Producto con poco stock',
            precio=1000,
            stock=1,
            categoria=self.categoria,
        )
        self.now = timezone.make_aware(datetime(2025, 1, 1, 10, 0))

    def pedido_payload(self, items=None, hora_retiro='10:30:00'):
        if items is None:
            items = [{'producto_id': self.producto.pk, 'cantidad': 1}]
        return {'hora_retiro': hora_retiro, 'items': items}

    def crear_pedido(self, cliente=None, estado=Pedido.Estado.PENDIENTE):
        return Pedido.objects.create(
            cliente=cliente or self.cliente,
            hora_retiro=time(hour=12),
            estado=estado,
        )

    def test_pedidos_require_authentication(self):
        response = self.client.get('/api/pedidos/')

        self.assertEqual(response.status_code, 401)

    def test_cliente_only_sees_and_can_retrieve_own_orders(self):
        pedido_propio = self.crear_pedido()
        pedido_ajeno = self.crear_pedido(cliente=self.otro_cliente)
        self.client.force_authenticate(user=self.cliente)

        response = self.client.get('/api/pedidos/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['id'], pedido_propio.pk)

        own_detail = self.client.get(f'/api/pedidos/{pedido_propio.pk}/')
        other_detail = self.client.get(f'/api/pedidos/{pedido_ajeno.pk}/')
        self.assertEqual(own_detail.status_code, 200)
        self.assertEqual(other_detail.status_code, 404)

    def test_encargado_sees_only_today_and_can_filter_by_state(self):
        pedido_pendiente = self.crear_pedido()
        pedido_listo = self.crear_pedido(estado=Pedido.Estado.LISTO)
        pedido_antiguo = self.crear_pedido()
        Pedido.objects.filter(pk=pedido_antiguo.pk).update(
            fecha_creacion=timezone.now() - timedelta(days=1)
        )
        self.client.force_authenticate(user=self.encargado)

        response = self.client.get('/api/pedidos/')
        filtered_response = self.client.get(
            '/api/pedidos/',
            {'estado': Pedido.Estado.LISTO},
        )

        self.assertEqual(response.data['count'], 2)
        self.assertEqual(
            {item['id'] for item in response.data['results']},
            {pedido_pendiente.pk, pedido_listo.pk},
        )
        self.assertEqual(filtered_response.data['count'], 1)
        self.assertEqual(
            filtered_response.data['results'][0]['id'],
            pedido_listo.pk,
        )

    def test_barista_sees_only_today_orders_and_can_filter_by_state(self):
        pedido_pendiente = self.crear_pedido()
        pedido_listo = self.crear_pedido(estado=Pedido.Estado.LISTO)
        pedido_antiguo = self.crear_pedido()
        Pedido.objects.filter(pk=pedido_antiguo.pk).update(
            fecha_creacion=timezone.now() - timedelta(days=1)
        )
        self.client.force_authenticate(user=self.barista)

        response = self.client.get('/api/pedidos/')
        filtered_response = self.client.get(
            '/api/pedidos/',
            {'estado': Pedido.Estado.LISTO},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(
            {item['id'] for item in response.data['results']},
            {pedido_pendiente.pk, pedido_listo.pk},
        )
        self.assertEqual(filtered_response.data['count'], 1)
        self.assertEqual(
            filtered_response.data['results'][0]['id'],
            pedido_listo.pk,
        )

    def test_only_clients_can_create_and_creation_updates_stock_and_total(self):
        self.client.force_authenticate(user=self.encargado)
        manager_response = self.client.post(
            '/api/pedidos/',
            self.pedido_payload(),
            format='json',
        )
        self.assertEqual(manager_response.status_code, 403)

        self.client.force_authenticate(user=self.cliente)
        payload = self.pedido_payload([
            {'producto_id': self.producto.pk, 'cantidad': 2},
            {'producto_id': self.otro_producto.pk, 'cantidad': 1},
        ], hora_retiro='10:20:00')
        with patch('api.serializers.timezone.localtime', return_value=self.now):
            response = self.client.post(
                '/api/pedidos/',
                payload,
                format='json',
            )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['cliente'], self.cliente.pk)
        self.assertEqual(response.data['cliente_username'], self.cliente.username)
        self.assertEqual(response.data['estado'], Pedido.Estado.PENDIENTE)
        self.assertEqual(response.data['total'], 5500)
        self.assertEqual(len(response.data['detalles']), 2)
        self.assertEqual(response.data['detalles'][0]['producto_codigo'], 'CAF-101')
        self.producto.refresh_from_db()
        self.otro_producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 8)
        self.assertEqual(self.otro_producto.stock, 4)

    def test_creation_validates_empty_items_time_and_total_quantity(self):
        self.client.force_authenticate(user=self.cliente)
        payloads = (
            (self.pedido_payload(items=[]), 'items'),
            (self.pedido_payload(hora_retiro='07:59:00'), 'hora_retiro'),
            (self.pedido_payload(hora_retiro='10:19:00'), 'hora_retiro'),
            (
                self.pedido_payload([
                    {'producto_id': self.producto.pk, 'cantidad': 6},
                    {'producto_id': self.otro_producto.pk, 'cantidad': 5},
                ]),
                'items',
            ),
            (
                self.pedido_payload([
                    {'producto_id': self.producto.pk, 'cantidad': 11},
                ]),
                'items',
            ),
        )
        with patch('api.serializers.timezone.localtime', return_value=self.now):
            for payload, error_field in payloads:
                response = self.client.post(
                    '/api/pedidos/',
                    payload,
                    format='json',
                )
                self.assertEqual(response.status_code, 400)
                self.assertIn(error_field, response.data)

        self.assertEqual(Pedido.objects.count(), 0)

    def test_invalid_products_roll_back_without_creating_order_or_changing_stock(self):
        self.client.force_authenticate(user=self.cliente)
        payloads = (
            [
                {'producto_id': self.producto.pk, 'cantidad': 2},
                {'producto_id': self.stock_bajo.pk, 'cantidad': 2},
            ],
            [{'producto_id': self.no_disponible.pk, 'cantidad': 1}],
            [{'producto_id': 999999, 'cantidad': 1}],
        )
        with patch('api.serializers.timezone.localtime', return_value=self.now):
            for items in payloads:
                response = self.client.post(
                    '/api/pedidos/',
                    self.pedido_payload(items),
                    format='json',
                )
                self.assertEqual(response.status_code, 400)
                self.assertIn('items', response.data)

        self.assertEqual(Pedido.objects.count(), 0)
        self.producto.refresh_from_db()
        self.stock_bajo.refresh_from_db()
        self.assertEqual(self.producto.stock, 10)
        self.assertEqual(self.stock_bajo.stock, 1)

    def test_pickup_time_accepts_business_hour_boundaries(self):
        self.client.force_authenticate(user=self.cliente)
        local_times = (
            timezone.make_aware(datetime(2025, 1, 1, 7, 40)),
            timezone.make_aware(datetime(2025, 1, 1, 17, 40)),
        )
        with patch(
            'api.serializers.timezone.localtime',
            side_effect=local_times,
        ):
            start_response = self.client.post(
                '/api/pedidos/',
                self.pedido_payload(
                    hora_retiro='08:00:00',
                ),
                format='json',
            )
            end_response = self.client.post(
                '/api/pedidos/',
                self.pedido_payload(
                    items=[{
                        'producto_id': self.otro_producto.pk,
                        'cantidad': 1,
                    }],
                    hora_retiro='18:00:00',
                ),
                format='json',
            )

        self.assertEqual(start_response.status_code, 201)
        self.assertEqual(end_response.status_code, 201)

    def test_cancelation_restores_stock_and_rejects_non_pending_orders(self):
        pedido = self.crear_pedido()
        DetallePedido.objects.create(
            pedido=pedido,
            producto=self.producto,
            cantidad=3,
            precio_unitario=1200,
        )
        Producto.objects.filter(pk=self.producto.pk).update(stock=7)
        self.client.force_authenticate(user=self.cliente)

        response = self.client.post(
            f'/api/pedidos/{pedido.pk}/cancelar/',
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['estado'], Pedido.Estado.CANCELADO)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 10)

        repeated_response = self.client.post(
            f'/api/pedidos/{pedido.pk}/cancelar/',
            format='json',
        )
        self.assertEqual(repeated_response.status_code, 400)

    def test_cancel_requires_owner_and_advance_requires_encargado(self):
        pedido = self.crear_pedido()
        self.client.force_authenticate(user=self.otro_cliente)
        cancel_response = self.client.post(
            f'/api/pedidos/{pedido.pk}/cancelar/',
            format='json',
        )
        advance_response = self.client.patch(
            f'/api/pedidos/{pedido.pk}/avanzar-estado/',
            format='json',
        )

        self.assertEqual(cancel_response.status_code, 404)
        self.assertEqual(advance_response.status_code, 403)

    def test_encargado_advances_states_in_order_and_rejects_terminal_states(self):
        pedido = self.crear_pedido()
        self.client.force_authenticate(user=self.encargado)
        url = f'/api/pedidos/{pedido.pk}/avanzar-estado/'

        for expected_state in (
            Pedido.Estado.EN_PREPARACION,
            Pedido.Estado.LISTO,
            Pedido.Estado.ENTREGADO,
        ):
            response = self.client.patch(url, format='json')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data['estado'], expected_state)

        delivered_response = self.client.patch(url, format='json')
        self.assertEqual(delivered_response.status_code, 400)
        self.assertEqual(
            delivered_response.data['detail'],
            'No se puede avanzar más el estado de este pedido.',
        )

        canceled_order = self.crear_pedido(estado=Pedido.Estado.CANCELADO)
        canceled_response = self.client.patch(
            f'/api/pedidos/{canceled_order.pk}/avanzar-estado/',
            format='json',
        )
        self.assertEqual(canceled_response.status_code, 400)

    def test_barista_advances_order_through_all_active_states(self):
        pedido = self.crear_pedido()
        self.client.force_authenticate(user=self.barista)
        url = f'/api/pedidos/{pedido.pk}/avanzar-estado/'

        for expected_state in (
            Pedido.Estado.EN_PREPARACION,
            Pedido.Estado.LISTO,
            Pedido.Estado.ENTREGADO,
        ):
            response = self.client.patch(url, format='json')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data['estado'], expected_state)

        delivered_response = self.client.patch(url, format='json')
        self.assertEqual(delivered_response.status_code, 400)

class CargarDatosTests(TestCase):
    def test_usuario_role_defaults_to_cliente(self):
        self.assertEqual(Usuario().rol, Usuario.Rol.CLIENTE)

    def test_command_updates_existing_barista_credentials(self):
        barista = Usuario.objects.create_user(
            username='barista',
            password='OldBaristaPassword123!',
            rol=Usuario.Rol.CLIENTE,
        )

        call_command('cargar_datos', stdout=StringIO())

        barista.refresh_from_db()
        self.assertEqual(barista.rol, Usuario.Rol.BARISTA)
        self.assertTrue(barista.check_password('FioresBarista123!'))

    def test_command_is_idempotent_and_creates_required_fixtures(self):
        call_command('cargar_datos', stdout=StringIO())
        call_command('cargar_datos', stdout=StringIO())

        self.assertEqual(Usuario.objects.count(), 4)
        self.assertEqual(Categoria.objects.count(), 4)
        self.assertEqual(Producto.objects.count(), 20)

        encargado = Usuario.objects.get(username='encargado1')
        self.assertEqual(encargado.rol, Usuario.Rol.ENCARGADO)
        self.assertTrue(encargado.check_password('FioresEncargado123!'))
        barista = Usuario.objects.get(username='barista')
        self.assertEqual(barista.rol, Usuario.Rol.BARISTA)
        self.assertTrue(barista.check_password('FioresBarista123!'))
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
