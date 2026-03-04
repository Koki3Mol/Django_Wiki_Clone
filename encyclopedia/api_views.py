import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Entry

def json_response(data, status=200):
    return JsonResponse(data, status=status, safe=False)

@csrf_exempt
def entry_list(request):
    if request.method == 'GET':
        entries = Entry.objects.all().values('title')
        return json_response(list(entries))

    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return json_response({'error': 'Invalid JSON'}, 400)

        title = data.get('title', '').strip()
        content = data.get('content', '').strip()

        if not title or not content:
            return json_response({'error': 'Title and content are required'}, 400)

        if Entry.objects.filter(title__iexact=title).exists():
            return json_response({'error': 'Entry with this title already exists'}, 400)

        entry = Entry.objects.create(title=title, content=content)
        return json_response({
            'title': entry.title,
            'content': entry.content,
            'created_at': entry.created_at,
            'updated_at': entry.updated_at
        }, 201)

    else:
        return json_response({'error': 'Method not allowed'}, 405)

@csrf_exempt
def entry_detail(request, title):
    try:
        entry = Entry.objects.get(title__iexact=title)
    except Entry.DoesNotExist:
        return json_response({'error': 'Entry not found'}, 404)

    if request.method == 'GET':
        return json_response({
            'title': entry.title,
            'content': entry.content,
            'created_at': entry.created_at,
            'updated_at': entry.updated_at
        })

    elif request.method == 'PUT':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return json_response({'error': 'Invalid JSON'}, 400)

        new_title = data.get('title', entry.title).strip()
        new_content = data.get('content', entry.content).strip()

        if new_title.lower() != entry.title.lower():
            if Entry.objects.filter(title__iexact=new_title).exists():
                return json_response({'error': 'Entry with that title already exists'}, 400)

        entry.title = new_title
        entry.content = new_content
        entry.save()

        return json_response({
            'title': entry.title,
            'content': entry.content,
            'updated_at': entry.updated_at
        })

    elif request.method == 'DELETE':
        entry.delete()
        return json_response({'message': 'Entry deleted successfully'}, 204)

    else:
        return json_response({'error': 'Method not allowed'}, 405)

def search_suggestions(request):
    query = request.GET.get('q', '').strip()
    if not query:
        return JsonResponse([], safe=False)
    titles = Entry.objects.filter(title__icontains=query).values_list('title', flat=True)[:5]
    return JsonResponse(list(titles), safe=False)