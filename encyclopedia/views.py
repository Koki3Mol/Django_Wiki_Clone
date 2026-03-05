import random
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404, JsonResponse
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from .models import Entry
from .forms import EntryForm
from .utils import markdown_to_html

def index(request):
    entries = Entry.objects.all().order_by('title')
    paginator = Paginator(entries, 10)
    page_number = request.GET.get('page')
    entries = paginator.get_page(page_number)
    recent = Entry.objects.order_by('-updated_at')[:5]
    return render(request, 'encyclopedia/index.html', {
        'entries': entries,
        'recent': recent
    })

def entry(request, slug):
    entry = get_object_or_404(Entry, slug__iexact=slug)
    content_html = markdown_to_html(entry.content)
    recent = Entry.objects.order_by('-updated_at')[:5]
    return render(request, 'encyclopedia/entry.html', {
        'entry': entry,
        'content': content_html,
        'recent': recent
    })

def search(request):
    query = request.GET.get('q', '').strip()
    if not query:
        return redirect('encyclopedia:index')
    try:
        entry = Entry.objects.get(title__iexact=query)
        return redirect('encyclopedia:entry', slug=entry.slug)
    except Entry.DoesNotExist:
        results = Entry.objects.filter(title__icontains=query)
        recent = Entry.objects.order_by('-updated_at')[:5]
        return render(request, 'encyclopedia/search.html', {
            'query': query,
            'results': results,
            'recent': recent
        })

def create(request):
    recent = Entry.objects.order_by('-updated_at')[:5]
    if request.method == 'POST':
        form = EntryForm(request.POST)
        if form.is_valid():
            if form.warnings:
                for warning in form.warnings:
                    messages.warning(request, warning)
            entry = form.save()
            messages.success(request, f'Entry "{entry.title}" created successfully.')
            return redirect('encyclopedia:entry', slug=entry.slug)
    else:
        initial_title = request.GET.get('title', '')
        form = EntryForm(initial={'title': initial_title})
    return render(request, 'encyclopedia/create.html', {'form': form, 'recent': recent})

def edit(request, slug):
    entry = get_object_or_404(Entry, slug__iexact=slug)
    recent = Entry.objects.order_by('-updated_at')[:5]
    if request.method == 'POST':
        form = EntryForm(request.POST, instance=entry)
        if form.is_valid():
            if form.warnings:
                for warning in form.warnings:
                    messages.warning(request, warning)
            form.save()
            messages.success(request, f'Entry "{entry.title}" updated successfully.')
            return redirect('encyclopedia:entry', slug=entry.slug)
    else:
        form = EntryForm(instance=entry)
    return render(request, 'encyclopedia/edit.html', {
        'form': form,
        'title': entry.title,
        'recent': recent
    })

def random_entry(request):
    entries = list(Entry.objects.all())
    if not entries:
        raise Http404("No entries exist.")
    entry = random.choice(entries)
    return redirect('encyclopedia:entry', slug=entry.slug)

def handler404(request, exception):
    return render(request, 'encyclopedia/error.html', {'message': f'The page "{request.path}" does not exist.'}, status=404)

def raw(request, slug):
    entry = get_object_or_404(Entry, slug__iexact=slug)
    return JsonResponse({'title': entry.title, 'content': entry.content})

@csrf_exempt
def preview(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            content = data.get('content', '')
            html = markdown_to_html(content)
            return JsonResponse({'html': html})
        except Exception:
            return JsonResponse({'error': 'Invalid request'}, status=400)
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def delete_entry(request, slug):
    entry = get_object_or_404(Entry, slug__iexact=slug)
    entry.delete()
    messages.success(request, f'Entry "{entry.title}" deleted successfully.')
    return redirect('encyclopedia:index')