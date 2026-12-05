from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Service


class StaticViewSitemap(Sitemap):
    priority = 0.7
    changefreq = 'monthly'

    def items(self):
        return [
            'core:home',
            'core:services_list',
            'core:laboratory',
            'core:about',
            'core:reviews',
            'core:vacancies',
            'core:contacts',
        ]

    def location(self, item):
        return reverse(item)


class ServiceSitemap(Sitemap):
    priority = 0.8
    changefreq = 'monthly'

    def items(self):
        return Service.objects.filter(is_active=True)
