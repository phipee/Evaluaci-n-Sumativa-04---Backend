from django.http import JsonResponse


def api_status(request):
    return JsonResponse({
        'status': 'ok',
        'message': 'Django API en funcionamiento',
    })
