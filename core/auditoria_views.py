from django.shortcuts import render
from django.core.paginator import Paginator
from django.db.models import Q
from .models import LogAuditoria
from .permissoes import permitir


@permitir('administrador')
def auditoria(request):
    busca = request.GET.get('busca', '').strip()
    perfil = request.GET.get('perfil', '').strip()

    logs = LogAuditoria.objects.all()

    if busca:
        logs = logs.filter(
            Q(usuario__icontains=busca) |
            Q(acao__icontains=busca) |
            Q(rota__icontains=busca)
        )

    if perfil:
        logs = logs.filter(perfil=perfil)

    total_logs = LogAuditoria.objects.count()

    total_logins = LogAuditoria.objects.filter(
        acao='Login realizado'
    ).count()

    total_bloqueios = LogAuditoria.objects.filter(
        status_http=403
    ).count()

    total_falhas_login = LogAuditoria.objects.filter(
        acao='Tentativa de login inválida'
    ).count()

    paginator = Paginator(logs, 20)

    pagina = paginator.get_page(
        request.GET.get('pagina')
    )

    return render(request, 'auditoria.html', {
        'logs': pagina,
        'busca': busca,
        'perfil': perfil,
        'total_logs': total_logs,
        'total_logins': total_logins,
        'total_bloqueios': total_bloqueios,
        'total_falhas_login': total_falhas_login
    })