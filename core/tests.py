from django.test import TestCase
from django.urls import reverse

class PageLoadTests(TestCase):
    def test_pages(self):
        pages = ['index', 'about', 'contact', 'dashboard', 'forgot', 'help', 'login', 'results', 'signup', 'upload']
        for page in pages:
            url = reverse(page)
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f"Page {page} failed to load.")
