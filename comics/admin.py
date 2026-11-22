from django.contrib import admin
from django.utils.html import format_html

from .models import Editorial, Comic, Reserva


@admin.register(Editorial)
class EditorialAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)


@admin.register(Comic)
class ComicAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'editorial', 'tomo', 'stock', 'precio_chileno', 'tapa_dura', 'disponible')
    list_filter = ('editorial', 'tapa_dura', 'disponible')
    search_fields = ('titulo',)
    list_per_page = 20

    @admin.display(description='Precio')
    def precio_chileno(self, obj):
        return format_html('${}', f'{obj.precio:,.0f}'.replace(',', '.'))


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'comic', 'nombre', 'rut', 'cantidad', 'fecha_reserva')
    list_filter = ('comic',)
    search_fields = ('nombre', 'rut')
    readonly_fields = ('codigo', 'fecha_reserva')
    list_per_page = 20
