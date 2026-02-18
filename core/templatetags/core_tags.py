from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def stars(value):
    """Render a numeric rating as star characters."""
    try:
        val = float(value)
    except (TypeError, ValueError):
        val = 0
    full = int(val)
    empty = 5 - full
    return mark_safe(
        f'<span class="stars">{"★" * full}</span>'
        f'<span class="stars-empty">{"★" * empty}</span>'
    )


@register.filter
def status_badge(status):
    """Return a CSS class for the order status badge."""
    mapping = {
        'pending': 'badge-pending',
        'in_progress': 'badge-progress',
        'completed': 'badge-completed',
        'paid': 'badge-paid',
        'canceled': 'badge-canceled',
    }
    css = mapping.get(status, '')
    return css
