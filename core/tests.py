from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import LeadRequest, Service, ServiceFAQ, StaticPageContent, Testimonial, Vacancy
import re


class SitePagesAndFormsTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_site')

    def test_seed_created_expected_entities(self):
        self.assertGreaterEqual(Service.objects.filter(parent__isnull=True).count(), 8)
        self.assertEqual(Service.objects.filter(parent__slug='uslugi-po-ekologii').count(), 8)
        self.assertEqual(Service.objects.filter(is_regional=True).count(), 5)
        self.assertGreaterEqual(Service.objects.count(), 30)
        self.assertGreaterEqual(ServiceFAQ.objects.count(), 90)
        self.assertEqual(StaticPageContent.objects.count(), 4)
        self.assertGreaterEqual(Testimonial.objects.count(), 10)
        self.assertEqual(Vacancy.objects.filter(is_active=True).count(), 2)

    def test_main_pages_render_200_with_single_h1(self):
        urls = [
            reverse('core:home'),
            reverse('core:services_list'),
            reverse('core:laboratory'),
            reverse('core:about'),
            reverse('core:reviews'),
            reverse('core:vacancies'),
            reverse('core:contacts'),
            reverse('core:privacy'),
        ]
        for url in urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f'Failed URL: {url}')
            html = resp.content.decode('utf-8')
            self.assertEqual(len(re.findall(r'<h1\b', html)), 1, f'Expected single <h1> for {url}')
            meta_match = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', html)
            self.assertIsNotNone(meta_match, f'Missing meta description for {url}')
            self.assertTrue(meta_match.group(1).strip(), f'Empty meta description for {url}')
            footer_match = re.search(r'<footer class="site-footer">.*?</footer>', html, re.S)
            self.assertIsNotNone(footer_match)
            self.assertIsNone(re.search(r'<h[1-6]\b', footer_match.group(0)), f'Heading tag inside footer on {url}')

    def test_service_detail_and_subservices_render(self):
        for svc in Service.objects.filter(is_active=True):
            resp = self.client.get(svc.get_absolute_url())
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, svc.title)
            self.assertContains(resp, 'Часто заказывают вместе')
            self.assertNotContains(resp, "('number'")
            self.assertNotContains(resp, "('title'")

        brest_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'attestatsiya-brest'}))
        self.assertContains(brest_resp, 'Работаем по всей Беларуси')
        self.assertContains(brest_resp, 'Почему нам доверяют')

        eco_pass_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'ekologicheskij-pasport'}))
        self.assertContains(eco_pass_resp, 'бел. руб')
        self.assertContains(eco_pass_resp, 'Разделы экологического паспорта')
        self.assertContains(eco_pass_resp, 'Этапы работ')
        self.assertContains(eco_pass_resp, 'Что вы получите')

        vent_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'aerodinamicheskie-ispytaniya-ventilyatsii'}))
        self.assertContains(vent_resp, 'Этапы работ')

        pak_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'proizvodstvennyj-analiticheskij-kontrol-vybrosov'}))
        self.assertContains(pak_resp, 'Этапы работ')
        self.assertContains(pak_resp, 'Что вы получите')

        arm_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'attestatsiya-rabochikh-mest'}))
        self.assertContains(arm_resp, 'Коэффициент')
        self.assertContains(arm_resp, '0,82')
        self.assertContains(arm_resp, 'Лабораторные измерения факторов производственной среды с оформлением протоколов')

        gomel_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'attestatsiya-gomel'}))
        self.assertContains(gomel_resp, '0,82')

        grodno_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'attestatsiya-grodno'}))
        self.assertContains(grodno_resp, '0,82')

        lab_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'akkreditovannaya-ispytatelnaya-laboratoriya'}))
        self.assertContains(lab_resp, 'Обязательность и периодичность лабораторного контроля')
        self.assertContains(lab_resp, 'Направления лабораторного контроля и область аккредитации')
        self.assertContains(lab_resp, 'accordion-card')
        self.assertContains(lab_resp, 'accordion-subcard')
        self.assertContains(lab_resp, '<h3 class="accordion-card__title">')
        self.assertContains(lab_resp, '<h4 class="accordion-subcard__title">')
        self.assertContains(lab_resp, '<h3 class="faq-item__title">')
        self.assertContains(lab_resp, 'Электромагнитные и электростатические поля')
        self.assertContains(lab_resp, 'Неорганические газы и соединения (с ДИ)')
        self.assertContains(lab_resp, '2 раза в год (холодный и тёплый период)')
        self.assertContains(lab_resp, 'Замеры вредных факторов на рабочих местах: собственная лаборатория ООО «АудитЭкоСервис»')
        self.assertNotContains(lab_resp, 'АТТЕСТАЦИЯ РАБОЧИХ МЕСТ по условиям труда')

        korr_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'korrektirovka-inventarizatsii-i-pdv'}))
        self.assertEqual(korr_resp.status_code, 200)
        self.assertContains(korr_resp, 'цель и порядок проведения инвентаризации')

        about_resp = self.client.get(reverse('core:about'))
        self.assertContains(about_resp, 'Кто мы?')
        self.assertContains(about_resp, 'Почему именно мы?')
        self.assertContains(about_resp, 'img/certificates/attestat-bgca')
        self.assertContains(about_resp, 'data-video-id="pPf9C6-4jQs"')
        self.assertContains(about_resp, 'Мы постоянно следим за трендами')
        for idx in range(1, 6):
            self.assertContains(about_resp, f'img/trends/trend-{idx}')

        for slug in [
            'attestatsiya-rabochikh-mest',
            'attestatsiya-brest',
            'kompleksnaya-gigienicheskaya-otsenka',
            'zamery-pri-vvode-stroitelnykh-obektov',
        ]:
            t_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': slug}))
            self.assertContains(t_resp, 'Мы постоянно следим за трендами', msg_prefix=f'Slug {slug}')
            self.assertContains(t_resp, 'img/trends/trend-1', msg_prefix=f'Slug {slug}')
            self.assertContains(t_resp, 'img/trends/trend-5', msg_prefix=f'Slug {slug}')

        non_trend_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'vybrosy-v-atmosferu'}))
        self.assertNotContains(non_trend_resp, 'Мы постоянно следим за трендами')

        szz_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'razrabotka-proekta-szz'}))
        self.assertContains(szz_resp, 'постановлением Совмина № 847')

        eco_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'uslugi-po-ekologii'}))
        self.assertContains(eco_resp, 'Услуги по экологии в Минске и Беларуси')

        home_resp = self.client.get(reverse('core:home'))
        self.assertEqual(home_resp.headers.get('Referrer-Policy'), 'strict-origin-when-cross-origin')
        self.assertContains(home_resp, 'охрана труда, экология и испытания в Минске и Беларуси')
        self.assertContains(home_resp, 'data-video-id="yynqMLoPaPk"')
        self.assertContains(home_resp, 'img/certificates/attestat-bgca')
        self.assertContains(home_resp, 'img/reviews/gemotest')

        lab_page_resp = self.client.get(reverse('core:laboratory'))
        self.assertContains(lab_page_resp, 'img/certificates/attestat-bgca')
        self.assertContains(lab_page_resp, 'img/certificates/bsca-ilac-strip')

        rev_resp = self.client.get(reverse('core:reviews'))
        self.assertContains(rev_resp, 'Рубрикатор отзывов')
        self.assertContains(rev_resp, 'Отзывы заказчиков об аттестации рабочих мест')
        self.assertContains(rev_resp, 'Отзывы о разработке природоохранной документации')
        self.assertContains(rev_resp, 'Отзывы об испытаниях вентиляции и газоочистных установок')
        self.assertContains(rev_resp, 'Отзывы об испытаниях систем аспирации воздуха')
        self.assertContains(rev_resp, 'img/reviews/alfa')

        rev_eco = self.client.get(f"{reverse('core:reviews')}?category=ecology")
        self.assertContains(rev_eco, 'Отзывы о разработке природоохранной документации')
        self.assertContains(rev_eco, 'img/reviews/agroprodukt')
        self.assertNotContains(rev_eco, 'img/reviews/alfa')
        self.assertNotContains(rev_eco, 'Отзывы заказчиков об аттестации рабочих мест')

        self.assertContains(arm_resp, 'data-video-id="GHOl3qy4d_U"')
        self.assertContains(arm_resp, 'img/certificates/attestat-bgca')
        self.assertContains(arm_resp, 'img/certificates/svidetelstvo-arm')

        gou_resp = self.client.get(reverse('core:service_detail', kwargs={'slug': 'proverka-effektivnosti-gou'}))
        self.assertContains(gou_resp, 'data-video-id="3vMDtuxcXjU"')
        self.assertContains(gou_resp, 'img/certificates/attestat-bgca')

        vac_resp = self.client.get(reverse('core:vacancies'))
        self.assertContains(vac_resp, 'Менеджер по работе с клиентами')
        self.assertContains(vac_resp, 'CRM-системе')

    def test_legacy_joomla_urls_redirect_permanently(self):
        legacy_paths = [
            '/home.html',
            '/about.html',
            '/contact.html',
            '/bottom-contact.html',
            '/otzyvy-o-rabote-ooo-auditecoservice.html',
            '/vakansii.html',
            '/politika-konfidentsialnosti.html',
            '/services/uslugi-po-ekologii-v-minske-belarusi.html',
            '/services/attestatsiya-rabochikh-mest-po-usloviyam-truda-v-minske-belarusi.html',
            '/attestatsiya-rabochikh-mest-v-breste-i-brestskoj-oblasti.html',
            '/razrabotka-proekta-ndv-v-minske-belarusi.html',
            '/aerodinamicheskie-ispytaniya-sistem-ventilyatsii-v-minske-i-belarusi.html',
        ]
        for path in legacy_paths:
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 301, f'Expected 301 for {path}')

    def test_home_lead_form_submission_saves_lead(self):
        resp = self.client.post(
            reverse('core:home'),
            data={
                'home-request_type': 'consultation',
                'home-name': 'Иван Петров',
                'home-phone': '+375 (29) 123-45-67',
                'home-email': 'ivan@example.by',
                'home-company': 'ОАО «Тест»',
                'home-workplaces_count': '18',
                'home-message': 'Нужна АРМ в Минске',
                'home-consent_given': 'on',
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(LeadRequest.objects.count(), 1)
        lead = LeadRequest.objects.first()
        self.assertEqual(lead.name, 'Иван Петров')
        self.assertEqual(lead.workplaces_count, 18)

    def test_ajax_modal_lead_validation_and_success(self):
        bad_resp = self.client.post(
            reverse('core:submit_lead'),
            data={
                'modal-request_type': 'callback',
                'modal-name': 'А',
                'modal-phone': '12',
                'modal-consent_given': 'on',
            },
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(bad_resp.status_code, 400)
        self.assertFalse(bad_resp.json()['ok'])

        ok_resp = self.client.post(
            reverse('core:submit_lead'),
            data={
                'modal-request_type': 'callback',
                'modal-name': 'Мария Сидорова',
                'modal-phone': '+375 17 397-29-99',
                'modal-consent_given': 'on',
            },
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(ok_resp.status_code, 200)
        self.assertTrue(ok_resp.json()['ok'])
        self.assertEqual(LeadRequest.objects.filter(name='Мария Сидорова').count(), 1)

    def test_honeypot_blocks_spam_silently(self):
        resp = self.client.post(
            reverse('core:submit_lead'),
            data={
                'modal-request_type': 'callback',
                'modal-name': 'Spam Bot',
                'modal-phone': '+375 29 111-22-33',
                'modal-website': 'http://spam.example',
                'modal-consent_given': 'on',
            },
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(LeadRequest.objects.filter(name='Spam Bot').count(), 0)
