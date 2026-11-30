from django.test import TestCase
from django.urls import reverse

from home.models import Career


class SeoPackageTests(TestCase):
    def test_robots_txt(self):
        response = self.client.get('/robots.txt')
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertIn('Disallow: /admin/', body)
        self.assertIn('Disallow: /manage/', body)
        self.assertIn('Disallow: /login/', body)
        self.assertIn('Disallow: /book/', body)
        self.assertIn('Sitemap: https://www.stanthonyhcabossi.org/sitemap.xml', body)

    def test_sitemap_includes_public_pages(self):
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertIn('https://www.stanthonyhcabossi.org/', body)
        self.assertIn('https://www.stanthonyhcabossi.org/about/', body)
        self.assertIn('https://www.stanthonyhcabossi.org/gallery/', body)
        self.assertIn('https://www.stanthonyhcabossi.org/careers/', body)
        self.assertNotIn('/book/', body)
        self.assertNotIn('/manage/', body)

    def test_sitemap_includes_active_career(self):
        career = Career.objects.create(
            title='Theatre Nurse',
            department=Career.Department.NURSING,
            summary='Provide peri-operative nursing care.',
            description='Full role description for theatre nurse.',
            responsibilities='Assist in theatre\nPatient recovery',
            requirements='Valid nursing licence',
            is_active=True,
        )
        response = self.client.get('/sitemap.xml')
        self.assertContains(response, career.get_absolute_url())

    def test_homepage_meta_and_clinic_schema(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="description"', html=False)
        self.assertContains(response, 'rel="canonical"', html=False)
        self.assertContains(response, 'property="og:title"', html=False)
        self.assertContains(response, 'MedicalClinic')
        self.assertContains(response, '+254739983657')
        self.assertContains(response, 'application/ld+json')

    def test_login_is_noindex(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'noindex, nofollow')
