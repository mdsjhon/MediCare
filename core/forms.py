from django import forms
from .models import (
    Paciente, Medico, Consulta,
    Prontuario, Exame, Pagamento
)
from datetime import datetime, timedelta
from django.utils import timezone


class PacienteForm(forms.ModelForm):
    class Meta:
        model = Paciente

        fields = [
            'nome',
            'cpf',
            'data_nascimento',
            'telefone',
            'email',
            'endereco',
            'alergias',
            'historico_medico',
        ]

        widgets = {
            'data_nascimento': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),
        }


class MedicoForm(forms.ModelForm):
    class Meta:
        model = Medico

        fields = [
            'nome',
            'crm',
            'especialidade',
            'telefone',
            'email',
            'horario_inicio',
            'horario_fim',
        ]

        widgets = {
            'horario_inicio': forms.TimeInput(
                format='%H:%M',
                attrs={'type': 'time'}
            ),

            'horario_fim': forms.TimeInput(
                format='%H:%M',
                attrs={'type': 'time'}
            ),
        }

    def clean(self):
        dados = super().clean()

        inicio = dados.get('horario_inicio')
        fim = dados.get('horario_fim')

        if inicio and fim and inicio >= fim:
            raise forms.ValidationError(
                'O horário final deve ser posterior ao inicial.'
            )

        return dados


class ConsultaForm(forms.ModelForm):
    class Meta:
        model = Consulta

        fields = [
            'paciente',
            'medico',
            'data',
            'horario',
            'observacoes',
        ]

        widgets = {
            'data': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),

            'horario': forms.TimeInput(
                format='%H:%M',
                attrs={'type': 'time'}
            ),
        }

    def clean(self):
        dados = super().clean()

        paciente = dados.get('paciente')
        medico = dados.get('medico')
        data = dados.get('data')
        horario = dados.get('horario')

        if not all([paciente, medico, data, horario]):
            return dados

        if data < timezone.localdate():
            raise forms.ValidationError(
                'Não é possível agendar consultas em datas passadas.'
            )

        inicio = datetime.combine(data, horario)
        fim = inicio + timedelta(minutes=30)

        inicio_atendimento = datetime.combine(
            data, medico.horario_inicio
        )

        fim_atendimento = datetime.combine(
            data, medico.horario_fim
        )

        if inicio < inicio_atendimento or fim > fim_atendimento:
            raise forms.ValidationError(
                'Consulta fora do horário de atendimento do médico.'
            )

        consultas = Consulta.objects.filter(
            data=data
        ).exclude(
            status='cancelada'
        ).exclude(
            pk=self.instance.pk
        )

        for consulta in consultas:
            if (
                consulta.medico_id != medico.id
                and consulta.paciente_id != paciente.id
            ):
                continue

            outro_inicio = datetime.combine(
                data, consulta.horario
            )

            outro_fim = outro_inicio + timedelta(minutes=30)

            if inicio < outro_fim and fim > outro_inicio:
                raise forms.ValidationError(
                    'Já existe uma consulta conflitante para este médico ou paciente.'
                )

        return dados


class ProntuarioForm(forms.ModelForm):
    class Meta:
        model = Prontuario

        fields = [
            'anamnese',
            'diagnostico',
            'prescricao',
            'evolucao',
        ]

        labels = {
            'anamnese': 'Anamnese',
            'diagnostico': 'Diagnóstico',
            'prescricao': 'Prescrição médica',
            'evolucao': 'Evolução clínica',
        }

        widgets = {
            'anamnese': forms.Textarea(attrs={'rows': 4}),
            'diagnostico': forms.Textarea(attrs={'rows': 3}),
            'prescricao': forms.Textarea(attrs={'rows': 4}),
            'evolucao': forms.Textarea(attrs={'rows': 4}),
        }


class ExameForm(forms.ModelForm):
    class Meta:
        model = Exame

        fields = [
            'paciente',
            'medico',
            'nome',
            'data',
            'status',
            'resultado',
            'arquivo',
        ]

        labels = {
            'nome': 'Nome do exame',
            'data': 'Data do exame',
            'medico': 'Médico responsável',
            'arquivo': 'Anexar resultado',
        }

        widgets = {
            'data': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),

            'resultado': forms.Textarea(
                attrs={'rows': 4}
            ),

            'arquivo': forms.ClearableFileInput(
                attrs={'accept': '.pdf,.png,.jpg,.jpeg'}
            ),
        }

    def clean_arquivo(self):
        arquivo = self.cleaned_data.get('arquivo')

        if arquivo:
            extensoes = (
                '.pdf', '.png', '.jpg', '.jpeg'
            )

            if not arquivo.name.lower().endswith(extensoes):
                raise forms.ValidationError(
                    'Envie apenas arquivos PDF, PNG ou JPG.'
                )

            if arquivo.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    'O arquivo deve ter no máximo 5 MB.'
                )

        return arquivo


class PagamentoForm(forms.ModelForm):
    class Meta:
        model = Pagamento

        fields = [
            'consulta',
            'valor',
            'forma_pagamento',
            'status',
            'data_pagamento',
            'observacoes',
        ]

        labels = {
            'consulta': 'Consulta vinculada',
            'valor': 'Valor (R$)',
            'forma_pagamento': 'Forma de pagamento',
            'data_pagamento': 'Data do pagamento',
            'observacoes': 'Observações',
        }

        widgets = {
            'valor': forms.NumberInput(
                attrs={'min': '0.01', 'step': '0.01'}
            ),

            'data_pagamento': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),

            'observacoes': forms.Textarea(
                attrs={'rows': 3}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        consultas = Consulta.objects.filter(
            status='realizada',
            pagamento__isnull=True
        )

        if self.instance.pk:
            consultas = consultas | Consulta.objects.filter(
                pk=self.instance.consulta_id
            )

            self.fields['consulta'].disabled = True

        self.fields['consulta'].queryset = consultas.order_by(
            '-data', '-horario'
        )

    def clean_valor(self):
        valor = self.cleaned_data.get('valor')

        if valor is not None and valor <= 0:
            raise forms.ValidationError(
                'O valor deve ser maior que zero.'
            )

        return valor

    def clean(self):
        dados = super().clean()

        status = dados.get('status')
        forma = dados.get('forma_pagamento')
        data = dados.get('data_pagamento')

        if status == 'pago':
            if not forma:
                self.add_error(
                    'forma_pagamento',
                    'Informe a forma de pagamento.'
                )

            if not data:
                self.add_error(
                    'data_pagamento',
                    'Informe a data do pagamento.'
                )

        if data and data > timezone.localdate():
            self.add_error(
                'data_pagamento',
                'A data do pagamento não pode ser futura.'
            )

        if status == 'pendente':
            dados['data_pagamento'] = None
            dados['forma_pagamento'] = ''

        return dados