from django.shortcuts import render, redirect, get_object_or_404
from .models import Paciente, Medico, Consulta, Prontuario, Exame, Pagamento
from .forms import PacienteForm, MedicoForm, ConsultaForm, ProntuarioForm, ExameForm, PagamentoForm
from django.utils import timezone
from django.db.models.deletion import ProtectedError
from django.db import transaction, IntegrityError
from django.db.models import Sum
from django.http import FileResponse, Http404


def home(request):
    total_pacientes = Paciente.objects.count()
    total_medicos = Medico.objects.count()

    consultas = Consulta.objects.filter(
        status='agendada',
        data__gte=timezone.localdate()
    ).order_by('data', 'horario')

    return render(request, 'home.html', {
        'total_pacientes': total_pacientes,
        'total_medicos': total_medicos,
        'total_consultas': consultas.count(),
        'proximas_consultas': consultas[:5]
    })


def pacientes(request):
    lista = Paciente.objects.all().order_by('nome')

    return render(request, 'pacientes.html', {
        'pacientes': lista
    })


def cadastrar_paciente(request):
    if request.method == 'POST':
        form = PacienteForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('pacientes')
    else:
        form = PacienteForm()

    return render(request, 'cadastrar_paciente.html', {
        'form': form
    })


def editar_paciente(request, id):
    paciente = get_object_or_404(Paciente, id=id)

    if request.method == 'POST':
        form = PacienteForm(request.POST, instance=paciente)

        if form.is_valid():
            form.save()
            return redirect('pacientes')
    else:
        form = PacienteForm(instance=paciente)

    return render(request, 'cadastrar_paciente.html', {
        'form': form,
        'editando': True
    })


def excluir_paciente(request, id):
    paciente = get_object_or_404(Paciente, id=id)

    if request.method == 'POST':
        try:
            paciente.delete()
        except ProtectedError:
            return render(request, 'excluir_paciente.html', {
                'paciente': paciente,
                'erro': 'Paciente possui consultas ou exames vinculados.'
            })

        return redirect('pacientes')

    return render(request, 'excluir_paciente.html', {
        'paciente': paciente
    })


def medicos(request):
    lista = Medico.objects.all().order_by('nome')

    return render(request, 'medicos.html', {
        'medicos': lista
    })


def cadastrar_medico(request):
    if request.method == 'POST':
        form = MedicoForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('medicos')
    else:
        form = MedicoForm()

    return render(request, 'cadastrar_medico.html', {
        'form': form
    })


def editar_medico(request, id):
    medico = get_object_or_404(Medico, id=id)

    if request.method == 'POST':
        form = MedicoForm(request.POST, instance=medico)

        if form.is_valid():
            form.save()
            return redirect('medicos')
    else:
        form = MedicoForm(instance=medico)

    return render(request, 'cadastrar_medico.html', {
        'form': form,
        'editando': True
    })


def excluir_medico(request, id):
    medico = get_object_or_404(Medico, id=id)

    if request.method == 'POST':
        try:
            medico.delete()
        except ProtectedError:
            return render(request, 'excluir_medico.html', {
                'medico': medico,
                'erro': 'Médico possui consultas ou exames vinculados.'
            })

        return redirect('medicos')

    return render(request, 'excluir_medico.html', {
        'medico': medico
    })


def agenda(request):
    consultas = Consulta.objects.select_related(
        'paciente', 'medico'
    ).order_by('data', 'horario')

    return render(request, 'agenda.html', {
        'consultas': consultas
    })


def agendar_consulta(request):
    if request.method == 'POST':
        form = ConsultaForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('agenda')
    else:
        form = ConsultaForm()

    return render(request, 'agendar_consulta.html', {
        'form': form
    })


def remarcar_consulta(request, id):
    consulta = get_object_or_404(
        Consulta, id=id, status='agendada'
    )

    if request.method == 'POST':
        form = ConsultaForm(
            request.POST, instance=consulta
        )

        if form.is_valid():
            form.save()
            return redirect('agenda')
    else:
        form = ConsultaForm(instance=consulta)

    return render(request, 'agendar_consulta.html', {
        'form': form,
        'editando': True
    })


def cancelar_consulta(request, id):
    consulta = get_object_or_404(
        Consulta, id=id, status='agendada'
    )

    if request.method == 'POST':
        consulta.status = 'cancelada'
        consulta.save()
        return redirect('agenda')

    return render(request, 'cancelar_consulta.html', {
        'consulta': consulta
    })


def prontuarios(request):
    lista = Prontuario.objects.select_related(
        'consulta__paciente',
        'consulta__medico'
    ).order_by('-criado_em')

    return render(request, 'prontuarios.html', {
        'prontuarios': lista
    })


def atender_consulta(request, id):
    consulta = get_object_or_404(
        Consulta, id=id, status='agendada'
    )

    if request.method == 'POST':
        form = ProntuarioForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                prontuario = form.save(commit=False)
                prontuario.consulta = consulta
                prontuario.save()

                consulta.status = 'realizada'
                consulta.save()

            return redirect('home')
    else:
        form = ProntuarioForm()

    return render(request, 'atender_consulta.html', {
        'form': form,
        'consulta': consulta
    })


def visualizar_prontuario(request, id):
    prontuario = get_object_or_404(Prontuario, id=id)

    return render(request, 'visualizar_prontuario.html', {
        'prontuario': prontuario
    })


def historico_paciente(request, id):
    paciente = get_object_or_404(Paciente, id=id)

    lista = Prontuario.objects.filter(
        consulta__paciente=paciente
    ).order_by('-consulta__data', '-consulta__horario')

    return render(request, 'prontuarios.html', {
        'prontuarios': lista,
        'paciente': paciente
    })


def exames(request):
    lista = Exame.objects.select_related(
        'paciente', 'medico'
    ).order_by('-data', '-criado_em')

    return render(request, 'exames.html', {
        'exames': lista
    })


def cadastrar_exame(request):
    if request.method == 'POST':
        form = ExameForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('exames')
    else:
        form = ExameForm()

    return render(request, 'cadastrar_exame.html', {
        'form': form
    })


def editar_exame(request, id):
    exame = get_object_or_404(Exame, id=id)

    if request.method == 'POST':
        form = ExameForm(
            request.POST,
            request.FILES,
            instance=exame
        )

        if form.is_valid():
            form.save()
            return redirect('exames')
    else:
        form = ExameForm(instance=exame)

    return render(request, 'cadastrar_exame.html', {
        'form': form,
        'editando': True
    })


def visualizar_exame(request, id):
    exame = get_object_or_404(Exame, id=id)

    return render(request, 'visualizar_exame.html', {
        'exame': exame
    })


def baixar_exame(request, id):
    exame = get_object_or_404(Exame, id=id)

    if not exame.arquivo:
        raise Http404('Arquivo não encontrado.')

    try:
        arquivo = exame.arquivo.open('rb')
    except FileNotFoundError:
        raise Http404('Arquivo não encontrado.')

    resposta = FileResponse(
        arquivo,
        as_attachment=True,
        filename=exame.arquivo.name.split('/')[-1],
        content_type='application/octet-stream'
    )

    resposta['X-Content-Type-Options'] = 'nosniff'
    resposta['Cache-Control'] = 'no-store'

    return resposta


def financeiro(request):
    pagamentos = Pagamento.objects.select_related(
        'consulta__paciente',
        'consulta__medico'
    ).order_by('-criado_em')

    total_recebido = pagamentos.filter(
        status='pago'
    ).aggregate(total=Sum('valor'))['total'] or 0

    total_pendente = pagamentos.filter(
        status='pendente'
    ).aggregate(total=Sum('valor'))['total'] or 0

    total_geral = total_recebido + total_pendente

    return render(request, 'financeiro.html', {
        'pagamentos': pagamentos,
        'total_recebido': total_recebido,
        'total_pendente': total_pendente,
        'total_geral': total_geral
    })


def cadastrar_pagamento(request):
    if request.method == 'POST':
        form = PagamentoForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()

                return redirect('financeiro')

            except IntegrityError:
                form.add_error(
                    None,
                    'Já existe um pagamento para esta consulta ou os dados são inválidos.'
                )
    else:
        form = PagamentoForm()

    return render(request, 'cadastrar_pagamento.html', {
        'form': form
    })


def editar_pagamento(request, id):
    pagamento = get_object_or_404(
        Pagamento,
        id=id,
        status='pendente'
    )

    if request.method == 'POST':
        form = PagamentoForm(
            request.POST,
            instance=pagamento
        )

        if form.is_valid():
            form.save()
            return redirect('financeiro')
    else:
        form = PagamentoForm(instance=pagamento)

    return render(request, 'cadastrar_pagamento.html', {
        'form': form,
        'editando': True
    })


def recibo_pagamento(request, id):
    pagamento = get_object_or_404(
        Pagamento.objects.select_related(
            'consulta__paciente',
            'consulta__medico'
        ),
        id=id,
        status='pago'
    )

    return render(request, 'recibo_pagamento.html', {
        'pagamento': pagamento
    })


def cadastrar_exame_medico(request):
    from .models import Perfil

    perfil = get_object_or_404(
        Perfil,
        usuario=request.user
    )

    pacientes_autorizados = Paciente.objects.filter(
        consulta__medico_id=perfil.medico_id
    ).distinct()

    form = ExameForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
        initial={'medico': perfil.medico}
    )

    form.fields['medico'].queryset = Medico.objects.filter(
        pk=perfil.medico_id
    )

    form.fields['medico'].disabled = True
    form.fields['paciente'].queryset = pacientes_autorizados

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('home')

    return render(request, 'cadastrar_exame.html', {
        'form': form
    })


def editar_exame_seguro(request, id):
    from .permissoes import obter_perfil

    if obter_perfil(request.user) == 'administrador':
        return editar_exame(request, id)

    from .models import Perfil

    perfil = get_object_or_404(
        Perfil,
        usuario=request.user
    )

    exame = get_object_or_404(
        Exame,
        id=id,
        medico_id=perfil.medico_id
    )

    form = ExameForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
        instance=exame
    )

    form.fields['medico'].disabled = True
    form.fields['paciente'].disabled = True

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('home')

    return render(request, 'cadastrar_exame.html', {
        'form': form,
        'editando': True
    })