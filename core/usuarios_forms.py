from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from .models import Perfil, Medico, Paciente


class UsuarioForm(UserCreationForm):
    tipo = forms.ChoiceField(
        choices=Perfil.TIPOS,
        label='Perfil de acesso'
    )

    medico = forms.ModelChoiceField(
        queryset=Medico.objects.filter(perfil__isnull=True),
        required=False,
        label='Médico vinculado'
    )

    paciente = forms.ModelChoiceField(
        queryset=Paciente.objects.filter(perfil__isnull=True),
        required=False,
        label='Paciente vinculado'
    )

    class Meta:
        model = User

        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'tipo',
            'medico',
            'paciente',
            'password1',
            'password2',
        ]

        labels = {
            'username': 'Nome de usuário',
            'first_name': 'Nome',
            'last_name': 'Sobrenome',
            'email': 'E-mail',
        }

    def clean(self):
        dados = super().clean()

        tipo = dados.get('tipo')
        medico = dados.get('medico')
        paciente = dados.get('paciente')

        if tipo == 'medico' and not medico:
            self.add_error(
                'medico',
                'Selecione o médico vinculado.'
            )

        if tipo == 'paciente' and not paciente:
            self.add_error(
                'paciente',
                'Selecione o paciente vinculado.'
            )

        if tipo != 'medico' and medico:
            self.add_error(
                'medico',
                'Este perfil não pode possuir médico vinculado.'
            )

        if tipo != 'paciente' and paciente:
            self.add_error(
                'paciente',
                'Este perfil não pode possuir paciente vinculado.'
            )

        return dados

    @transaction.atomic
    def save(self):
        usuario = super().save(commit=False)
        usuario.is_staff = False
        usuario.is_superuser = False
        usuario.save()

        Perfil.objects.create(
            usuario=usuario,
            tipo=self.cleaned_data['tipo'],
            medico=self.cleaned_data.get('medico'),
            paciente=self.cleaned_data.get('paciente')
        )

        return usuario