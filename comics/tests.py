from django.test import TestCase
from django.urls import reverse

from .models import Editorial, Comic


class CatalogoYReservaTests(TestCase):
    def setUp(self):
        editorial = Editorial.objects.create(nombre='Editorial Prueba')
        self.comic = Comic.objects.create(
            titulo='Cómic Disponible',
            editorial=editorial,
            portada='portadas/prueba.png',
            precio=12990,
            tomo=1,
            tapa_dura=False,
            stock=2,
            disponible=True,
        )

    def test_catalogo_no_muestra_no_disponible(self):
        self.comic.disponible = False
        self.comic.save()
        response = self.client.get(reverse('comics:catalogo'))
        self.assertNotContains(response, 'Cómic Disponible')

    def test_reserva_descuenta_stock(self):
        response = self.client.post(
            reverse('comics:reservar', args=[self.comic.pk]),
            {
                'nombre': 'Ana Pérez',
                'correo': 'ana@example.cl',
                'rut': '12.345.678-5',
                'cantidad': 1,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.comic.refresh_from_db()
        self.assertEqual(self.comic.stock, 1)

    def test_cantidad_mayor_a_stock_muestra_error(self):
        response = self.client.post(
            reverse('comics:reservar', args=[self.comic.pk]),
            {
                'nombre': 'Ana Pérez',
                'correo': 'ana@example.cl',
                'rut': '12.345.678-5',
                'cantidad': 3,
            },
        )
        self.assertContains(response, 'Solo quedan 2 ejemplares disponibles')
        self.comic.refresh_from_db()
        self.assertEqual(self.comic.stock, 2)

    def test_comic_inexistente_responde_404(self):
        response = self.client.get(reverse('comics:detalle', args=[999]))
        self.assertEqual(response.status_code, 404)
