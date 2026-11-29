from datetime import date, time, timedelta
from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

from .models import (
    Paciente,
    Medico,
    Consulta,
    Prontuario,
    Exame,
    Pagamento
)

from .forms import (
    PacienteForm,
    MedicoForm,
    ConsultaForm
)


class TestesFuncionais(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            username='admin_teste',
            email='admin@example.com',
            password='SenhaTeste@2026'
        )

        cls.paciente = Paciente.objects.create(
            nome='João Teste',
            cpf='111.111.111-11',
            data_nascimento=date(2000, 5, 10),
            telefone='83999999999',
            email='joao@example.com',
            endereco='Endereço fictício',
            alergias='Alergia de teste',
            historico_medico='Histórico de teste'
        )

        cls.medico = Medico.objects.create(
            nome='Dr. Carlos Teste',
            crm='12345-PB',
            especialidade='Clínica Geral',
            telefone='83988888888',
            email='medico@example.com',
            horario_inicio=time(8, 0),
            horario_fim=time(17, 0)
        )

        cls.data_consulta = (
            timezone.localdate() + timedelta(days=5)
        )

        cls.consulta = Consulta.objects.create(
            paciente=cls.paciente,
            medico=cls.medico,
            data=cls.data_consulta,
            horario=time(9, 0),
            status='agendada'
        )

    def setUp(self):
        self.client.force_login(self.admin)

    def dados_consulta(self, horario='10:00'):
        return {
            'paciente': self.paciente.pk,
            'medico': self.medico.pk,
            'data': self.data_consulta.isoformat(),
            'horario': horario,
            'observacoes': 'Consulta de teste'
        }

    def test_ct092_cadastro_paciente(self):
        form = PacienteForm(data={
            'nome': 'Maria Teste',
            'cpf': '222.222.222-22',
            'data_nascimento': '2001-03-15',
            'telefone': '83977777777',
            'email': 'maria@example.com',
            'endereco': 'Endereço fictício',
            'alergias': '',
            'historico_medico': ''
        })

        self.assertTrue(form.is_valid(), form.errors)

        paciente = form.save()

        self.assertEqual(paciente.nome, 'Maria Teste')
        self.assertTrue(
            Paciente.objects.filter(pk=paciente.pk).exists()
        )

    def test_ct093_cpf_duplicado(self):
        form = PacienteForm(data={
            'nome': 'Paciente Duplicado',
            'cpf': self.paciente.cpf,
            'data_nascimento': '2000-01-01',
            'telefone': '83977777777'
        })

        self.assertFalse(form.is_valid())
        self.assertIn('cpf', form.errors)

    def test_ct094_edicao_paciente(self):
        self.paciente.nome = 'João Atualizado'
        self.paciente.save()

        self.paciente.refresh_from_db()

        self.assertEqual(
            self.paciente.nome,
            'João Atualizado'
        )

    def test_ct095_listagem_pacientes(self):
        resposta = self.client.get(reverse('pacientes'))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'João Teste')

    def test_ct096_pesquisa_paciente(self):
        resposta = self.client.get(
            reverse('pacientes'),
            {'busca': 'João'}
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'João Teste')

    def test_ct097_pesquisa_sem_resultados(self):
        resposta = self.client.get(
            reverse('pacientes'),
            {'busca': 'PacienteInexistente'}
        )

        self.assertEqual(resposta.status_code, 200)

        self.assertContains(
            resposta,
            'Nenhum paciente encontrado.'
        )

    def test_ct098_cadastro_medico(self):
        form = MedicoForm(data={
            'nome': 'Dra. Ana Teste',
            'crm': '54321-PB',
            'especialidade': 'Cardiologia',
            'telefone': '83966666666',
            'email': 'ana@example.com',
            'horario_inicio': '08:00',
            'horario_fim': '17:00'
        })

        self.assertTrue(form.is_valid(), form.errors)

        medico = form.save()

        self.assertEqual(
            medico.especialidade,
            'Cardiologia'
        )

    def test_ct099_horario_medico_invalido(self):
        form = MedicoForm(data={
            'nome': 'Médico Teste',
            'crm': '99999-PB',
            'especialidade': 'Clínica Geral',
            'telefone': '83955555555',
            'horario_inicio': '17:00',
            'horario_fim': '08:00'
        })

        self.assertFalse(form.is_valid())

    def test_ct100_crm_duplicado(self):
        form = MedicoForm(data={
            'nome': 'Médico Duplicado',
            'crm': self.medico.crm,
            'especialidade': 'Clínica Geral',
            'telefone': '83955555555',
            'horario_inicio': '08:00',
            'horario_fim': '17:00'
        })

        self.assertFalse(form.is_valid())
        self.assertIn('crm', form.errors)

    def test_ct101_listagem_medicos(self):
        resposta = self.client.get(reverse('medicos'))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Dr. Carlos Teste')

    def test_ct102_agendamento_valido(self):
        form = ConsultaForm(
            data=self.dados_consulta('10:00')
        )

        self.assertTrue(form.is_valid(), form.errors)

        consulta = form.save()

        self.assertEqual(consulta.status, 'agendada')

    def test_ct103_conflito_mesmo_horario(self):
        form = ConsultaForm(
            data=self.dados_consulta('09:00')
        )

        self.assertFalse(form.is_valid())

    def test_ct104_conflito_sobreposicao(self):
        form = ConsultaForm(
            data=self.dados_consulta('09:15')
        )

        self.assertFalse(form.is_valid())

    def test_ct105_horario_fora_expediente(self):
        form = ConsultaForm(
            data=self.dados_consulta('18:00')
        )

        self.assertFalse(form.is_valid())

    def test_ct106_data_passada(self):
        dados = self.dados_consulta()

        dados['data'] = (
            timezone.localdate() - timedelta(days=1)
        ).isoformat()

        form = ConsultaForm(data=dados)

        self.assertFalse(form.is_valid())

    def test_ct107_remarcacao_consulta(self):
        resposta = self.client.post(
            reverse(
                'remarcar_consulta',
                args=[self.consulta.pk]
            ),
            self.dados_consulta('11:00')
        )

        self.assertEqual(resposta.status_code, 302)

        self.consulta.refresh_from_db()

        self.assertEqual(
            self.consulta.horario,
            time(11, 0)
        )

    def test_ct108_cancelamento_consulta(self):
        resposta = self.client.post(
            reverse(
                'cancelar_consulta',
                args=[self.consulta.pk]
            )
        )

        self.assertEqual(resposta.status_code, 302)

        self.consulta.refresh_from_db()

        self.assertEqual(
            self.consulta.status,
            'cancelada'
        )

    def test_ct109_reutilizacao_horario_cancelado(self):
        self.consulta.status = 'cancelada'
        self.consulta.save()

        form = ConsultaForm(
            data=self.dados_consulta('09:00')
        )

        self.assertTrue(form.is_valid(), form.errors)

    def test_ct110_listagem_agenda(self):
        resposta = self.client.get(reverse('agenda'))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'João Teste')

    def test_ct111_criacao_prontuario(self):
        prontuario = Prontuario.objects.create(
            consulta=self.consulta,
            anamnese='Anamnese de teste',
            diagnostico='Diagnóstico fictício',
            prescricao='Prescrição de teste',
            evolucao='Evolução de teste'
        )

        prontuario.refresh_from_db()

        self.assertEqual(
            prontuario.diagnostico,
            'Diagnóstico fictício'
        )

    def test_ct112_atendimento_consulta(self):
        resposta = self.client.post(
            reverse(
                'atender_consulta',
                args=[self.consulta.pk]
            ),
            {
                'anamnese': 'Anamnese de teste',
                'diagnostico': 'Diagnóstico fictício',
                'prescricao': 'Prescrição de teste',
                'evolucao': 'Evolução de teste'
            }
        )

        self.assertEqual(resposta.status_code, 302)

        self.consulta.refresh_from_db()

        self.assertEqual(
            self.consulta.status,
            'realizada'
        )

        self.assertTrue(
            Prontuario.objects.filter(
                consulta=self.consulta
            ).exists()
        )

    def test_ct113_cadastro_exame(self):
        exame = Exame.objects.create(
            paciente=self.paciente,
            medico=self.medico,
            nome='Hemograma de teste',
            data=timezone.localdate(),
            status='solicitado'
        )

        self.assertEqual(exame.status, 'solicitado')

    def test_ct114_resultado_exame(self):
        exame = Exame.objects.create(
            paciente=self.paciente,
            medico=self.medico,
            nome='Exame fictício',
            data=timezone.localdate(),
            status='realizado',
            resultado='Resultado de teste'
        )

        exame.refresh_from_db()

        self.assertEqual(
            exame.resultado,
            'Resultado de teste'
        )

    def test_ct115_cadastro_pagamento(self):
        pagamento = Pagamento.objects.create(
            consulta=self.consulta,
            valor=Decimal('150.00'),
            status='pendente'
        )

        self.assertEqual(
            pagamento.valor,
            Decimal('150.00')
        )

        self.assertEqual(pagamento.status, 'pendente')

    def test_ct116_confirmacao_pagamento(self):
        pagamento = Pagamento.objects.create(
            consulta=self.consulta,
            valor=Decimal('150.00'),
            status='pago',
            forma_pagamento='pix',
            data_pagamento=timezone.localdate()
        )

        pagamento.refresh_from_db()

        self.assertEqual(pagamento.status, 'pago')
        self.assertEqual(pagamento.forma_pagamento, 'pix')

    def test_ct117_dashboard(self):
        resposta = self.client.get(reverse('home'))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'MediCare')

    def test_ct118_atalho_agendamento(self):
        resposta = self.client.get(reverse('home'))

        self.assertContains(
            resposta,
            reverse('agendar_consulta')
        )


from .testes_seguranca import TestesSeguranca
from .testes_disponibilidade import TestesDisponibilidade
from .testes_auditoria import TestesAuditoria