from types import SimpleNamespace

from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Career
from .seo import canonical_host


class CanonicalSitemap(Sitemap):
    protocol = 'https'

    def get_urls(self, page=1, site=None, protocol=None):
        host = canonical_host().removeprefix('https://').removeprefix('http://')
        site = SimpleNamespace(domain=host, name=host)
        return super().get_urls(page=page, site=site, protocol='https')


class StaticViewSitemap(CanonicalSitemap):
    def items(self):
        return [
            ('index', 1.0, 'weekly'),
            ('about', 0.8, 'monthly'),
            ('gallery', 0.7, 'weekly'),
            ('careers', 0.7, 'weekly'),
        ]

    def location(self, item):
        return reverse(item[0])

    def priority(self, item):
        return item[1]

    def changefreq(self, item):
        return item[2]


class CareerSitemap(CanonicalSitemap):
    changefreq = 'weekly'
    priority = 0.6

    def items(self):
        return Career.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()
