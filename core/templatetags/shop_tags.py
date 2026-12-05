from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from django import template

register = template.Library()

MAX_STARS=5


def to_decimal(value):
    if value is None or value== '':
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


@register.filter
def euro(value):
    amount = to_decimal(value)
    if amount is None or not amount.is_finite():
        return ''
    amount = amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return f'{amount}\u00a0€'


@register.inclusion_tag('products/includes/rating_stars.html')
def rating_stars(value):
    rating = to_decimal(value)
    if rating is None or not rating.is_finite():
        filled=0
    else:
        filled = int(rating.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    filled = max(0, min(MAX_STARS, filled))
    return {'stars': [number <= filled for number in range(1, MAX_STARS + 1)]}
