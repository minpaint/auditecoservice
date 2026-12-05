from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import LeadRequestForm
from .media_data import (
    ACCREDITATION_CERTS,
    BSCA_BANNER,
    SERVICE_VIDEO_MAP,
    THANK_YOU_LETTERS,
    TRENDS_CONFERENCES,
    TRENDS_SERVICE_SLUGS,
    VIDEOS,
    get_service_certificates,
)
from .models import Service, StaticPageContent, Testimonial, Vacancy


def _save_lead_from_form(request, form: LeadRequestForm, source_page: str):
    """Save lead if honeypot is clean; return (saved_lead_or_none, honeypot_triggered)."""
    if form.cleaned_data.get('website'):
        return None, True
    lead = form.save(commit=False)
    lead.source_page = source_page[:200]
    lead.save()
    return lead, False


def home(request):
    service_groups = _build_service_catalog()

    quote_form = LeadRequestForm(
        prefix='home',
        initial={'request_type': 'consultation'},
    )
    if request.method == 'POST':
        quote_form = LeadRequestForm(request.POST, prefix='home')
        if quote_form.is_valid():
            _, is_spam = _save_lead_from_form(request, quote_form, request.path)
            if not is_spam:
                messages.success(
                    request,
                    'Заявка принята! Специалист «АудитЭкоСервис» свяжется с вами в рабочее время (Пн–Пт 08:00–17:00).',
                )
            return redirect(f"{reverse('core:home')}#quote-request")

    return render(
        request,
        'core/home.html',
        {
            'service_groups': service_groups,
            'pages_count': sum(g['count'] for g in service_groups),
            'featured_reviews': [item for item in THANK_YOU_LETTERS if item.get('featured')],
            'letters_total': len(THANK_YOU_LETTERS),
            'home_video': VIDEOS['home'],
            'home_certs': [ACCREDITATION_CERTS[0]],
            'bsca_banner': BSCA_BANNER,
            'quote_form': quote_form,
            'active_nav': 'home',
        },
    )


# Catalog grouping by the client's task (UX: users look for "what problem do I solve",
# not for our internal list of directions). Unlisted top-level services fall into "Другие".
SERVICE_GROUPS = [
    {
        'key': 'labor',
        'icon': '🛡️',
        'title': 'Охрана и условия труда',
        'lead': 'Аттестация рабочих мест, гигиеническая оценка и документы по охране труда — под ключ.',
        'slugs': ['attestatsiya-rabochikh-mest', 'kompleksnaya-gigienicheskaya-otsenka', 'okhrana-truda'],
    },
    {
        'key': 'lab',
        'icon': '🔬',
        'title': 'Лабораторные замеры',
        'lead': 'Аккредитованные протоколы измерений: рабочие места, источники выбросов, ввод объектов.',
        'slugs': [
            'akkreditovannaya-ispytatelnaya-laboratoriya',
            'proizvodstvennyj-analiticheskij-kontrol-vybrosov',
            'zamery-pri-vvode-stroitelnykh-obektov',
        ],
    },
    {
        'key': 'ecology',
        'icon': '🌿',
        'title': 'Экология',
        'lead': 'Природоохранная документация: выбросы, отходы, экопаспорт, ПЭК, ГОУ и СЗЗ.',
        'slugs': ['uslugi-po-ekologii'],
    },
    {
        'key': 'ventilation',
        'icon': '💨',
        'title': 'Вентиляция и аспирация',
        'lead': 'Аэродинамические испытания, паспортизация и наладка систем, в том числе на объектах АПК.',
        'slugs': ['ispytaniya-sistem-ventilyatsii-i-aspiratsii'],
    },
]


REGION_CITY_LABELS = {
    'brest': 'Брест',
    'gomel': 'Гомель',
    'mogilev': 'Могилёв',
    'vitebsk': 'Витебск',
    'grodno': 'Гродно',
}


def _build_service_catalog():
    """Return catalog groups with services, nested subservices and regional pages (2 queries)."""
    all_active = list(Service.objects.filter(is_active=True).order_by('order', 'id'))
    children = {}
    for s in all_active:
        children.setdefault(s.parent_id, []).append(s)

    top_level = {s.slug: s for s in children.get(None, [])}
    for s in top_level.values():
        direct = children.get(s.pk, [])
        s.catalog_subs = [c for c in direct if not c.is_regional]
        for sub in s.catalog_subs:
            sub.catalog_children = [g for g in children.get(sub.pk, []) if not g.is_regional]
        s.catalog_regions = [c for c in direct if c.is_regional]
        for r in s.catalog_regions:
            city_key = r.slug.rsplit('-', 1)[-1]
            r.region_label = REGION_CITY_LABELS.get(city_key) or r.display_title.replace('АРМ в ', '', 1)
        s.catalog_page_count = 1 + len(s.catalog_subs) + sum(len(x.catalog_children) for x in s.catalog_subs)

    groups, used = [], set()
    for spec in SERVICE_GROUPS:
        items = [top_level[slug] for slug in spec['slugs'] if slug in top_level]
        if not items:
            continue
        used.update(s.slug for s in items)
        groups.append({**spec, 'services': items, 'count': sum(s.catalog_page_count for s in items)})

    rest = [s for slug, s in top_level.items() if slug not in used]
    if rest:
        groups.append({
            'key': 'other', 'icon': '📋', 'title': 'Другие направления', 'lead': '',
            'services': rest, 'count': sum(s.catalog_page_count for s in rest),
        })
    return groups


def services_list(request):
    groups = _build_service_catalog()
    return render(
        request,
        'core/services_list.html',
        {
            'groups': groups,
            'directions_count': sum(len(g['services']) for g in groups),
            'pages_count': sum(g['count'] for g in groups),
            'active_nav': 'services',
        },
    )


def service_detail(request, slug: str):
    service = get_object_or_404(
        Service.objects.select_related('parent').prefetch_related('subservices', 'faqs'),
        slug=slug,
        is_active=True,
    )
    subservices = [s for s in service.subservices.all() if s.is_active and not s.is_regional]
    regional_services = [s for s in service.subservices.all() if s.is_active and s.is_regional]

    root_service = service
    while root_service.parent:
        root_service = root_service.parent

    sibling_services = (
        Service.objects.filter(is_active=True, parent=service.parent, is_regional=service.is_regional)
        .exclude(pk=service.pk)
        .order_by('order', 'id')
    )

    # Resolve popular / complementary services (from original site blocks, with curated fallback)
    related_cards = []
    if service.popular_services:
        slugs = [item['slug'] for item in service.popular_services if item.get('slug')]
        targets = {s.slug: s for s in Service.objects.filter(slug__in=slugs, is_active=True)}
        for item in service.popular_services:
            target = targets.get(item.get('slug'))
            if target:
                related_cards.append({
                    'title': item.get('title') or target.display_title,
                    'price_label': item.get('price_label', ''),
                    'summary': target.summary,
                    'url': target.get_absolute_url(),
                    'icon_name': target.icon_name,
                })
    else:
        fallback_qs = (
            Service.objects.filter(is_active=True, parent__isnull=True)
            .exclude(pk=root_service.pk)
            .order_by('order', 'id')[:3]
        )
        for target in fallback_qs:
            related_cards.append({
                'title': target.display_title,
                'price_label': '',
                'summary': target.summary,
                'url': target.get_absolute_url(),
                'icon_name': target.icon_name,
            })

    # Resolve regional links ("Мы работаем по всей Беларуси")
    resolved_regions = []
    if service.regional_links:
        reg_slugs = [item['slug'] for item in service.regional_links if item.get('slug')]
        reg_targets = {s.slug: s for s in Service.objects.filter(slug__in=reg_slugs, is_active=True)}
        for item in service.regional_links:
            target = reg_targets.get(item.get('slug'))
            if target:
                raw_title = (item.get('title') or '').strip()
                title = target.display_title if not raw_title or 'уточнить' in raw_title.lower() else raw_title
                resolved_regions.append({
                    'title': title,
                    'url': target.get_absolute_url(),
                    'is_current': target.pk == service.pk,
                })
    # Split content blocks: descriptive ones go first, pricing/clients after steps & results.
    main_blocks, tail_blocks = [], []
    for index, raw in enumerate(service.content_blocks or [], start=1):
        block = {**raw, 'anchor': f'block-{index}'}
        if block.get('kind') == 'clients':
            bullets = block.get('bullets') or []
            block['bullets_head'], block['bullets_rest'] = bullets[:12], bullets[12:]
        (tail_blocks if block.get('kind') in ('pricing', 'clients') else main_blocks).append(block)
    pricing_blocks = [b for b in tail_blocks if b.get('kind') == 'pricing']
    client_blocks = [b for b in tail_blocks if b.get('kind') == 'clients']
    pricing_anchor = pricing_blocks[0]['anchor'] if pricing_blocks else ''

    service_video = SERVICE_VIDEO_MAP.get(service.slug)
    service_certs = get_service_certificates(service.slug, root_service.slug)
    service_trends = TRENDS_CONFERENCES if service.slug in TRENDS_SERVICE_SLUGS else []

    # "На этой странице" — mirrors the order of sections in the template.
    toc = []
    if subservices:
        toc.append(('subservices', 'Услуги направления'))
    if service_certs:
        toc.append(('certificates', 'Аттестаты и лицензии'))
    if main_blocks:
        toc.extend((b['anchor'], b.get('toc_title') or b.get('title') or 'Описание') for b in main_blocks)
    elif not service.content_blocks:
        toc.append(('about', 'Описание услуги'))
    if service.process_steps:
        toc.append(('steps', 'Этапы работ'))
    if service.result_items:
        toc.append(('results', 'Что вы получите'))
    if service.trust_items:
        toc.append(('trust', 'Почему мы'))
    for b in pricing_blocks:
        toc.append((b['anchor'], 'Стоимость'))
    for b in client_blocks:
        toc.append((b['anchor'], 'Наши клиенты'))
    if service_video:
        toc.append(('video', 'Видео об услуге'))
    if service_trends:
        toc.append(('trends', 'Мы следим за трендами'))
    if resolved_regions or regional_services:
        toc.append(('regions', 'Работаем в регионах'))
    if service.scope_items and not main_blocks:
        toc.append(('scope', 'Состав работ'))
    if service.regulatory_acts:
        toc.append(('regulatory', 'Нормативная база'))
    if service.faqs.all():
        toc.append(('faq', 'Вопросы и ответы'))
    toc.append(('service-request', 'Заказать расчёт'))

    lead_form = LeadRequestForm(
        prefix='svc',
        initial={
            'request_type': 'consultation',
            'service': root_service,
        },
    )
    if request.method == 'POST':
        lead_form = LeadRequestForm(request.POST, prefix='svc')
        if lead_form.is_valid():
            _, is_spam = _save_lead_from_form(request, lead_form, request.path)
            if not is_spam:
                messages.success(
                    request,
                    f'Запрос по услуге «{service.display_title}» отправлен. Мы подготовим расчёт и перезвоним.',
                )
            return redirect(f'{service.get_absolute_url()}#service-request')

    return render(
        request,
        'core/service_detail.html',
        {
            'service': service,
            'subservices': subservices,
            'regional_services': regional_services,
            'resolved_regions': resolved_regions,
            'related_cards': related_cards,
            'sibling_services': sibling_services,
            'main_blocks': main_blocks,
            'tail_blocks': tail_blocks,
            'pricing_blocks': pricing_blocks,
            'client_blocks': client_blocks,
            'pricing_anchor': pricing_anchor,
            'service_video': service_video,
            'service_certs': service_certs,
            'service_trends': service_trends,
            'toc': toc,
            'lead_form': lead_form,
            'active_nav': 'services',
        },
    )


def laboratory(request):
    lab_service = Service.objects.filter(
        slug='akkreditovannaya-ispytatelnaya-laboratoriya', is_active=True
    ).first()
    construction_service = Service.objects.filter(
        slug='zamery-pri-vvode-stroitelnykh-obektov', is_active=True
    ).first()
    lab_group = next((g for g in _build_service_catalog() if g['key'] == 'lab'), None)
    return render(
        request,
        'core/laboratory.html',
        {
            'lab_service': lab_service,
            'construction_service': construction_service,
            'lab_services': lab_group['services'] if lab_group else [],
            'certs': ACCREDITATION_CERTS,
            'bsca_banner': BSCA_BANNER,
            'active_nav': 'laboratory',
        },
    )


def about(request):
    page_content = StaticPageContent.objects.filter(slug='about').first()
    return render(
        request,
        'core/about.html',
        {
            'page_content': page_content,
            'about_video': VIDEOS['about'],
            'certs': ACCREDITATION_CERTS,
            'bsca_banner': BSCA_BANNER,
            'trends': TRENDS_CONFERENCES,
            'active_nav': 'about',
        },
    )


REVIEW_GROUP_TITLES = {
    'attestation': 'Отзывы заказчиков об аттестации рабочих мест',
    'ecology': 'Отзывы о разработке природоохранной документации',
    'ventilation': 'Отзывы об испытаниях вентиляции и газоочистных установок',
    'aspiration': 'Отзывы об испытаниях систем аспирации воздуха',
}


def reviews(request):
    selected_category = request.GET.get('category', '').strip()
    valid_categories = dict(Testimonial.CATEGORY_CHOICES)
    if selected_category not in valid_categories:
        selected_category = ''

    review_groups = []
    for key, label in Testimonial.CATEGORY_CHOICES:
        items = [item for item in THANK_YOU_LETTERS if item['category'] == key]
        review_groups.append({
            'key': key,
            'label': label,
            'title': REVIEW_GROUP_TITLES.get(key, label),
            'items': items,
            'count': len(items),
        })

    visible_groups = (
        [g for g in review_groups if g['key'] == selected_category]
        if selected_category
        else review_groups
    )

    page_content = StaticPageContent.objects.filter(slug='reviews').first()
    return render(
        request,
        'core/reviews.html',
        {
            'review_groups': review_groups,
            'visible_groups': visible_groups,
            'letters_total': len(THANK_YOU_LETTERS),
            'selected_category': selected_category,
            'page_content': page_content,
            'active_nav': 'reviews',
        },
    )


def vacancies(request):
    positions = Vacancy.objects.filter(is_active=True)
    page_content = StaticPageContent.objects.filter(slug='vacancies').first()
    vacancy_form = LeadRequestForm(
        prefix='vac',
        initial={'request_type': 'vacancy'},
    )
    if request.method == 'POST':
        vacancy_form = LeadRequestForm(request.POST, prefix='vac')
        if vacancy_form.is_valid():
            _, is_spam = _save_lead_from_form(request, vacancy_form, request.path)
            if not is_spam:
                messages.success(
                    request,
                    'Отклик получен! Вы также можете продублировать резюме на auditekoservis@mail.ru.',
                )
            return redirect(f"{reverse('core:vacancies')}#vacancy-apply")

    return render(
        request,
        'core/vacancies.html',
        {
            'vacancies': positions,
            'page_content': page_content,
            'vacancy_form': vacancy_form,
            'active_nav': 'vacancies',
        },
    )


def contacts(request):
    contact_form = LeadRequestForm(
        prefix='cnt',
        initial={'request_type': 'consultation'},
    )
    if request.method == 'POST':
        contact_form = LeadRequestForm(request.POST, prefix='cnt')
        if contact_form.is_valid():
            _, is_spam = _save_lead_from_form(request, contact_form, request.path)
            if not is_spam:
                messages.success(
                    request,
                    'Спасибо! Ваше сообщение зарегистрировано. Наш специалист свяжется с вами в ближайшее рабочее время.',
                )
            return redirect(f"{reverse('core:contacts')}#contact-form")

    return render(
        request,
        'core/contacts.html',
        {
            'contact_form': contact_form,
            'active_nav': 'contacts',
        },
    )


def privacy(request):
    page_content = StaticPageContent.objects.filter(slug='privacy').first()
    return render(
        request,
        'core/privacy.html',
        {
            'page_content': page_content,
            'active_nav': '',
        },
    )


@require_POST
def submit_lead_ajax(request):
    """Progressive-enhancement endpoint for the global callback/quote modal."""
    prefix = 'modal' if 'modal-name' in request.POST else None
    form = LeadRequestForm(request.POST, prefix=prefix)
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    if form.is_valid():
        source_page = (request.POST.get('source_page') or request.META.get('HTTP_REFERER') or '/')
        _, is_spam = _save_lead_from_form(request, form, source_page)
        msg = 'Заявка успешно отправлена! Перезвоним в рабочее время (Пн–Пт 08:00–17:00).'
        if is_ajax:
            return JsonResponse({'ok': True, 'message': msg})
        if not is_spam:
            messages.success(request, msg)
        return redirect(request.META.get('HTTP_REFERER') or reverse('core:home'))

    if is_ajax:
        errors = {
            field: [str(err) for err in errs]
            for field, errs in form.errors.items()
        }
        return JsonResponse(
            {
                'ok': False,
                'message': 'Проверьте корректность заполнения полей.',
                'errors': errors,
            },
            status=400,
        )

    messages.error(request, 'Пожалуйста, проверьте корректность номера телефона и согласие на обработку данных.')
    return redirect(request.META.get('HTTP_REFERER') or reverse('core:contacts'))
