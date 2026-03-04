from django.urls import path
from . import views, api_views

app_name = 'encyclopedia'

urlpatterns = [
    path('', views.index, name='index'),
    path('wiki/<slug:slug>/', views.entry, name='entry'),
    path('search/', views.search, name='search'),
    path('create/', views.create, name='create'),
    path('edit/<slug:slug>/', views.edit, name='edit'),
    path('delete/<slug:slug>/', views.delete_entry, name='delete'),
    path('random/', views.random_entry, name='random'),
    path('raw/<slug:slug>/', views.raw, name='raw'),    
    path('preview/', views.preview, name='preview'),       

    # API endpoints
    path('api/entries/', api_views.entry_list, name='api_entry_list'),
    path('api/entries/<str:title>/', api_views.entry_detail, name='api_entry_detail'),
    path('api/search-suggestions/', api_views.search_suggestions, name='search_suggestions'),
]