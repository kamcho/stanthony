from django.conf import settings

from home.seo import absolute_static, absolute_url, canonical_host


def site_maps(request):
    return {
        'google_maps_embed_url': getattr(settings, 'GOOGLE_MAPS_EMBED_URL', ''),
        'google_maps_link_url': getattr(settings, 'GOOGLE_MAPS_LINK_URL', ''),
    }


def seo(request):
    path = request.path or '/'
    og_image = getattr(settings, 'SEO_OG_IMAGE', 'img/logo.png')
    if og_image.startswith('http://') or og_image.startswith('https://'):
        og_image_url = og_image
    else:
        og_image_url = absolute_static(og_image)

    return {
        'seo_site_name': getattr(settings, 'SITE_NAME', "St. Anthony's Health Centre Abossi"),
        'seo_canonical_host': canonical_host(),
        'seo_canonical_url': absolute_url(path.split('?', 1)[0]),
        'seo_default_description': getattr(settings, 'SEO_DEFAULT_DESCRIPTION', ''),
        'seo_og_image_url': og_image_url,
        'seo_locale': getattr(settings, 'SEO_LOCALE', 'en_KE'),
        'seo_twitter_card': 'summary_large_image',
        'google_site_verification': getattr(settings, 'GOOGLE_SITE_VERIFICATION', ''),
    }
