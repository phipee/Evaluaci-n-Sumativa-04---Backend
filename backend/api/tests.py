from django.test import TestCase


class ApiStatusTests(TestCase):
    def test_root_returns_api_status(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            'status': 'ok',
            'message': 'Django API en funcionamiento',
        })
