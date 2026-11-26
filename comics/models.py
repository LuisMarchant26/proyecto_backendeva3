from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
import uuid
import re


def validar_rut(rut):
    rut = rut.strip().upper()
    if not rut:
        raise ValidationError('Debe ingresar el RUT.')

    if not re.fullmatch(r'\d{1,2}(?:\.\d{3}){2}-[\dK]', rut):
        raise ValidationError('El RUT debe tener formato válido, por ejemplo 12.345.678-5.')

    limpio = rut.replace('.', '').replace('-', '')
    if len(limpio) < 2:
        raise ValidationError('El RUT no tiene un formato válido.')

    cuerpo = limpio[:-1]
    digito = limpio[-1]
    if not cuerpo.isdigit() or (digito != 'K' and not digito.isdigit()):
        raise ValidationError('El RUT no tiene un formato válido.')

    suma = 0
    factor = 2
    for caracter in reversed(cuerpo):
        suma += int(caracter) * factor
        factor = factor + 1 if factor < 7 else 2
    resto = 11 - (suma % 11)
    esperado = '0' if resto == 11 else 'K' if resto == 10 else str(resto)
    if digito != esperado:
        raise ValidationError('El dígito verificador del RUT no es correcto.')


class Editorial(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name = 'Editorial'
        verbose_name_plural = 'Editoriales'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Comic(models.Model):
    titulo = models.CharField('Título', max_length=150)
    editorial = models.ForeignKey(Editorial, on_delete=models.CASCADE, related_name='comics')
    portada = models.ImageField('Portada', upload_to='portadas/')
    precio = models.PositiveIntegerField('Precio', validators=[MinValueValidator(1)])
    tomo = models.PositiveIntegerField('Número de tomo', validators=[MinValueValidator(1)])
    tapa_dura = models.BooleanField('Tapa dura', default=False)
    stock = models.PositiveIntegerField('Stock', default=0)
    disponible = models.BooleanField('Disponible para la venta', default=True)
    descripcion = models.TextField('Descripción', blank=True)
    isbn = models.CharField('ISBN', max_length=20, blank=True)
    paginas = models.PositiveIntegerField('Páginas', default=100)
    oferta = models.PositiveBigIntegerField("precio"+precio*10/100)

    class Meta:
        verbose_name = 'Cómic'
        verbose_name_plural = 'Cómics'
        ordering = ['titulo']

    def __str__(self):
        return self.titulo


class Reserva(models.Model):
    comic = models.ForeignKey(Comic, on_delete=models.CASCADE, related_name='reservas')
    nombre = models.CharField('Nombre', max_length=100)
    correo = models.EmailField('Correo')
    rut = models.CharField('RUT', max_length=12, validators=[validar_rut])
    cantidad = models.PositiveIntegerField('Cantidad', validators=[MinValueValidator(1)])
    fecha_reserva = models.DateTimeField('Fecha y hora', default=timezone.now)
    codigo = models.UUIDField('Código', default=uuid.uuid4, editable=False, unique=True)

    class Meta:
        verbose_name = 'Reserva'
        verbose_name_plural = 'Reservas'
        ordering = ['-fecha_reserva']

    def __str__(self):
        return f'Reserva {self.codigo}'

    @property
    def total(self):
        return self.cantidad * self.comic.precio
