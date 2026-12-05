"""Semantic icon helpers (Twemoji-rendered SVG icons, makby pattern)."""

from django import template
from django.conf import settings
from django.utils.html import format_html

register = template.Library()


_BLOCK_ICON_ALIASES = {
    'labor': 'attestation',
    'lab': 'laboratory',
    'other': 'scope',
    'shield': 'attestation',
    'shield-check': 'attestation',
    'microscope': 'laboratory',
    'wind': 'ventilation',
    'leaf': 'ecology',
    'clipboard-check': 'scope',
    'building-check': 'construction',
    'hardhat': 'occupational-safety',
    'document': 'protocols',
    'percent': 'pricing',
}

_BLOCK_ICONS = {
    'air', 'attestation', 'benefits', 'building', 'calendar', 'career',
    'clients', 'company', 'compliance', 'construction', 'contact',
    'description', 'ecology', 'faq', 'factors', 'form', 'laboratory',
    'light', 'mail', 'noise', 'occupational-safety', 'pricing', 'privacy',
    'process', 'protocols', 'quote', 'regions', 'regulatory', 'related',
    'requirements', 'responsibilities', 'results', 'reviews', 'scope',
    'services', 'steps', 'temperature', 'trust', 'vacancy', 'ventilation',
}


def _block_icon_html(name: str, css_class: str = 'block-icon'):
    resolved = _BLOCK_ICON_ALIASES.get((name or '').strip(), (name or '').strip())
    if resolved not in _BLOCK_ICONS:
        resolved = 'description'
    return format_html(
        '<img class="{}" src="{}" width="32" height="32" alt="">',
        css_class,
        f"{settings.STATIC_URL.rstrip('/')}/img/icons/{resolved}.svg",
    )


@register.simple_tag
def block_icon(name: str, css_class: str = 'block-icon'):
    """Render a local decorative SVG for content blocks (never used by navigation)."""
    return _block_icon_html(name, css_class)


@register.simple_tag
def service_block_icon(icon_name: str, css_class: str = 'block-icon'):
    return _block_icon_html(icon_name, css_class)


@register.simple_tag
def service_hero_image(icon_name: str):
    """Return the generated hero background matching a service direction."""
    names = {
        'shield-check': 'hero-service-attestation.webp',
        'microscope': 'hero-laboratory.webp',
        'wind': 'hero-service-ventilation.webp',
        'leaf': 'hero-service-ecology.webp',
        'clipboard-check': 'hero-service-documents.webp',
        'building-check': 'hero-service-construction.webp',
        'hardhat': 'hero-service-safety.webp',
    }
    filename = names.get(icon_name or '', 'hero-home.webp')
    return f"{settings.STATIC_URL.rstrip('/')}/img/heroes/{filename}"


@register.simple_tag
def hero_image(filename: str):
    """Return a generated page hero URL without requiring a collected manifest."""
    safe_name = (filename or '').rsplit('/', 1)[-1]
    if safe_name not in {
        'hero-home.webp', 'hero-services.webp', 'hero-laboratory.webp',
        'hero-about.webp', 'hero-reviews.webp', 'hero-vacancies.webp',
        'hero-contacts.webp', 'hero-privacy.webp', 'hero-team.webp',
    }:
        safe_name = 'hero-home.webp'
    return f"{settings.STATIC_URL.rstrip('/')}/img/heroes/{safe_name}"


@register.simple_tag
def step_block_icon(number, css_class: str = 'block-icon'):
    names = {'1': 'contact', '01': 'contact', '2': 'pricing', '02': 'pricing',
             '3': 'laboratory', '03': 'laboratory', '4': 'results', '04': 'results',
             '5': 'compliance', '05': 'compliance'}
    return _block_icon_html(names.get(str(number or '').strip(), 'steps'), css_class)


@register.simple_tag
def trust_block_icon(title: str, description: str = '', css_class: str = 'block-icon'):
    text = f'{title} {description}'.lower()
    rules = (
        (('опыт', '2013', 'лет', 'команд', 'инженер', 'штат'), 'career'),
        (('лаборатор', 'прибор', 'оборудован', 'поверен'), 'laboratory'),
        (('аккредитац', 'бгца', 'экспертиз', 'согласован', 'стандарт', 'гост'), 'attestation'),
        (('доставк', 'под ключ', 'печата', 'переплёт'), 'results'),
        (('транспорт', 'выезд', 'беларус', 'оператив', 'срок'), 'regions'),
        (('цен', 'скидк', 'смет', 'прозрач', 'стоим'), 'pricing'),
        (('поддержк', 'сопровожд', 'консультац'), 'contact'),
    )
    icon_name = next((name for keys, name in rules if any(key in text for key in keys)), 'trust')
    return _block_icon_html(icon_name, css_class)


@register.simple_tag
def review_block_icon(category_key: str, css_class: str = 'block-icon'):
    names = {
        'attestation': 'attestation',
        'ecology': 'ecology',
        'ventilation': 'ventilation',
        'aspiration': 'construction',
    }
    return _block_icon_html(names.get(category_key or '', 'reviews'), css_class)


@register.simple_tag
def fact_block_icon(label: str, value: str = '', css_class: str = 'block-icon'):
    text = f'{label} {value}'.lower()
    rules = (
        (('аттестат', 'аккредитац', 'бгца', 'стандарт', 'реестр'), 'attestation'),
        (('госэксперт', 'документ', 'протокол', 'паспорт', 'инструкц', 'суот', 'пк', 'пэк', 'ндв'), 'protocols'),
        (('хранен', 'архив'), 'regulatory'),
        (('новые рабоч', 'создан'), 'building'),
        (('стоим', 'цена', 'бел. руб', 'скидк', 'бюджет'), 'pricing'),
        (('выезд', 'беларус', 'минск', 'регион', 'област', 'географ'), 'regions'),
        (('доставк', 'пакет', 'формат', 'сдач'), 'results'),
        (('лаборатор', 'замер', 'испытан', 'прибор'), 'laboratory'),
        (('вентиляц', 'аспирац', 'воздух', 'выброс'), 'ventilation'),
        (('эколог', 'отход', 'природ'), 'ecology'),
        (('срок', 'периодич', 'месяц', 'лет', 'действует', 'дата'), 'calendar'),
    )
    icon_name = next((name for keys, name in rules if any(key in text for key in keys)), 'compliance')
    return _block_icon_html(icon_name, css_class)

SERVICE_ICONS = {
    'shield-check': '🛡️',
    'microscope': '🔬',
    'wind': '💨',
    'leaf': '🌿',
    'clipboard-check': '📋',
    'building-check': '🏗️',
    'hardhat': '🦺',
}

_FACT_RULES = (
    (('аттестат', 'аккредитац', 'бгца', 'стандарт', 'реестр'), '🏅'),
    (('стоим', 'цена', 'бел. руб', 'скидк', 'бюджет'), '💰'),
    (('срок', 'периодич', 'месяц', 'лет', 'действует', 'дата'), '⏱️'),
    (('выезд', 'беларус', 'минск', 'регион', 'област', 'географ'), '🚐'),
    (('доставк', 'пакет', 'формат'), '📦'),
    (('документ', 'протокол', 'паспорт', 'инструкц', 'суот', 'пк', 'пэк', 'ндв'), '📄'),
    (('лаборатор', 'замер', 'испытан', 'прибор'), '🔬'),
    (('вентиляц', 'аспирац', 'воздух', 'выброс'), '💨'),
    (('эколог', 'отход', 'природ'), '🌿'),
    (('допуск', 'разрешен', 'по', 'эколог'), '⚙️'),
)

_TRUST_RULES = (
    (('опыт', '2013', 'лет', 'команд', 'инженер', 'штат'), '🏆'),
    (('лаборатор', 'прибор', 'оборудован', 'поверен'), '🔬'),
    (('аккредитац', 'бгца', 'экспертиз', 'согласован', 'стандарт', 'гост'), '🏅'),
    (('доставк', 'под ключ', 'печата', 'переплёт'), '📦'),
    (('транспорт', 'выезд', 'беларус', 'оператив', 'срок'), '🚐'),
    (('цен', 'скидк', 'смет', 'прозрач', 'стоим'), '💰'),
    (('поддержк', 'сопровожд', 'консультац'), '🤝'),
)

_STEP_ICONS = {
    '1': '📞',
    '01': '📞',
    '2': '🔬',
    '02': '🔬',
    '3': '📝',
    '03': '📝',
    '4': '📦',
    '04': '📦',
    '5': '✅',
    '05': '✅',
}

_REVIEW_CATEGORY_ICONS = {
    'attestation': '🛡️',
    'ecology': '🌿',
    'ventilation': '💨',
    'aspiration': '🏭',
}


def _match_rule(text: str, rules: tuple, default: str) -> str:
    lowered = (text or '').lower()
    for keys, icon in rules:
        if any(key in lowered for key in keys):
            return icon
    return default


@register.simple_tag
def service_emoji(icon_name: str) -> str:
    return SERVICE_ICONS.get(icon_name or '', '🛡️')


@register.simple_tag
def fact_icon(label: str, value: str = '') -> str:
    return _match_rule(f'{label} {value}', _FACT_RULES, '📌')


@register.simple_tag
def trust_icon(title: str, description: str = '') -> str:
    return _match_rule(f'{title} {description}', _TRUST_RULES, '✅')


@register.simple_tag
def step_icon(number) -> str:
    return _STEP_ICONS.get(str(number or '').strip(), '🔹')


@register.filter
def review_cat_icon(category_key: str) -> str:
    return _REVIEW_CATEGORY_ICONS.get(category_key or '', '⭐')


@register.filter
def phone_icon(label: str) -> str:
    lowered = (label or '').lower()
    if 'факс' in lowered:
        return '📠'
    if 'мобил' in lowered or 'а1' in lowered or 'мтс' in lowered:
        return '📱'
    return '☎️'
