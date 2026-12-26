from django.http import HttpResponse, Http404
from django.contrib.staticfiles import finders


def service_worker(request):
    worker_path = finders.find('store/service-worker.js')

    if not worker_path:
        raise Http404("Service worker file could not be located.")

    with open(worker_path, 'r', encoding='utf-8') as file:
        content = file.read()

    response = HttpResponse(
        content,
        content_type='application/javascript'
    )

    response['Service-Worker-Allowed'] = '/'
    response['Cache-Control'] = 'no-cache'

    return response