from django.db import models
from django.urls import reverse


class Service(models.Model):
    """Service direction, subservice, or regional service page for ООО «АудитЭкоСервис»."""

    ICON_CHOICES = [
        ('shield-check', 'Охрана труда и АРМ'),
        ('microscope', 'Испытательная лаборатория'),
        ('wind', 'Вентиляция и аспирация'),
        ('leaf', 'Экология и ПЭК'),
        ('clipboard-check', 'Гигиеническая оценка'),
        ('building-check', 'Ввод объектов в эксплуатацию'),
        ('hardhat', 'Производственный контроль'),
    ]

    title = models.CharField('Название услуги (H1)', max_length=240)
    short_title = models.CharField('Краткое название', max_length=140, blank=True)
    seo_title = models.CharField('SEO Title (<title>)', max_length=260, blank=True)
    meta_description = models.TextField('SEO Meta Description', blank=True)
    slug = models.SlugField('URL-слаг', max_length=160, unique=True)
    eyebrow = models.CharField('Категория / надзаголовок', max_length=80, blank=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subservices',
        verbose_name='Родительское направление',
    )
    summary = models.TextField('Краткое описание для карточки')
    description = models.TextField('Вводное описание')
    body_html = models.TextField('Полный текст страницы (HTML)', blank=True)
    scope_items = models.JSONField('Состав работ (список)', default=list, blank=True)
    regulatory_acts = models.JSONField('Нормативная база (список)', default=list, blank=True)
    key_facts = models.JSONField('Ключевые параметры (список словарей label/value)', default=list, blank=True)
    trust_items = models.JSONField('Блок доверия (title/description)', default=list, blank=True)
    process_steps = models.JSONField('Этапы работы (number/title/description)', default=list, blank=True)
    result_items = models.JSONField('В результате вы получите (список)', default=list, blank=True)
    content_blocks = models.JSONField('Структурированные блоки контента', default=list, blank=True)
    popular_services = models.JSONField('Сопутствующие услуги (slug/title/price_label)', default=list, blank=True)
    regional_links = models.JSONField('Регионы работы (slug/title)', default=list, blank=True)
    image_static_path = models.CharField(
        'Путь к изображению в static/',
        max_length=200,
        blank=True,
        default='img/service-attestation.jpg',
    )
    icon_name = models.CharField('Иконка', max_length=40, choices=ICON_CHOICES, default='shield-check')
    featured_on_home = models.BooleanField('Показывать на главной', default=False)
    is_regional = models.BooleanField('Региональная страница', default=False)
    order = models.PositiveIntegerField('Порядок сортировки', default=0)
    is_active = models.BooleanField('Активна', default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'

    def __str__(self) -> str:
        return self.short_title or self.title

    def get_absolute_url(self) -> str:
        return reverse('core:service_detail', kwargs={'slug': self.slug})

    @property
    def display_title(self) -> str:
        return self.short_title or self.title


class ServiceFAQ(models.Model):
    """Frequently asked question linked to a specific service."""

    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='faqs',
        verbose_name='Услуга',
    )
    question = models.CharField('Вопрос', max_length=350)
    answer = models.TextField('Ответ')
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Частый вопрос по услуге'
        verbose_name_plural = 'Частые вопросы по услугам'

    def __str__(self) -> str:
        return self.question

    @property
    def parsed_blocks(self):
        """Return cohesive paragraphs and bullet lists from answer text."""
        import re
        blocks = []
        cur_bullets = []
        cur_para = []

        def flush_para():
            if cur_para:
                blocks.append({'type': 'p', 'text': ' '.join(cur_para)})
                cur_para.clear()

        def flush_bullets():
            if cur_bullets:
                blocks.append({'type': 'ul', 'items': list(cur_bullets)})
                cur_bullets.clear()

        for raw_line in (self.answer or '').splitlines():
            line = re.sub(r'\s+', ' ', raw_line).strip()
            if not line:
                flush_para()
                flush_bullets()
            elif line.startswith('•'):
                flush_para()
                item = line.lstrip('•').strip()
                if item:
                    cur_bullets.append(item)
            else:
                flush_bullets()
                cur_para.append(line)

        flush_para()
        flush_bullets()
        return blocks


class StaticPageContent(models.Model):
    """Full verbatim HTML content for static informational pages (about, privacy, etc.)."""

    slug = models.SlugField('Слаг страницы', max_length=80, unique=True)
    title = models.CharField('Заголовок', max_length=220)
    body_html = models.TextField('Полный текст (HTML)', blank=True)

    class Meta:
        verbose_name = 'Текстовая страница'
        verbose_name_plural = 'Текстовые страницы'

    def __str__(self) -> str:
        return self.title


class Testimonial(models.Model):
    """Client testimonial or thank-you letter summary."""

    CATEGORY_CHOICES = [
        ('attestation', 'Аттестация рабочих мест'),
        ('ecology', 'Природоохранная документация'),
        ('ventilation', 'Вентиляция и газоочистные установки'),
        ('aspiration', 'Системы аспирации'),
    ]

    client_name = models.CharField('Организация-заказчик', max_length=180)
    industry = models.CharField('Отрасль / сфера', max_length=140, blank=True)
    category = models.CharField('Категория услуг', max_length=32, choices=CATEGORY_CHOICES, default='attestation')
    quote = models.TextField('Текст отзыва / резюме благодарности')
    cooperation_period = models.CharField('Период сотрудничества', max_length=80, blank=True)
    featured_on_home = models.BooleanField('Показывать на главной', default=False)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Отзыв клиента'
        verbose_name_plural = 'Отзывы клиентов'

    def __str__(self) -> str:
        return self.client_name


class Vacancy(models.Model):
    """Open job position at ООО «АудитЭкоСервис»."""

    title = models.CharField('Должность', max_length=180)
    slug = models.SlugField('URL-слаг', max_length=140, unique=True)
    experience = models.CharField('Требуемый опыт', max_length=120)
    employment_type = models.CharField('Занятость', max_length=120, default='Полная занятость, график Пн–Пт 08:00–17:00')
    location = models.CharField('Город / командировки', max_length=140, default='г. Минск, ул. Карастояновой, д. 32 (возможны командировки по РБ)')
    summary = models.TextField('Краткое описание роли')
    requirements = models.JSONField('Требования (список)', default=list, blank=True)
    responsibilities = models.JSONField('Обязанности (список)', default=list, blank=True)
    benefits = models.JSONField('Условия работы (список)', default=list, blank=True)
    is_active = models.BooleanField('Актуальна', default=True)
    created_at = models.DateTimeField('Дата публикации', auto_now_add=True)

    class Meta:
        ordering = ['-created_at', 'id']
        verbose_name = 'Вакансия'
        verbose_name_plural = 'Вакансии'

    def __str__(self) -> str:
        return self.title


class LeadRequest(models.Model):
    """Client consultation, quote, callback, or job inquiry stored in Django DB."""

    REQUEST_TYPE_CHOICES = [
        ('consultation', 'Консультация / расчёт стоимости'),
        ('callback', 'Обратный звонок'),
        ('vacancy', 'Отклик на вакансию'),
    ]
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('in_progress', 'В работе'),
        ('completed', 'Обработана'),
    ]

    request_type = models.CharField('Тип заявки', max_length=24, choices=REQUEST_TYPE_CHOICES, default='consultation')
    name = models.CharField('Контактное лицо', max_length=120)
    phone = models.CharField('Телефон', max_length=40)
    email = models.EmailField('Email', blank=True)
    company = models.CharField('Организация', max_length=180, blank=True)
    service = models.ForeignKey(
        Service,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='leads',
        verbose_name='Интересующая услуга',
    )
    workplaces_count = models.PositiveIntegerField('Количество рабочих мест / точек', null=True, blank=True)
    message = models.TextField('Комментарий или задача', blank=True)
    consent_given = models.BooleanField('Согласие на обработку данных', default=True)
    source_page = models.CharField('Страница отправки', max_length=200, blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField('Создана', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Заявка клиента'
        verbose_name_plural = 'Заявки клиентов'

    def __str__(self) -> str:
        return f'{self.name} ({self.phone}) — {self.get_request_type_display()}'
