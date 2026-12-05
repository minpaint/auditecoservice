from django.db.models import Prefetch
from .forms import LeadRequestForm
from .models import Service


COMPANY_INFO = {
    'brand_name': 'АудитЭкоСервис',
    'legal_name': 'ООО «АудитЭкоСервис»',
    'unp': '191780416',
    'registration_note': 'Зарегистрировано Мингорисполкомом 19.03.2013',
    'accreditation_number': 'BY/112 1.1735',
    'accreditation_date': '13.09.2013',
    'accreditation_valid_until': '13.09.2028',
    'accreditation_standard': 'ГОСТ ISO/IEC 17025-2019 (ISO/IEC 17025:2017, IDT)',
    'bsca_url': 'https://bsca.by/ru/registry/view?id=5671',
    'address_full': 'Республика Беларусь, 220068, г. Минск, ул. Л. Карастояновой, д. 32, офис 403',
    'address_short': 'г. Минск, ул. Карастояновой, д. 32, офис 403',
    'working_hours': 'Пн–Пт: 08:00 — 17:00; Сб, Вс: выходной',
    'email': 'auditekoservis@mail.ru',
    'phones': [
        {'display': '+375 (17) 397-29-99', 'href': 'tel:+375173972999', 'label': 'Городской (основной)'},
        {'display': '+375 (17) 397-29-38', 'href': 'tel:+375173972938', 'label': 'Городской / факс'},
        {'display': '+375 (29) 163-43-66', 'href': 'tel:+375291634366', 'label': 'Мобильный (А1)'},
        {'display': '+375 (29) 233-43-66', 'href': 'tel:+375292334366', 'label': 'Мобильный'},
    ],
    'primary_phone': {'display': '+375 (29) 163-43-66', 'href': 'tel:+375291634366'},
    'landline_phone': {'display': '+375 (17) 397-29-99', 'href': 'tel:+375173972999'},
}


def site_context(request):
    """Provide global mega-menu categories, subservices, company contacts, and modal form."""
    active_children = Service.objects.filter(is_active=True).order_by('order', 'id')
    top_services = list(
        Service.objects.filter(is_active=True, parent__isnull=True)
        .prefetch_related(Prefetch('subservices', queryset=active_children))
        .order_by('order', 'id')
    )

    return {
        'company': COMPANY_INFO,
        'nav_services': top_services,
        'modal_lead_form': LeadRequestForm(
            prefix='modal',
            initial={'request_type': 'callback'},
        ),
    }
