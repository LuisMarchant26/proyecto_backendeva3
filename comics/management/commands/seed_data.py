from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group, Permission
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw
from io import BytesIO

from comics.models import Editorial, Comic, Reserva


class Command(BaseCommand):
    help = 'Carga usuarios, permisos y datos de prueba'

    def crear_portada(self, titulo, color):
        imagen = Image.new('RGB', (600, 900), color)
        dibujo = ImageDraw.Draw(imagen)
        dibujo.rectangle((35, 35, 565, 865), outline='white', width=8)
        palabras = titulo.split()
        dibujo.text((300, 430), '\n'.join(palabras), fill='white', anchor='mm', align='center', spacing=12)
        buffer = BytesIO()
        imagen.save(buffer, format='PNG')
        return ContentFile(buffer.getvalue(), name=f'{titulo.lower().replace(" ", "-")}.png')

    def handle(self, *args, **options):
        admin, creado = User.objects.get_or_create(username='admin', defaults={'is_staff': True, 'is_superuser': True})
        admin.set_password('Inacap.2026')
        admin.is_staff = True
        admin.is_superuser = True
        admin.save()

        tienda, creado = User.objects.get_or_create(username='tienda', defaults={'is_staff': True})
        tienda.set_password('Inacap.2026')
        tienda.is_staff = True
        tienda.is_superuser = False
        tienda.save()

        grupo, _ = Group.objects.get_or_create(name='Tienda')
        permisos_nombres = [
            ('comics', 'editorial', 'view_editorial'),
            ('comics', 'editorial', 'add_editorial'),
            ('comics', 'editorial', 'change_editorial'),
            ('comics', 'comic', 'view_comic'),
            ('comics', 'comic', 'add_comic'),
            ('comics', 'comic', 'change_comic'),
            ('comics', 'reserva', 'view_reserva'),
        ]
        permisos = []
        for app_label, model, codename in permisos_nombres:
            permisos.append(Permission.objects.get(content_type__app_label=app_label, codename=codename, content_type__model=model))
        grupo.permissions.set(permisos)
        tienda.groups.set([grupo])

        editoriales = {}
        for nombre in ['Marvel', 'DC Comics', 'Manga Center']:
            editorial, _ = Editorial.objects.get_or_create(nombre=nombre)
            editoriales[nombre] = editorial

        datos = [
            ('Spider-Man: Reino de Sombras', 'Marvel', 12990, 1, True, 8, True, '#9b1c31'),
            ('Batman: Ciudad Oscura', 'DC Comics', 14990, 3, True, 5, True, '#202536'),
            ('Naruto: Camino Ninja', 'Manga Center', 10990, 12, False, 10, True, '#e87900'),
            ('X-Men: Días del Futuro', 'Marvel', 11990, 2, False, 0, True, '#3567a8'),
            ('Wonder Woman: Origen', 'DC Comics', 13990, 1, True, 4, False, '#bd2530'),
            ('One Piece: Nuevo Mundo', 'Manga Center', 8990, 20, False, 7, True, '#168f86'),
        ]
        for titulo, editorial_nombre, precio, tomo, tapa, stock, disponible, color in datos:
            comic, creado = Comic.objects.get_or_create(
                titulo=titulo,
                defaults={
                    'editorial': editoriales[editorial_nombre],
                    'precio': precio,
                    'tomo': tomo,
                    'tapa_dura': tapa,
                    'stock': stock,
                    'disponible': disponible,
                    'descripcion': f'Edición especial de {titulo}.',
                    'isbn': f'978-956-{tomo:04d}',
                    'paginas': 180 + tomo,
                },
            )
            if creado:
                comic.portada.save(
                    f'{titulo.lower().replace(" ", "-")}.png',
                    self.crear_portada(titulo, color),
                    save=True,
                )

        Reserva.objects.all().delete()
        comics = list(Comic.objects.filter(disponible=True, stock__gt=0))
        reservas = [
            ('Ana Pérez', 'ana@example.cl', '12.345.678-5', 1),
            ('Luis Soto', 'luis@example.cl', '16.414.430-5', 2),
            ('Camila Rojas', 'camila@example.cl', '14.472.717-7', 1),
            ('Diego Torres', 'diego@example.cl', '19.946.321-7', 3),
        ]
        for i, (nombre, correo, rut, cantidad) in enumerate(reservas):
            reserva = Reserva.objects.create(
                comic=comics[i % len(comics)],
                nombre=nombre,
                correo=correo,
                rut=rut,
                cantidad=cantidad,
            )
            comic = reserva.comic
            if comic.stock >= cantidad:
                comic.stock -= cantidad
                comic.save(update_fields=['stock'])

        self.stdout.write(self.style.SUCCESS('Datos de prueba cargados correctamente'))
