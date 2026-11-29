from django import forms
from django.shortcuts import render, redirect, get_object_or_404
from .models import Paciente, Consulta, Pagamento
from .permissoes import obter_perfil, permitir
from .forms import ConsultaForm, PagamentoForm
from . import views


class PacienteRecepcaoForm(forms.ModelForm):
    class Meta:
        model = Paciente

        fields = [
            'nome',
            'cpf',
            'data_nascimento',
            'telefone',
            'email',
            'endereco',
        ]

        widgets = {
            'data_nascimento': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),
        }


@permitir('administrador', 'recepcao')
def pacientes(request):
    if obter_perfil(request.user) == 'administrador':
        return views.pacientes(request)

    lista = Paciente.objects.order_by('nome').values(
        'id',
        'nome',
        'cpf',
        'data_nascimento',
        'telefone',
        'email'
    )

    return render(request, 'pacientes_recepcao.html', {
        'pacientes': lista
    })


@permitir('administrador', 'recepcao')
def cadastrar_paciente(request):
    if obter_perfil(request.user) == 'administrador':
        return views.cadastrar_paciente(request)

    form = PacienteRecepcaoForm(
        request.POST if request.method == 'POST' else None
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('pacientes')

    return render(request, 'cadastrar_paciente.html', {
        'form': form
    })


@permitir('administrador', 'recepcao')
def editar_paciente(request, id):
    if obter_perfil(request.user) == 'administrador':
        return views.editar_paciente(request, id)

    paciente = get_object_or_404(Paciente, id=id)

    form = PacienteRecepcaoForm(
        request.POST if request.method == 'POST' else None,
        instance=paciente
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('pacientes')

    return render(request, 'cadastrar_paciente.html', {
        'form': form,
        'editando': True
    })


@permitir('administrador', 'recepcao')
def agenda(request):
    if obter_perfil(request.user) == 'administrador':
        return views.agenda(request)

    consultas = Consulta.objects.order_by(
        'data', 'horario'
    ).values(
        'id',
        'paciente__nome',
        'medico__nome',
        'data',
        'horario',
        'status'
    )

    return render(request, 'agenda_recepcao.html', {
        'consultas': consultas
    })


@permitir('administrador', 'recepcao')
def agendar_consulta(request):
    if obter_perfil(request.user) == 'administrador':
        return views.agendar_consulta(request)

    form = ConsultaForm(
        request.POST if request.method == 'POST' else None
    )

    form.fields.pop('observacoes', None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('agenda')

    return render(request, 'agendar_consulta.html', {
        'form': form
    })


@permitir('administrador', 'recepcao')
def remarcar_consulta(request, id):
    if obter_perfil(request.user) == 'administrador':
        return views.remarcar_consulta(request, id)

    consulta = get_object_or_404(
        Consulta,
        id=id,
        status='agendada'
    )

    form = ConsultaForm(
        request.POST if request.method == 'POST' else None,
        instance=consulta
    )

    form.fields.pop('observacoes', None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('agenda')

    return render(request, 'agendar_consulta.html', {
        'form': form,
        'editando': True
    })


@permitir('administrador', 'recepcao')
def cancelar_consulta(request, id):
    if obter_perfil(request.user) == 'administrador':
        return views.cancelar_consulta(request, id)

    consulta = get_object_or_404(
        Consulta,
        id=id,
        status='agendada'
    )

    if request.method == 'POST':
        consulta.status = 'cancelada'
        consulta.save(update_fields=['status'])
        return redirect('agenda')

    return render(request, 'confirmar_cancelamento.html', {
        'consulta': consulta
    })