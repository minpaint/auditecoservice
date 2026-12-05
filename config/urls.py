from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from core.sitemaps import ServiceSitemap, StaticViewSitemap

sitemaps = {
    'static': StaticViewSitemap,
    'services': ServiceSitemap,
}

admin.site.site_header = 'ООО «АудитЭкоСервис» — Панель управления'
admin.site.site_title = 'АудитЭкоСервис Admin'
admin.site.index_title = 'Управление услугами, отзывами и заявками'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    path('', include('core.urls')),
]
