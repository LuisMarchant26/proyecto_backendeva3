from django import template

register = template.Library()


@register.filter
def pesos(valor):
    return f"${valor:,.0f}".replace(',', '.')
