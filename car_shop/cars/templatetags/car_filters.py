from django import template
import re

register = template.Library()

@register.filter
def format_price(value):
    """Форматирует число с пробелами: 1000000 → 1 000 000"""
    try:
        value = int(float(value))
        return f"{value:,}".replace(",", " ")
    except (ValueError, TypeError):
        return value


@register.filter
def format_phone(value):
    """Форматирует телефон: +79991234567 → +7 (999) 123-45-67"""
    if not value:
        return ""
    # Убираем всё кроме цифр
    digits = re.sub(r'\D', '', str(value))
    
    if len(digits) == 11 and digits.startswith('7'):
        return f"+7 ({digits[1:4]}) {digits[4:7]}-{digits[7:9]}-{digits[9:11]}"
    elif len(digits) == 11 and digits.startswith('8'):
        return f"8 ({digits[1:4]}) {digits[4:7]}-{digits[7:9]}-{digits[9:11]}"
    elif len(digits) == 10:
        return f"+7 ({digits[0:3]}) {digits[3:6]}-{digits[6:8]}-{digits[8:10]}"
    else:
        return value