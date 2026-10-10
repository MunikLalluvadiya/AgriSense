from django.urls import path
from .views import season, crops, fertilizer, seed, profit, utilized, table

urlpatterns = [
    path('season', season, name='season'),
    path('season/', season),
    path('crops', crops, name='crops'),
    path('crops/', crops),
    path('fertilizer', fertilizer, name='fertilizer'),
    path('fertilizer/', fertilizer),
    path('seed', seed, name='seed'),
    path('seed/', seed),
    path('profit', profit, name='profit'),
    path('profit/', profit),
    path('utilized', utilized, name='utilized'),
    path('utilized/', utilized),
    path('table', table, name='table'),
    path('table/', table),
]