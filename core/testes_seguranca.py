from datetime import date, time, timedelta

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.db import connection
from django.utils import timezone

from .models import (
    Paciente,
    Medico,
    Consulta,
    Prontuario,
    Perfil
)


class TestesSeguranca(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            username='admin_seg',
            email='admin@example.com',
            password='SenhaTeste@2026'
        )

        cls.recepcao = User.objects.create_user(
            username='recepcao_seg',
            password='SenhaTeste@2026'
        )

        Perfil.objects.create(
            usuario=cls.recepcao,
            tipo='recepcao'
        )

        cls.paciente = Paciente.objects.create(
            nome='Paciente Segurança',
            cpf='333.333.333-33',
            data_nascimento=date(2000, 1, 1),
            telefone='83999999999',
            alergias='Informação confidencial',
            historico_medico='Histórico confidencial'
        )

        cls.outro_paciente = Paciente.objects.create(
            nome='Outro Paciente',
            cpf='444.444.444-44',
            data_nascimento=date(2001, 1, 1),
            telefone='83988888888'
        )

        cls.usuario_paciente = User.objects.create_user(
            username='paciente_seg',
            password='SenhaTeste@2026'
        )

        Perfil.objects.create(
            usuario=cls.usuario_paciente,
            tipo='paciente',
            paciente=cls.paciente
        )

        cls.medico = Medico.objects.create(
            nome='Médico Segurança',
            crm='77777-PB',
            especialidade='Clínica Geral',
            telefone='83977777777',
            horario_inicio=time(8, 0),
            horario_fim=time(17, 0)
        )

        cls.usuario_medico = User.objects.create_user(
            username='medico_seg',
            password='SenhaTeste@2026'
        )

        Perfil.objects.create(
            usuario=cls.usuario_medico,
            tipo='medico',
            medico=cls.medico
        )

        data_consulta = (
            timezone.localdate() + timedelta(days=5)
        )

        cls.consulta = Consulta.objects.create(
            paciente=cls.paciente,
            medico=cls.medico,
            data=data_consulta,
            horario=time(9, 0),
            status='realizada'
        )

        cls.outra_consulta = Consulta.objects.create(
            paciente=cls.outro_paciente,
            medico=cls.medico,
            data=data_consulta,
            horario=time(10, 0),
            status='realizada'
        )

        cls.prontuario = Prontuario.objects.create(
            consulta=cls.consulta,
            anamnese='Anamnese confidencial',
            diagnostico='Diagnóstico confidencial'
        )

        cls.outro_prontuario = Prontuario.objects.create(
            consulta=cls.outra_consulta,
            anamnese='Outra anamnese',
            diagnostico='Outro diagnóstico'
        )

    def test_ct119_acesso_sem_login(self):
        resposta = self.client.get(reverse('home'))

        self.assertEqual(resposta.status_code, 302)
        self.assertIn('/login/', resposta.url)

    def test_ct120_login_valido(self):
        resposta = self.client.post(
            reverse('login'),
            {
                'username': 'admin_seg',
                'password': 'SenhaTeste@2026'
            }
        )

        self.assertEqual(resposta.status_code, 302)

        self.assertIn(
            '_auth_user_id',
            self.client.session
        )

    def test_ct121_login_invalido(self):
        resposta = self.client.post(
            reverse('login'),
            {
                'username': 'admin_seg',
                'password': 'SenhaIncorreta'
            }
        )

        self.assertEqual(resposta.status_code, 200)

        self.assertNotIn(
            '_auth_user_id',
            self.client.session
        )

    def test_ct122_logout(self):
        self.client.force_login(self.admin)

        resposta = self.client.post(reverse('logout'))

        self.assertEqual(resposta.status_code, 302)

        self.assertNotIn(
            '_auth_user_id',
            self.client.session
        )

    def test_ct123_senha_protegida(self):
        self.assertNotEqual(
            self.admin.password,
            'SenhaTeste@2026'
        )

        self.assertTrue(
            self.admin.check_password('SenhaTeste@2026')
        )

    def test_ct124_recepcao_acessa_pacientes(self):
        self.client.force_login(self.recepcao)

        resposta = self.client.get(reverse('pacientes'))

        self.assertEqual(resposta.status_code, 200)

    def test_ct125_recepcao_sem_prontuarios(self):
        self.client.force_login(self.recepcao)

        resposta = self.client.get(
            reverse('prontuarios')
        )

        self.assertEqual(resposta.status_code, 403)

    def test_ct126_recepcao_sem_auditoria(self):
        self.client.force_login(self.recepcao)

        resposta = self.client.get(
            reverse('auditoria')
        )

        self.assertEqual(resposta.status_code, 403)

    def test_ct127_recepcao_sem_usuarios(self):
        self.client.force_login(self.recepcao)

        resposta = self.client.get(reverse('usuarios'))

        self.assertEqual(resposta.status_code, 403)

    def test_ct128_recepcao_sem_dados_clinicos(self):
        self.client.force_login(self.recepcao)

        resposta = self.client.get(
            reverse(
                'editar_paciente',
                args=[self.paciente.pk]
            )
        )

        self.assertEqual(resposta.status_code, 200)

        self.assertNotContains(
            resposta,
            'name="alergias"'
        )

        self.assertNotContains(
            resposta,
            'name="historico_medico"'
        )

    def test_ct129_paciente_acessa_proprio_prontuario(self):
        self.client.force_login(self.usuario_paciente)

        resposta = self.client.get(
            reverse(
                'visualizar_prontuario',
                args=[self.prontuario.pk]
            )
        )

        self.assertEqual(resposta.status_code, 200)

    def test_ct130_paciente_sem_prontuario_alheio(self):
        self.client.force_login(self.usuario_paciente)

        resposta = self.client.get(
            reverse(
                'visualizar_prontuario',
                args=[self.outro_prontuario.pk]
            )
        )

        self.assertIn(
            resposta.status_code,
            [403, 404]
        )

    def test_ct131_medico_acessa_prontuario(self):
        self.client.force_login(self.usuario_medico)

        resposta = self.client.get(
            reverse(
                'visualizar_prontuario',
                args=[self.prontuario.pk]
            )
        )

        self.assertEqual(resposta.status_code, 200)

    def test_ct132_paciente_sem_financeiro_geral(self):
        self.client.force_login(self.usuario_paciente)

        resposta = self.client.get(reverse('financeiro'))

        self.assertEqual(resposta.status_code, 403)

    def test_ct133_criptografia_paciente(self):
        with connection.cursor() as cursor:
            cursor.execute(
                '''
                SELECT alergias
                FROM core_paciente
                WHERE id = %s
                ''',
                [self.paciente.pk]
            )

            valor = cursor.fetchone()[0]

        self.assertTrue(valor.startswith('enc:v1:'))

        self.assertNotIn(
            'Informação confidencial',
            valor
        )

    def test_ct134_criptografia_prontuario(self):
        with connection.cursor() as cursor:
            cursor.execute(
                '''
                SELECT anamnese
                FROM core_prontuario
                WHERE id = %s
                ''',
                [self.prontuario.pk]
            )

            valor = cursor.fetchone()[0]

        self.assertTrue(valor.startswith('enc:v1:'))

        self.assertNotIn(
            'Anamnese confidencial',
            valor
        )

    def test_ct135_descriptografia_autorizada(self):
        prontuario = Prontuario.objects.get(
            pk=self.prontuario.pk
        )

        self.assertEqual(
            prontuario.anamnese,
            'Anamnese confidencial'
        )

    def test_ct136_protecao_cache(self):
        self.client.force_login(self.admin)

        resposta = self.client.get(reverse('home'))

        self.assertIn(
            'no-store',
            resposta.get('Cache-Control', '')
        )

    def test_ct137_protecao_csrf(self):
        from django.test import Client

        cliente = Client(enforce_csrf_checks=True)

        cliente.force_login(self.admin)

        resposta = cliente.post(reverse('logout'))

        self.assertEqual(resposta.status_code, 403)