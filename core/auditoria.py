from .models import LogAuditoria
from .permissoes import obter_perfil


class AuditoriaMiddleware:
    ACOES = {
        'home': 'Acesso ao dashboard',
        'login': 'Autenticação',
        'logout': 'Logout',
        'pacientes': 'Listagem de pacientes',
        'cadastrar_paciente': 'Cadastro de paciente',
        'editar_paciente': 'Edição de paciente',
        'excluir_paciente': 'Exclusão de paciente',
        'medicos': 'Listagem de médicos',
        'cadastrar_medico': 'Cadastro de médico',
        'editar_medico': 'Edição de médico',
        'excluir_medico': 'Exclusão de médico',
        'agenda': 'Acesso à agenda',
        'agendar_consulta': 'Agendamento de consulta',
        'remarcar_consulta': 'Remarcação de consulta',
        'cancelar_consulta': 'Cancelamento de consulta',
        'atender_consulta': 'Registro de atendimento',
        'prontuarios': 'Listagem de prontuários',
        'visualizar_prontuario': 'Visualização de prontuário',
        'historico_paciente': 'Acesso ao histórico do paciente',
        'exames': 'Listagem de exames',
        'cadastrar_exame': 'Cadastro de exame',
        'cadastrar_exame_medico': 'Cadastro de exame pelo médico',
        'editar_exame': 'Edição de exame',
        'visualizar_exame': 'Visualização de exame',
        'baixar_exame': 'Download de exame',
        'financeiro': 'Acesso ao financeiro',
        'cadastrar_pagamento': 'Cadastro de pagamento',
        'editar_pagamento': 'Edição de pagamento',
        'recibo_pagamento': 'Acesso ao recibo',
        'usuarios': 'Listagem de usuários',
        'cadastrar_usuario': 'Cadastro de usuário',
        'alterar_status_usuario': 'Alteração de status de usuário',
        'auditoria': 'Acesso aos logs de auditoria',
    }

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        usuario_antes = request.user

        nome_antes = (
            usuario_antes.username
            if usuario_antes.is_authenticated
            else 'Anônimo'
        )

        perfil_antes = (
            obter_perfil(usuario_antes) or 'sem perfil'
        )

        resposta = self.get_response(request)

        rota = request.resolver_match

        if not rota:
            return resposta

        nome_rota = rota.url_name

        if nome_rota not in self.ACOES:
            return resposta

        usuario = nome_antes
        perfil = perfil_antes
        acao = self.ACOES[nome_rota]

        if request.user.is_authenticated:
            usuario = request.user.username
            perfil = obter_perfil(request.user) or 'sem perfil'

        if nome_rota == 'login':
            if request.method != 'POST':
                return resposta

            if request.user.is_authenticated:
                acao = 'Login realizado'
            else:
                acao = 'Tentativa de login inválida'

        elif nome_rota == 'logout':
            if request.method == 'POST' and resposta.status_code == 302:
                acao = 'Logout realizado'
            else:
                acao = 'Tentativa de logout'

        elif resposta.status_code == 403:
            acao = f'Acesso negado: {acao}'

        elif resposta.status_code == 404:
            acao = f'Registro indisponível: {acao}'

        elif resposta.status_code >= 500:
            acao = f'Erro interno: {acao}'

        elif request.method == 'POST':
            if resposta.status_code == 302:
                acao = f'Envio concluído: {acao}'
            else:
                acao = f'Tentativa de operação: {acao}'

        else:
            acao = f'Acesso: {acao}'

        LogAuditoria.objects.create(
            usuario=usuario,
            perfil=perfil,
            acao=acao,
            metodo=request.method,
            rota=request.path[:255],
            status_http=resposta.status_code,
            ip=request.META.get('REMOTE_ADDR') or None
        )

        return resposta