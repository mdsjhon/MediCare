from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.db import IntegrityError, transaction

from .models import LogAuditoria


class TestesAuditoria(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            username='admin_auditoria',
            email='auditoria@example.com',
            password='SenhaTeste@2026'
        )

    def setUp(self):
        self.client.force_login(self.admin)

    def criar_log(self):
        return LogAuditoria.objects.create(
            usuario='admin_auditoria',
            perfil='administrador',
            acao='Teste de auditoria',
            metodo='GET',
            rota='/teste/',
            status_http=200,
            ip='127.0.0.1'
        )

    def test_ct144_criacao_log(self):
        log = self.criar_log()

        self.assertTrue(
            LogAuditoria.objects.filter(
                pk=log.pk
            ).exists()
        )

    def test_ct145_registro_acesso(self):
        total_anterior = LogAuditoria.objects.count()

        resposta = self.client.get(reverse('pacientes'))

        self.assertEqual(resposta.status_code, 200)

        self.assertGreater(
            LogAuditoria.objects.count(),
            total_anterior
        )

        self.assertTrue(
            LogAuditoria.objects.filter(
                usuario='admin_auditoria',
                rota='/pacientes/'
            ).exists()
        )

    def test_ct146_acesso_auditoria(self):
        resposta = self.client.get(
            reverse('auditoria')
        )

        self.assertEqual(resposta.status_code, 200)

    def test_ct147_bloqueio_edicao_modelo(self):
        log = self.criar_log()

        log.acao = 'Alteração indevida'

        with self.assertRaises(ValueError):
            log.save()

    def test_ct148_bloqueio_exclusao_modelo(self):
        log = self.criar_log()

        with self.assertRaises(ValueError):
            log.delete()

    def test_ct149_bloqueio_edicao_banco(self):
        log = self.criar_log()

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                LogAuditoria.objects.filter(
                    pk=log.pk
                ).update(
                    acao='Alteração indevida'
                )

        log.refresh_from_db()

        self.assertEqual(
            log.acao,
            'Teste de auditoria'
        )

    def test_ct150_bloqueio_exclusao_banco(self):
        log = self.criar_log()

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                LogAuditoria.objects.filter(
                    pk=log.pk
                ).delete()

        self.assertTrue(
            LogAuditoria.objects.filter(
                pk=log.pk
            ).exists()
        )