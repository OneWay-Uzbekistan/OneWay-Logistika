from django import template
from decimal import Decimal

register = template.Library()

@register.filter
def to_int(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return value

@register.filter
def multiply(value, arg):
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return ''

@register.filter

def subtract(value, arg):

    try:

        return float(value) - float(arg)

    except (ValueError, TypeError):

        return ''



@register.filter



def abs_url(url):



    if not url:



        return ""



    if url.startswith('http://') or url.startswith('https://'):



        return url



    return f'https://{url}'







@register.filter



def force_https(url):



    if not url:



        return ""



    if url.startswith('//'):



        return f'https:{url}'



    if url.startswith('http://'):



        return url.replace('http://', 'https://', 1)



    if not url.startswith('https://') and not url.startswith('/'):



        return f'https://{url}'



    return url




