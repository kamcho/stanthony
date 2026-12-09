from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from home.models import Career, GalleryImage


def _jpeg(name='photo.jpg'):
    buf = BytesIO()
    Image.new('RGB', (32, 32), color=(20, 140, 100)).save(buf, format='JPEG')
    return SimpleUploadedFile(name, buf.getvalue(), content_type='image/jpeg')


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


class GalleryMultiUploadTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username='gallery_staff',
            password='test-pass-123',
        )
        self.client.login(username='gallery_staff', password='test-pass-123')

    def test_upload_page_allows_multiple(self):
        response = self.client.get(reverse('manage_gallery_upload'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'multiple', html=False)
        self.assertContains(response, 'name="images"', html=False)

    def test_upload_multiple_images(self):
        response = self.client.post(
            reverse('manage_gallery_upload'),
            {
                'caption': 'Batch upload',
                'category': GalleryImage.Category.FACILITY,
                'is_active': 'on',
                'sort_order': '10',
                'images': [_jpeg('ward-north.jpg'), _jpeg('pharmacy-desk.jpg')],
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(GalleryImage.objects.count(), 2)
        titles = set(GalleryImage.objects.values_list('title', flat=True))
        self.assertEqual(titles, {'ward north', 'pharmacy desk'})
        orders = list(GalleryImage.objects.order_by('sort_order').values_list('sort_order', flat=True))
        self.assertEqual(orders, [10, 11])
