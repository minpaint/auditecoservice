from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('services/', views.services_list, name='services_list'),
    path('services/<slug:slug>/', views.service_detail, name='service_detail'),
    path('laboratory/', views.laboratory, name='laboratory'),
    path('about/', views.about, name='about'),
    path('reviews/', views.reviews, name='reviews'),
    path('vacancies/', views.vacancies, name='vacancies'),
    path('contacts/', views.contacts, name='contacts'),
    path('privacy/', views.privacy, name='privacy'),
    path('api/lead/', views.submit_lead_ajax, name='submit_lead'),

    # Legacy Joomla .html permanent redirects (301) for all discovered routes
    path('home.html', RedirectView.as_view(url='/', permanent=True)),
    path('about.html', RedirectView.as_view(url='/about/', permanent=True)),
    path('about-bottom.html', RedirectView.as_view(url='/about/', permanent=True)),
    path('contact.html', RedirectView.as_view(url='/contacts/', permanent=True)),
    path('bottom-contact.html', RedirectView.as_view(url='/contacts/', permanent=True)),
    path('otzyvy-o-rabote-ooo-auditecoservice.html', RedirectView.as_view(url='/reviews/', permanent=True)),
    path('otzyvy.html', RedirectView.as_view(url='/reviews/', permanent=True)),
    path('vakansii.html', RedirectView.as_view(url='/vacancies/', permanent=True)),
    path('politika-konfidentsialnosti.html', RedirectView.as_view(url='/privacy/', permanent=True)),

    # Main services & duplicate Joomla aliases
    path('services/uslugi-po-ekologii-v-minske-belarusi.html', RedirectView.as_view(url='/services/uslugi-po-ekologii/', permanent=True)),
    path('ecologiya-v-minske-i-belarusi.html', RedirectView.as_view(url='/services/uslugi-po-ekologii/', permanent=True)),
    path('services/attestatsiya-rabochikh-mest-po-usloviyam-truda-v-minske-belarusi.html', RedirectView.as_view(url='/services/attestatsiya-rabochikh-mest/', permanent=True)),
    path('arm-v-belarusi-i-minske.html', RedirectView.as_view(url='/services/attestatsiya-rabochikh-mest/', permanent=True)),
    path('services/kompleksnaya-gigienicheskaya-otsenka-uslovij-truda.html', RedirectView.as_view(url='/services/kompleksnaya-gigienicheskaya-otsenka/', permanent=True)),
    path('services/ispytaniya-sistem-ventilyatsii-i-aspiracii-v-minske-belarusi.html', RedirectView.as_view(url='/services/ispytaniya-sistem-ventilyatsii-i-aspiratsii/', permanent=True)),
    path('services/uslugi-po-ohrane-truda-v-minske-belarusi.html', RedirectView.as_view(url='/services/okhrana-truda/', permanent=True)),
    path('services/zamery-vrednyh-faktorov-na-rabochih-mestah-v-minske-belarusi.html', RedirectView.as_view(url='/services/akkreditovannaya-ispytatelnaya-laboratoriya/', permanent=True)),
    path('component/sppagebuilder/page/3.html', RedirectView.as_view(url='/services/akkreditovannaya-ispytatelnaya-laboratoriya/', permanent=True)),
    path('component/sppagebuilder/page/36.html', RedirectView.as_view(url='/services/korrektirovka-inventarizatsii-i-pdv/', permanent=True)),
    path('services/zamery-pri-vvode-stroitelnykh-obektov.html', RedirectView.as_view(url='/services/zamery-pri-vvode-stroitelnykh-obektov/', permanent=True)),
    path('proizvodstvennyj-analiticheskij-kontrol-vybrosov-v-minske-belarusi.html', RedirectView.as_view(url='/services/proizvodstvennyj-analiticheskij-kontrol-vybrosov/', permanent=True)),

    # Ecology subservices & legacy duplicates
    path('services/uslugi-po-ekologii-v-minske-belarusi/vybrosy-v-atmosferu.html', RedirectView.as_view(url='/services/vybrosy-v-atmosferu/', permanent=True)),
    path('services/uslugi-po-ekologii-v-minske-belarusi/otkhody-proizvodstva.html', RedirectView.as_view(url='/services/otkhody-proizvodstva/', permanent=True)),
    path('services/uslugi-po-ekologii-v-minske-belarusi/ekologicheskij-pasport.html', RedirectView.as_view(url='/services/ekologicheskij-pasport/', permanent=True)),
    path('razrabotka-ekologicheskogo-pasporta-v-minske-belarusi.html', RedirectView.as_view(url='/services/ekologicheskij-pasport/', permanent=True)),
    path('services/uslugi-po-ekologii-v-minske-belarusi/instruktsiya-po-pek.html', RedirectView.as_view(url='/services/instruktsiya-po-pek/', permanent=True)),
    path('razrabotka-instruktsii-po-pek-v-minske-belarusi.html', RedirectView.as_view(url='/services/instruktsiya-po-pek/', permanent=True)),
    path('services/uslugi-po-ekologii-v-minske-belarusi/proverka-effektivnosti-gou.html', RedirectView.as_view(url='/services/proverka-effektivnosti-gou/', permanent=True)),
    path('opredelenie-effektivnosti-gou-i-razrabotka-pasportov-v-minske-belarusi.html', RedirectView.as_view(url='/services/proverka-effektivnosti-gou/', permanent=True)),
    path('services/uslugi-po-ekologii-v-minske-belarusi/razrabotka-proekta-szz.html', RedirectView.as_view(url='/services/razrabotka-proekta-szz/', permanent=True)),
    path('razrabotka-proekta-szz-sanitarno-zaschitnoy-zony-v-minske-belarusi.html', RedirectView.as_view(url='/services/razrabotka-proekta-szz/', permanent=True)),
    path('services/uslugi-po-ekologii-v-minske-belarusi/zamery-na-granitse-szz.html', RedirectView.as_view(url='/services/zamery-na-granitse-szz/', permanent=True)),
    path('services/uslugi-po-ekologii-v-minske-belarusi/uchet-i-inventarizatsiya-rastitelnogo-mira.html', RedirectView.as_view(url='/services/uchet-i-inventarizatsiya-rastitelnogo-mira/', permanent=True)),
    path('inventarizatsiya-i-uchet-ob-ektov-rastitelnogo-mira-v-minske-belarusi.html', RedirectView.as_view(url='/services/uchet-i-inventarizatsiya-rastitelnogo-mira/', permanent=True)),

    # Ecology sub-subservices
    path('inventarizatsiya-vybrosov-v-minske-i-belarusi.html', RedirectView.as_view(url='/services/inventarizatsiya-vybrosov/', permanent=True)),
    path('razrabotka-proekta-ndv-v-minske-belarusi.html', RedirectView.as_view(url='/services/razrabotka-proekta-ndv/', permanent=True)),
    path('raschet-rasseivaniya-zagryaznyayushchikh-veshchestv-v-atmosfernyj-vozdukh-v-minske-belarusi.html', RedirectView.as_view(url='/services/raschet-rasseivaniya/', permanent=True)),
    path('razrabotka-instruktsii-po-obrashcheniyu-s-otkhodami-v-minske-belarusi.html', RedirectView.as_view(url='/services/instruktsiya-po-obrashcheniyu-s-otkhodami/', permanent=True)),
    path('inventarizatsiya-otkhodov-proizvodstva-v-minske-belarusi.html', RedirectView.as_view(url='/services/inventarizatsiya-otkhodov/', permanent=True)),
    path('razrabotka-normativov-obrazovaniya-otkhodov-v-minske-belarusi.html', RedirectView.as_view(url='/services/normativy-obrazovaniya-otkhodov/', permanent=True)),

    # Ventilation subservices
    path('aerodinamicheskie-ispytaniya-sistem-ventilyatsii-v-minske-i-belarusi.html', RedirectView.as_view(url='/services/aerodinamicheskie-ispytaniya-ventilyatsii/', permanent=True)),
    path(
        'naladka-i-ispytaniya-sistem-ventilyatsii-i-aspiratsii-na-ob-ektakh-apk-i-predpriyatij-po-khraneniyu-i-pererabotke-zerna-i-produktov-ego-pererabotki.html',
        RedirectView.as_view(url='/services/naladka-aspiratsii-apk/', permanent=True),
    ),

    # Regional ARM pages
    path('attestatsiya-rabochikh-mest-v-breste-i-brestskoj-oblasti.html', RedirectView.as_view(url='/services/attestatsiya-brest/', permanent=True)),
    path('attestatsiya-rabochikh-mest-v-gomele-i-gomelskoj-oblasti.html', RedirectView.as_view(url='/services/attestatsiya-gomel/', permanent=True)),
    path('attestatsiya-rabochikh-mest-v-mogileve-i-mogilevskoj-oblasti.html', RedirectView.as_view(url='/services/attestatsiya-mogilev/', permanent=True)),
    path('attestatsiya-rabochikh-mest-v-vitebske-i-vitebskoj-oblasti.html', RedirectView.as_view(url='/services/attestatsiya-vitebsk/', permanent=True)),
    path('attestatsiya-rabochikh-mest-v-grodno-i-grodnenskoj-oblasti.html', RedirectView.as_view(url='/services/attestatsiya-grodno/', permanent=True)),
]
