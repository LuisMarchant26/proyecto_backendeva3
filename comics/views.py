from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ReservaForm
from .models import Editorial, Comic, Reserva


def catalogo(request):
    comics = Comic.objects.filter(disponible=True).select_related('editorial')
    consulta = request.GET.get('q', '').strip()
    editorial_id = request.GET.get('editorial', '').strip()

    if consulta:
        comics = comics.filter(titulo__icontains=consulta)
    if editorial_id:
        comics = comics.filter(editorial_id=editorial_id)

    return render(request, 'comics/catalogo.html', {
        'comics': comics,
        'editoriales': Editorial.objects.all(),
        'consulta': consulta,
        'editorial_seleccionada': editorial_id,
    })


def detalle(request, pk):
    comic = get_object_or_404(Comic.objects.select_related('editorial'), pk=pk, disponible=True)
    return render(request, 'comics/detalle.html', {'comic': comic})


@transaction.atomic
def reservar(request, pk):
    comic = get_object_or_404(Comic.objects.select_for_update(), pk=pk, disponible=True)
    if comic.stock < 1:
        raise Http404('El cómic está agotado.')

    if request.method == 'POST':
        form = ReservaForm(request.POST)
        if form.is_valid():
            cantidad = form.cleaned_data['cantidad']
            if cantidad > comic.stock:
                form.add_error('cantidad', f'Solo quedan {comic.stock} ejemplares disponibles.')
            else:
                reserva = form.save(commit=False)
                reserva.comic = comic
                reserva.save()
                comic.stock -= cantidad
                comic.save(update_fields=['stock'])
                return redirect('comics:comprobante', codigo=reserva.codigo)
    else:
        form = ReservaForm()

    return render(request, 'comics/reservar.html', {'comic': comic, 'form': form})


def comprobante(request, codigo):
    reserva = get_object_or_404(
        Reserva.objects.select_related('comic', 'comic__editorial'),
        codigo=codigo,
    )
    return render(request, 'comics/comprobante.html', {'reserva': reserva})
