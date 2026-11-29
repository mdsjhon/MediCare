from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from django.db.utils import DatabaseError


class TestesDisponibilidade(TestCase):

    def test_ct138_health_check_online(self):
        resposta = self.client.get(
            reverse('health_check')
        )

        self.assertEqual(resposta.status_code, 200)

        dados = resposta.json()

        self.assertEqual(dados['sistema'], 'MediCare')
        self.assertEqual(dados['status'], 'online')

    def test_ct139_banco_de_dados_online(self):
        resposta = self.client.get(
            reverse('health_check')
        )

        dados = resposta.json()

        self.assertEqual(
            dados['banco_de_dados'],
            'online'
        )

    def test_ct140_health_check_indisponivel(self):
        with patch(
            'core.disponibilidade_views.connection.cursor',
            side_effect=DatabaseError('Falha simulada')
        ):
            resposta = self.client.get(
                reverse('health_check')
            )

        self.assertEqual(resposta.status_code, 503)

        dados = resposta.json()

        self.assertEqual(
            dados['status'],
            'indisponivel'
        )

        self.assertEqual(
            dados['banco_de_dados'],
            'indisponivel'
        )

    def test_ct141_health_check_sem_login(self):
        resposta = self.client.get(
            reverse('health_check')
        )

        self.assertEqual(resposta.status_code, 200)

    def test_ct142_health_check_metodo_invalido(self):
        resposta = self.client.post(
            reverse('health_check')
        )

        self.assertEqual(resposta.status_code, 405)

    def test_ct143_health_check_sem_cache(self):
        resposta = self.client.get(
            reverse('health_check')
        )

        self.assertIn(
            'no-store',
            resposta.get('Cache-Control', '')
        )