from django.http import JsonResponse
from django.db import connection
from django.db.utils import DatabaseError
from django.views.decorators.http import require_GET
from django.views.decorators.cache import never_cache
from django.utils import timezone


@require_GET
@never_cache
def health_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
            cursor.fetchone()

        return JsonResponse({
            'sistema': 'MediCare',
            'status': 'online',
            'banco_de_dados': 'online',
            'data_hora': timezone.localtime().isoformat()
        }, status=200)

    except DatabaseError:
        return JsonResponse({
            'sistema': 'MediCare',
            'status': 'indisponivel',
            'banco_de_dados': 'indisponivel',
            'data_hora': timezone.localtime().isoformat()
        }, status=503)