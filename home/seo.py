"""SEO helpers: absolute URLs and JSON-LD payloads."""

from __future__ import annotations

import json
import re
from typing import Any

from django.conf import settings
from django.urls import reverse


CLINIC_SERVICES = [
    'Out-patient',
    'In-patient',
    'Maternity & MCH',
    'Laboratory',
    'X-ray & Ultra-sound',
    'CCC / PMTCT / HTS',
    'Referral & Mortuary',
]


def canonical_host() -> str:
    host = getattr(settings, 'SITE_CANONICAL_HOST', '') or 'https://www.stanthonyhcabossi.org'
    return host.rstrip('/')


def absolute_url(path: str) -> str:
    if path.startswith('http://') or path.startswith('https://'):
        return path
    if not path.startswith('/'):
        path = f'/{path}'
    return f'{canonical_host()}{path}'


def absolute_static(path: str) -> str:
    static_url = settings.STATIC_URL or '/static/'
    if not static_url.startswith('/'):
        static_url = f'/{static_url}'
    if not static_url.endswith('/'):
        static_url = f'{static_url}/'
    clean = path.lstrip('/')
    return absolute_url(f'{static_url}{clean}')


def parse_geo_from_maps_embed(url: str) -> dict[str, float] | None:
    """Extract lat/lng from the default Google Maps embed query if present."""
    if not url:
        return None
    match = re.search(r'@(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)', url)
    if not match:
        return None
    return {
        'latitude': float(match.group(1)),
        'longitude': float(match.group(2)),
    }


def clinic_json_ld() -> dict[str, Any]:
    logo = absolute_static(getattr(settings, 'SEO_OG_IMAGE', 'img/logo.png'))
    geo = parse_geo_from_maps_embed(getattr(settings, 'GOOGLE_MAPS_EMBED_URL', ''))
    data: dict[str, Any] = {
        '@context': 'https://schema.org',
        '@type': 'MedicalClinic',
        'name': getattr(settings, 'SITE_NAME', "St. Anthony's Health Centre Abossi"),
        'url': canonical_host() + '/',
        'logo': logo,
        'image': logo,
        'telephone': getattr(settings, 'SEO_PHONE_E164', '+254739983657'),
        'email': getattr(settings, 'SEO_EMAIL', 'info@stanthonyhcabossi.org'),
        'address': {
            '@type': 'PostalAddress',
            'streetAddress': 'Abossi – Ndanai Road',
            'addressLocality': 'Abossi',
            'addressRegion': 'Narok County',
            'postalCode': '20404',
            'addressCountry': 'KE',
            'postOfficeBoxNumber': '173-20404',
        },
        'openingHoursSpecification': [
            {
                '@type': 'OpeningHoursSpecification',
                'dayOfWeek': [
                    'Monday',
                    'Tuesday',
                    'Wednesday',
                    'Thursday',
                    'Friday',
                    'Saturday',
                    'Sunday',
                ],
                'opens': '00:00',
                'closes': '23:59',
            }
        ],
        'hasOfferCatalog': {
            '@type': 'OfferCatalog',
            'name': 'Clinical services',
            'itemListElement': [
                {
                    '@type': 'Offer',
                    'itemOffered': {
                        '@type': 'MedicalProcedure',
                        'name': service,
                    },
                }
                for service in CLINIC_SERVICES
            ],
        },
    }
    if geo:
        data['geo'] = {
            '@type': 'GeoCoordinates',
            'latitude': geo['latitude'],
            'longitude': geo['longitude'],
        }
    return data


def webpage_json_ld(*, name: str, description: str, path: str) -> dict[str, Any]:
    return {
        '@context': 'https://schema.org',
        '@type': 'WebPage',
        'name': name,
        'description': description,
        'url': absolute_url(path),
        'isPartOf': {
            '@type': 'WebSite',
            'name': getattr(settings, 'SITE_NAME', "St. Anthony's Health Centre Abossi"),
            'url': canonical_host() + '/',
        },
    }


def breadcrumb_json_ld(items: list[tuple[str, str]]) -> dict[str, Any]:
    """items: list of (name, path)."""
    return {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {
                '@type': 'ListItem',
                'position': index,
                'name': name,
                'item': absolute_url(path),
            }
            for index, (name, path) in enumerate(items, start=1)
        ],
    }


def job_posting_json_ld(career) -> dict[str, Any]:
    employment_map = {
        'full_time': 'FULL_TIME',
        'part_time': 'PART_TIME',
        'contract': 'CONTRACTOR',
        'internship': 'INTERN',
    }
    data: dict[str, Any] = {
        '@context': 'https://schema.org',
        '@type': 'JobPosting',
        'title': career.title,
        'description': career.description,
        'datePosted': career.posted_at.date().isoformat(),
        'hiringOrganization': {
            '@type': 'MedicalClinic',
            'name': getattr(settings, 'SITE_NAME', "St. Anthony's Health Centre Abossi"),
            'sameAs': canonical_host() + '/',
        },
        'jobLocation': {
            '@type': 'Place',
            'address': {
                '@type': 'PostalAddress',
                'streetAddress': career.location or 'Abossi, Trans Mara East, Narok County',
                'addressLocality': 'Abossi',
                'addressRegion': 'Narok County',
                'addressCountry': 'KE',
            },
        },
        'employmentType': employment_map.get(career.employment_type, 'FULL_TIME'),
        'url': absolute_url(career.get_absolute_url()),
    }
    if career.closing_date:
        data['validThrough'] = career.closing_date.isoformat()
    return data


def dumps_json_ld(*graphs: dict[str, Any]) -> str:
    if len(graphs) == 1:
        payload: Any = graphs[0]
    else:
        payload = {
            '@context': 'https://schema.org',
            '@graph': [
                {k: v for k, v in g.items() if k != '@context'}
                for g in graphs
            ],
        }
    return json.dumps(payload, ensure_ascii=False, separators=(',', ':'))


def robots_txt_body() -> str:
    sitemap = absolute_url(reverse('sitemap'))
    return (
        'User-agent: *\n'
        'Allow: /\n'
        'Disallow: /admin/\n'
        'Disallow: /manage/\n'
        'Disallow: /login/\n'
        'Disallow: /book/\n'
        '\n'
        f'Sitemap: {sitemap}\n'
    )
