# scripts/generate_tilda_redirects.py
# Генерация точной карты 301-редиректов со старого сайта mirmotorov24.ru (Tilda) на новый Astro-сайт.
import json
import os
import re
import ssl
import urllib.request
from urllib.parse import urlparse
import openpyxl


STATIC_MAP = {
    '/katalog': '/catalog',
    '/contact': '/aboutus',
    '/warranty': '/service',
    '/news': '/promos',
    '/akcii-na-stels': '/promos',
    '/stelsbusiness': '/leasing',
    '/stelsmegacredit': '/credit',
    '/aodes-krasnoyarsk': '/catalog/kvadrocikly/kvadrocikly-aodes',
    '/krasnoyarsk-stels': '/catalog/kvadrocikly/kvadrocikly-stels',
    '/kvadrocikl': '/catalog/kvadrocikly',
    '/snegohod': '/catalog/snegohody',
    '/lodki': '/catalog/lodki',
    '/lodochnye-motory': '/catalog/lodochnye-motory',
    '/kvadrocikl-aodes': '/catalog/kvadrocikly/kvadrocikly-aodes',
    '/stels-kvadrocikli': '/catalog/kvadrocikly/kvadrocikly-stels',
    '/kvadrocikl-segway': '/catalog/kvadrocikly/kvadrocikly-segway',
    '/kvadrocikl-gladiator': '/catalog/kvadrocikly/kvadrocikly-gladiator',
    '/kvadricikly-baltmotoros': '/catalog/kvadrocikly',
    '/vezdehodi-tinger': '/catalog/kvadrocikly/vezdehody-tinger',
    '/snegohod-aodes': '/catalog/snegohody/snegohody-aodes',
    '/stels-snegohody': '/catalog/snegohody/snegohody-stels',
    '/lodki-gladiator': '/catalog/lodki/lodki-gladiator',
    '/lodki-strizh': '/catalog/lodki',
    '/lodochnyj-motor-gladiator': '/catalog/lodochnye-motory/lodochnye-motory-gladiator',
    '/lodochnye-motory-parsun': '/catalog/lodochnye-motory/lodochnye-motory-parsun',
    '/lodochnye-motory-golfstream': '/catalog/lodochnye-motory/lodochnye-motory-golfstream',
    '/lodochnye-motory-sea-pro': '/catalog/tehnika-lodochnye-motory-gladiator-lodochnye-motory-sea-pro',
    '/lodochnye-motory-ns-marine': '/catalog/tehnika-lodochnye-motory-tohatsumercuryns-marine',
    '/motobuksirovshchik-baltmotoros': '/catalog/tehnika-motobuksirovschiki',
    '/vodometnye-nasadki': '/catalog/tehnika-vodometnye-nasadki',
    '/parts/aodes': '/parts?brand=AODES',
    '/parts/stels': '/parts?brand=STELS',
    '/parts/zapchasti-na-kvadrocikl-stels': '/parts?brand=STELS',
    '/parts/zapchasti-na-snegohody-stels': '/parts?brand=STELS',
    '/parts/yamaha': '/parts?brand=YAMAHA',
    '/parts/zapchasti-yamaha': '/parts?brand=YAMAHA',
    '/parts/gladiator': '/parts?brand=GLADIATOR',
    '/parts/atv-gladiator': '/parts?brand=GLADIATOR',
    '/parts/parsun': '/parts?brand=PARSUN',
    '/parts/sea-pro': '/parts?brand=SEA-PRO',
    '/parts/baltmotors': '/parts?brand=BALTMOTORS',
    '/parts/brp': '/parts?brand=BRP',
    '/parts/jet': '/parts?brand=%D0%92%D0%9E%D0%94%D0%9E%D0%9C%D0%95%D0%A2%D0%AB',
    '/parts/trailer': '/accessories/pricepy/zapchasti-pricepov',
    # Аксессуары
    '/aksessuary': '/accessories',
    '/aksessuary-dlya-vodnoj-tekhniki': '/accessories/lodki-i-motory',
    '/aksessuary-dlya-vodnoj-tekhniki/rulevaya-sistema': '/accessories/lodki-i-motory/distancionnoe-upravlenie',
    '/aksessuary-dlya-vodnoj-tekhniki/lodochnye-vinty': '/accessories/lodki-i-motory/vinty',
    '/aksessuary-dlya-vodnoj-tekhniki/vodometnye-zapchasti': '/accessories/lodki-i-motory/dop-oborudovanie',
    '/aksessuary/diski-dlya-kvadrociklov': '/accessories/shiny-i-diski/diski',
    '/aksessuary/distantsionnoe-upravlenie': '/accessories/lodki-i-motory/distancionnoe-upravlenie',
    '/aksessuary/dopolnitelnoe-oborudovanie-dlya-kvadrotsiklov': '/accessories/kvadrocikly/dop-oborudovanie',
    '/aksessuary/dopolnitelnoe-oborudovanie-dlya-lodochnykh-motorov': '/accessories/lodki-i-motory/dop-oborudovanie',
    '/aksessuary/dopolnitelnoe-oborudovanie-dlya-lodok': '/accessories/lodki-i-motory/dop-oborudovanie',
    '/aksessuary/dopolnitelnoe-oborudovanie-dlya-motobuksirovschikov': '/accessories',
    '/aksessuary/dopolnitelnoe-oborudovanie-dlya-mototsiklov': '/accessories',
    '/aksessuary/dopolnitelnoe-oborudovanie-dlya-snegokhodov': '/accessories/snegohody/dop-oborudovanie',
    '/aksessuary/dopolnitelnoe-osveschenie': '/accessories/kvadrocikly/fary',
    '/aksessuary/ekspeditsionnye-yaschiki': '/accessories/kvadrocikly/kofry',
    '/aksessuary/elektrooborudovanie-dlya-mototekhniki': '/accessories/lodki-i-motory/elektrika-i-svet',
    '/aksessuary/gusenicy-dlya-snegohodov': '/accessories/snegohody/gusenicy',
    '/aksessuary/kanistry-dlya-topliva': '/accessories/kvadrocikly/kanistry',
    '/aksessuary/kanistry-i-baki': '/accessories/kvadrocikly/kanistry',
    '/aksessuary/kofry-dlya-kvadrociklov': '/accessories/kvadrocikly/kofry',
    '/aksessuary/kofry-dlya-snegohodov': '/accessories/snegohody/kofry',
    '/aksessuary/kofry-i-sumki': '/accessories/kvadrocikly/kofry',
    '/aksessuary/krepezh-dopolnitelnogo-oborudovaniya': '/accessories/kvadrocikly/krepezh',
    '/aksessuary/lebedki-i-dopolnitelnoe-oborudovanie': '/accessories/lebedki/lebedki-atv',
    '/aksessuary/lebedki-i-trosa': '/accessories/lebedki/trosy-i-aksessuary',
    '/aksessuary/masla-i-tekhnicheskie-zhidkosti': '/accessories/rashodniki/masla-i-himiya',
    '/aksessuary/nakladki-na-lyzhi': '/accessories/snegohody/lyzhi-i-rasshiriteli',
    '/aksessuary/podkaty-dlya-snegokhodov': '/accessories/snegohody/dop-oborudovanie',
    '/aksessuary/transportirovka': '/accessories/snegohody/dop-oborudovanie',
    '/aksessuary/podogrev-dvs': '/accessories/snegohody/podogrev-dvs',
    '/aksessuary/podogrev-ruchek': '/accessories/kvadrocikly/podogrev',
    '/aksessuary/podveska': '/accessories/kvadrocikly/dop-oborudovanie',
    '/aksessuary/pricepy': '/accessories/pricepy/zapchasti-pricepov',
    '/aksessuary/rasshiriteli-arok-dlya-kvadrotsiklov': '/accessories/kvadrocikly/rasshiriteli-arok',
    '/aksessuary/remni-variatora': '/accessories/rashodniki/remni-variatora',
    '/aksessuary/sani-volokushi': '/accessories/snegohody/sani-volokushi',
    '/aksessuary/shnorkelya': '/accessories/kvadrocikly/shnorkeli-i-vynos',
    '/aksessuary/vynos-radiatora-i-shnorkelya': '/accessories/kvadrocikly/shnorkeli-i-vynos',
    '/aksessuary/snegouborochnye-otvaly': '/accessories/kvadrocikly/otvaly',
    '/aksessuary/stekla-vetrovye': '/accessories/kvadrocikly/stekla',
    '/aksessuary/vetrovye-stekla': '/accessories/snegohody/stekla',
    '/aksessuary/toplivnaya-sistema-na-lodochnye-motory': '/accessories/lodki-i-motory/toplivnaya-sistema',
    '/aksessuary/trantsy-na-lodki': '/accessories/lodki-i-motory/trancy-i-yakornoe',
    '/aksessuary/vinti_yamaha_original': '/accessories/lodki-i-motory/vinty',
    '/aksessuary/vinty-grebnye-dlya-lodochnykh-motorov': '/accessories/lodki-i-motory/vinty',
    '/aksessuary/zaschita-dnischa-i-bampera': '/accessories/kvadrocikly/zashchita',
    '/aksessuary/zaschita-ruk': '/accessories/kvadrocikly/zashchita',
    '/aksessuary/akkumulyatory': '/accessories/rashodniki/akkumulyatory',
    '/aksessuary/bampera-i-zashchita-dlya-kvadrociklov': '/accessories/kvadrocikly/zashchita',
    '/aksessuary/chekhly-i-tenty': '/accessories/kvadrocikly/chehly',
    '/aksessuary/dopolnitelnoe': '/accessories/kvadrocikly/dop-oborudovanie',
    '/aksessuary/shiny-na-kvadrocikly': '/accessories/shiny-i-diski/shiny',
    # Экипировка
    '/odezhda-i-ehkipirovka/dorozhnaya-motoehkipirovka': '/accessories/ekipirovka/odezhda',
    '/odezhda-i-ehkipirovka/dzhersi-i-shtany': '/accessories/ekipirovka/odezhda',
    '/odezhda-i-ehkipirovka/odezhda-dlya-kvadrocikla': '/accessories/ekipirovka/odezhda',
    '/odezhda-i-ehkipirovka/ohota-iribalka': '/accessories/ekipirovka/odezhda',
    '/odezhda-i-ehkipirovka/snegohodnye-kombinezony': '/accessories/ekipirovka/odezhda',
    '/odezhda-i-ehkipirovka/snegohodnye-kurtki-i-shtany': '/accessories/ekipirovka/odezhda',
    '/odezhda-i-ehkipirovka/maski-balaklavy-podshlemniki': '/accessories/ekipirovka/ochki-i-maski',
    '/odezhda-i-ehkipirovka/ochki': '/accessories/ekipirovka/ochki-i-maski',
    '/odezhda-i-ehkipirovka/motocikletnye-botinki': '/accessories/ekipirovka/aksessuary-i-obuv',
    '/odezhda-i-ehkipirovka/snegohodnye-botinki': '/accessories/ekipirovka/aksessuary-i-obuv',
    '/odezhda-i-ehkipirovka/perchatki-i-rukavicy': '/accessories/ekipirovka/zashchita-i-perchatki',
    '/odezhda-i-ehkipirovka/zashchita-tela': '/accessories/ekipirovka/zashchita-i-perchatki',
    '/odezhda-i-ehkipirovka/shlem': '/accessories/ekipirovka/shlemy',
    '/page63402571.html': '/',
    '/privacypolitic': '/policy',
    '/Сертификат официального дилера снегоходов и квадроциклов AODES в Красноярске': '/',
}

MODEL_OVERRIDES = {
    '/kvadrocikl-aodes/1000': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-1000l',
    '/kvadrocikl-aodes/1000-mud-pro': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-1000l-mud-pro',
    '/kvadrocikl-aodes/1000pro': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-1000l-pro',
    '/kvadrocikl-aodes/300l': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-300l',
    '/kvadrocikl-aodes/525l': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-525l',
    '/kvadrocikl-aodes/525lpro': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-525l-pro',
    '/kvadrocikl-aodes/625l': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-625l',
    '/kvadrocikl-aodes/625lmudpro': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-625l-mud-pro',
    '/kvadrocikl-aodes/625lpro': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-625l-pro',
    '/kvadrocikl-aodes/650': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-650l',
    '/kvadrocikl-aodes/650basic': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-650l',
    '/kvadrocikl-aodes/650-mud-pro': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-650l',
    '/kvadrocikl-aodes/650pro': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-650l-pro',
    '/kvadrocikl-aodes/800': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-800l-mud-pro',
    '/kvadrocikl-aodes/800pro': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-800l-mud-pro',
    '/kvadrocikl-aodes/800-mud-pro': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-800l-mud-pro',
    '/kvadrocikl-aodes/dessertcross-1000': '/catalog/kvadrocikly/motovezdehody-aodes/desertcross-1000',
    '/kvadrocikl-aodes/dessertcross-1000-3-hvac': '/catalog/kvadrocikly/motovezdehody-aodes/desertcross-1000-3HVAC',
    '/kvadrocikl-aodes/dessertcross-1000-6-hvac': '/catalog/kvadrocikly/motovezdehody-aodes/desertcross-1000-6hvac',
    '/kvadrocikl-aodes/sportcross-1000': '/catalog/kvadrocikly/motovezdehody-aodes',
    '/kvadrocikl-aodes/utv170-10': '/catalog/kvadrocikly/kvadrocikly-aodes',
    '/kvadrocikl-aodes/utv170-10-golf': '/catalog/kvadrocikly/kvadrocikly-aodes',
    '/kvadrocikl-aodes/utv300-10-golf': '/catalog/kvadrocikly/kvadrocikly-aodes/pathcross-300l',
    '/kvadrocikl-aodes/workcross-1000': '/catalog/kvadrocikly/motovezdehody-aodes/workcross-1000-3HVAC',
    '/kvadrocikl-aodes/workcross-1000-6-hvac': '/catalog/kvadrocikly/motovezdehody-aodes/workcross-1000-6HVAC',
    '/kvadrocikl-segway/fugleman-ut10': '/catalog/kvadrocikly/motovezdehody-segway/fugleman-ut10-x',
    '/kvadrocikl-segway/fugleman-ut10-crew-prem': '/catalog/kvadrocikly/motovezdehody-segway/fugleman-ut10-crew-premium',
    '/kvadrocikl-segway/fugleman-ut10-crew-std': '/catalog/kvadrocikly/motovezdehody-segway/fugleman-ut10-crew-standart',
    '/kvadrocikl-segway/snarler-at10': '/catalog/kvadrocikly/kvadrocikly-segway/snarler-at10-lx',
    '/kvadrocikl-segway/snarler-at10-w': '/catalog/kvadrocikly/kvadrocikly-segway/snarler-at10-lxw',
    '/kvadrocikl-segway/snarler-at10-w-mud': '/catalog/kvadrocikly/kvadrocikly-segway/snarler-at10-lxw-mud',
    '/kvadrocikl-segway/snarler-at5-le': '/catalog/kvadrocikly/kvadrocikly-segway/snarler-at5-le',
    '/kvadrocikl-segway/snarler-at5-lx': '/catalog/kvadrocikly/kvadrocikly-segway/snarler-at5-le',
    '/kvadrocikl-segway/snarler-at5sx': '/catalog/kvadrocikly/kvadrocikly-segway/snarler-at5-le',
    '/kvadrocikl-segway/snarler-at6-lx': '/catalog/kvadrocikly/kvadrocikly-segway/snarler-at6-le',
    '/kvadrocikl-segway/snarler-at6-se': '/catalog/kvadrocikly/kvadrocikly-segway/snarler-at6-le',
    '/kvadrocikl-segway/snarler-at6-sx': '/catalog/kvadrocikly/kvadrocikly-segway/snarler-at6-le',
    '/kvadrocikl-segway/snarler-at6l': '/catalog/kvadrocikly/kvadrocikly-segway/snarler-at6-le',
    '/kvadrocikl-segway/villain-sx10': '/catalog/kvadrocikly/motovezdehody-segway/villain-sx10-wide',
    '/kvadrocikl-segway/villain-sx20-t': '/catalog/kvadrocikly/motovezdehody-segway/villain-sx20-t',
    '/stels-snegohody/snegohod-stels-ataman-600': '/catalog/snegohody/snegohody-stels/ataman-600',
    '/stels-snegohody/snegohod-stels-ataman-800': '/catalog/snegohody/snegohody-stels/ataman-800',
    '/stels-snegohody/snegohod-stels-kapitan-150': '/catalog/snegohody/snegohody-stels/capitan-s200l',
    '/stels-snegohody/snegohod-stels-kapitan-150l': '/catalog/snegohody/snegohody-stels/capitan-s200l',
    '/stels-snegohody/snegohod-stels-kapitan-200l': '/catalog/snegohody/snegohody-stels/capitan-s200l',
    '/stels-snegohody/snegohod-stels-moroz-600': '/catalog/snegohody/snegohody-stels/moroz-600l',
    '/stels-snegohody/snegohod-stels-moroz-600-cvtech': '/catalog/snegohody/snegohody-stels/moroz-600l',
    '/stels-snegohody/snegohod-stels-stavr-ms600': '/catalog/snegohody/snegohody-stels/stavr-600-lux',
    '/stels-snegohody/snegohod-stels-stavr-ms600-swt': '/catalog/snegohody/snegohody-stels/stave-600-swt',
    '/stels-snegohody/snegohod-stels-viking-2-0-800': '/catalog/snegohody/snegohody-stels/viking-800-lux',
    '/stels-snegohody/snegohod-stels-viking-800-2-0-cvtech': '/catalog/snegohody/snegohody-stels/viking-800-lux',
    '/stels-snegohody/snegohod-stels-viking-st-2-0-600': '/catalog/snegohody/snegohody-stels/viking-600-lux',
    '/stels-snegohody/snegohod-stels-vityaz-600': '/catalog/snegohody/snegohody-stels/vityaz-800',
    '/stels-snegohody/snegohod-stels-vityaz-800': '/catalog/snegohody/snegohody-stels/vityaz-800',
    '/stels-kvadrocikli/stels-atv-guepard-1000-ex-2': '/catalog/kvadrocikly/kvadrocikly-stels/stels-1000G-pe-lx-expedition',
    '/stels-kvadrocikli/stels-atv-guepard-1000-ff-cargo-2': '/catalog/kvadrocikly/kvadrocikly-stels/stels-1000G-pe-lx-expedition',
    '/stels-kvadrocikli/stels-atv-guepard-1000-te-2': '/catalog/kvadrocikly/kvadrocikly-stels/stels-1000G-pe-lx-expedition',
    '/stels-kvadrocikli/kvadrocikl-stels-atv-guepard-650-trophy': '/catalog/kvadrocikly/kvadrocikly-stels/stels-650G-te',
    '/stels-kvadrocikli/kvadrocikl-stels-guepard-650-st': '/catalog/kvadrocikly/kvadrocikly-stels/stels-650G-te',
    '/stels-kvadrocikli/kvadrocikl-stels-guepard-atv-650-trophy-eps': '/catalog/kvadrocikly/kvadrocikly-stels/stels-650G-te',
    '/stels-kvadrocikli/stels-atv-guepard-650-trophy-cv-tech': '/catalog/kvadrocikly/kvadrocikly-stels/stels-650G-te',
    '/stels-kvadrocikli/stels-guepard-atv-650-trophy-eps-cv-tech': '/catalog/kvadrocikly/kvadrocikly-stels/stels-650G-te',
    '/stels-kvadrocikli/kvadrocikl-stels-atv-guepard-800-trophy': '/catalog/kvadrocikly/kvadrocikly-stels/stels-800G-te-k01',
    '/stels-kvadrocikli/kvadrocikl-stels-guepard-atv-800-trophy-eps': '/catalog/kvadrocikly/kvadrocikly-stels/stels-800G-pe-k01-expedition',
    '/stels-kvadrocikli/stels-atv-guepard-800-trophy-cv-tech': '/catalog/kvadrocikly/kvadrocikly-stels/stels-800G-te-k02',
    '/stels-kvadrocikli/stels-guepard-atv-800-trophy-eps-cv-tech': '/catalog/kvadrocikly/kvadrocikly-stels/stels-800G-pe-k02-expedition',
    '/stels-kvadrocikli/kvadrocikl-stels-atv-guepard-850-trophy-pro-eps': '/catalog/kvadrocikly/kvadrocikly-stels/stels-850G-pe-k01',
    '/stels-kvadrocikli/stels-atv-guepard-850-trophy-pro-eps-cv-tech': '/catalog/kvadrocikly/kvadrocikly-stels/stels-850G-pe-k01',
    '/golfstream/f40fwsefi': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-f40fes-t-efi',
    '/lodochnye-motory-golfstream/lodochnyj-motor-golfstream-t60abmld': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-t60abml-d',
    '/lodochnye-motory-golfstream/lodochnyj-motor-golfstream-t60afwlt': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-t60afwl-t',
    '/lodochnye-motory-golfstream/lodochnyj-motor-golfstream-t90felt': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-t90fel-t',
    '/lodochnye-motory-golfstream/t4nbms': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-t4nbms',
    '/lodochnye-motory-golfstream/t58bms': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-t5-8bms',
    '/lodochnye-motory-golfstream/t26cbms': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-t2-6cbms',
    '/lodochnye-motory-golfstream/lodochnyj-motor-golfstream-t9-9bms': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-t9-9bms',
    '/lodochnye-motory-golfstream/lodochnyj-motor-golfstream-t9-8bms': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-t9-8bms',
    '/lodochnye-motory-golfstream/lodochnyj-motor-golfstream-f98bms': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-f9-9abms-enduro',
    '/lodochnye-motory-golfstream/lodochnyj-motor-golfstream-f99bms': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-f9-9abms-enduro',
    '/lodochnye-motory-golfstream/lodochnyj-motor-golfstream-f40fwst': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-f40fes-t-efi',
    '/lodochnye-motory-golfstream/lodochnyj-motor-golfstream-t40jfws': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-t40fws',
    '/lodochnye-motory-golfstream/lodochnyj-motor-golfstream-t40jbms': '/catalog/lodochnye-motory/lodochnye-motory-golfstream/golfstream-t40bms',
    '/lodochnyj-motor-gladiator/lodochnii-motor-gladiator-g98fhs': '/catalog/lodochnye-motory/lodochnye-motory-gladiator/gladiator-g9-8fhs',
    '/lodochnyj-motor-gladiator/lodochnii-motor-gladiator-g99fhs': '/catalog/lodochnye-motory/lodochnye-motory-gladiator/gladiator-g9-9fhs',
    '/lodochnyj-motor-gladiator/lodochnii-motor-gladiator-g99pro-fhs': '/catalog/lodochnye-motory/lodochnye-motory-gladiator/gladiator-g9-9pro-fhs',
    '/odochnye-motory-parsun/t4nbms': '/catalog/lodochnye-motory/lodochnye-motory-parsun/parsun-t4nbms',
    '/odochnye-motory-parsun/t9-8bms': '/catalog/lodochnye-motory/lodochnye-motory-parsun/parsun-t9-8bms',
    '/odochnye-motory-parsun/t5bms': '/catalog/lodochnye-motory/lodochnye-motory-parsun/parsun-5bms',
}


def norm_slug(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    workspace_root = os.path.dirname(project_root)

    dist_dir = os.path.join(project_root, 'dist')
    astro_routes = set()
    for r, _, fs in os.walk(dist_dir):
        if 'index.html' in fs:
            rel = os.path.relpath(r, dist_dir).replace('\\', '/')
            astro_routes.add('/' if rel == '.' else '/' + rel)

    all_models = []
    for route in astro_routes:
        if route.startswith('/catalog/') and route.count('/') == 4:
            _, _, cat, brand, model = route.split('/')
            all_models.append((cat, brand, model, route))

    # Load parts & build normalized article -> slug (fallback code) map
    parts_path = os.path.join(project_root, 'src', 'data', 'catalog', 'parts_and_accessories.json')
    parts = json.load(open(parts_path, encoding='utf-8'))
    art_to_code = {}
    for p in parts:
        a = re.sub(r'[^a-z0-9]', '', (p.get('article') or '').lower())
        if len(a) >= 4:
            art_to_code[a] = p.get('slug') or p['code']

    # Fetch Tilda sitemaps
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    hdrs = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0.0.0 Safari/537.36'}

    def get_locs(u):
        txt = urllib.request.urlopen(urllib.request.Request(u, headers=hdrs), timeout=15, context=ctx).read().decode('utf-8', errors='replace')
        return re.findall(r'<loc>(.*?)</loc>', txt)

    sm_main = [(urlparse(u).path or '/').rstrip('/') or '/' for u in get_locs('https://mirmotorov24.ru/sitemap.xml')]
    sm_store = []
    for sp in get_locs('https://mirmotorov24.ru/sitemap-store.xml'):
        sm_store.extend([(urlparse(u).path or '/').rstrip('/') or '/' for u in get_locs(sp)])
    sm_feeds = []
    for fu in get_locs('https://mirmotorov24.ru/sitemap-feeds.xml'):
        sm_feeds.extend([(urlparse(u).path or '/').rstrip('/') or '/' for u in get_locs(fu)])

    # Read Metrika & Ssilki
    metrika = {}
    metrika_path = os.path.join(workspace_root, 'Страницы входа-2026-08-31-2026-11-30.xlsx')
    if os.path.exists(metrika_path):
        wb = openpyxl.load_workbook(metrika_path, data_only=True)
        for row in wb.active.iter_rows(values_only=True):
            u, v = row[0], row[1]
            if u and str(u).startswith('http'):
                p = (urlparse(str(u).strip()).path or '/').rstrip('/') or '/'
                metrika[p] = metrika.get(p, 0) + int(v or 0)

    ssilki = set()
    ssilki_path = os.path.join(workspace_root, 'Ссылки.xlsx')
    if os.path.exists(ssilki_path):
        wb2 = openpyxl.load_workbook(ssilki_path, data_only=True)
        for row in wb2.active.iter_rows(values_only=True):
            if row[1] and str(row[1]).startswith('http'):
                p = (urlparse(str(row[1]).strip()).path or '/').rstrip('/') or '/'
                ssilki.add(p)

    all_non_tp = sorted(set(
        [p for p in sm_main if '/tproduct/' not in p] +
        [p for p in metrika if '/tproduct/' not in p and '/tpost/' not in p and '/tilda/' not in p] +
        list(ssilki)
    ))

    def find_target(path):
        if path in astro_routes:
            return path, 'exact_same'
        if path in MODEL_OVERRIDES:
            return MODEL_OVERRIDES[path], 'manual_model'
        if path in STATIC_MAP:
            return STATIC_MAP[path], 'static_map'

        seg = [x for x in path.split('/') if x]
        if len(seg) == 2:
            pref, slug = seg
            ns = norm_slug(slug)
            brand_filters = {
                'kvadrocikl-gladiator': 'kvadrocikly-gladiator',
                'vezdehodi-tinger': 'vezdehody-tinger',
                'snegohod-aodes': 'snegohody-aodes',
                'lodochnyj-motor-gladiator': 'lodochnye-motory-gladiator',
                'lodochnye-motory-golfstream': 'lodochnye-motory-golfstream',
                'lodochnye-motory-parsun': 'lodochnye-motory-parsun',
            }
            if pref in brand_filters:
                bf = brand_filters[pref]
                for cat, br, md, route in all_models:
                    if br == bf:
                        n_md = norm_slug(md)
                        if n_md == ns or ns.endswith(n_md) or n_md.endswith(ns):
                            return route, 'auto_model'
                for cat, br, md, route in all_models:
                    if br == bf:
                        return f'/catalog/{cat}/{br}', 'brand_fallback'

            cat_fallbacks = {
                'strizh': '/catalog/lodki',
                'lodki-sibriver': '/catalog/lodki',
                'kvadricikly-baltmotoros': '/catalog/kvadrocikly',
                'motobuksirovshchik-baltmotoros': '/catalog/tehnika-motobuksirovschiki',
                'stels-kvadrocikli': '/catalog/kvadrocikly/kvadrocikly-stels',
                'stels-snegohody': '/catalog/snegohody/snegohody-stels',
                'lodochnye-motory-sea-pro': '/catalog/tehnika-lodochnye-motory-gladiator-lodochnye-motory-sea-pro',
                'lodochnye-motory-ns-marine': '/catalog/tehnika-lodochnye-motory-tohatsumercuryns-marine',
                'lodochnye-motory-gladiator': '/catalog/lodochnye-motory/lodochnye-motory-gladiator',
            }
            if pref in cat_fallbacks:
                return cat_fallbacks[pref], 'brand_fallback'

        return None, 'UNMAPPED'

    # 1. Exact non-tproduct mappings
    exact_redirects = {}
    cyrillic_redirects = {}
    report_rows = []
    for p in all_non_tp:
        tgt, kind = find_target(p)
        if not tgt or tgt.split('?')[0] not in astro_routes:
            raise RuntimeError(f'Invalid mapping: {p} -> {tgt}')
        if kind != 'exact_same':
            exact_redirects[p] = tgt
            if any(ord(ch) > 127 for ch in p):
                cyrillic_redirects[p] = tgt
        report_rows.append((metrika.get(p, 0), p, tgt, kind))

    # 2. Match /tproduct/ URLs (Metrika + store sitemap) by exact OEM article
    all_tp = sorted(set([p for p in sm_store if '/tproduct/' in p] + [p for p in metrika if '/tproduct/' in p]))
    tp_exact = {}
    for p in all_tp:
        slug = p.split('/tproduct/')[-1]
        rest = re.sub(r'^\d+-\d+-', '', slug)
        tokens = rest.split('-')
        for n in (3, 2, 1):
            cand = ''.join(tokens[:n])
            if cand in art_to_code:
                tp_exact[p] = f'/parts/{art_to_code[cand]}'
                break

    # 3. Prefix fallbacks for /tproduct/ & /tpost/
    prefix_fallbacks = dict(STATIC_MAP)
    prefix_fallbacks['/akcii-na-stels/tpost'] = '/promos'
    prefix_fallbacks['/news/tpost'] = '/promos'
    prefix_fallbacks['/paper/tpost'] = '/service'
    prefix_fallbacks['/tuning/tpost'] = '/service'
    prefix_fallbacks['/lodochnye-motory-gladiator'] = '/catalog/lodochnye-motory/lodochnye-motory-gladiator'
    prefix_fallbacks['/lodochnye-motory-golfstream'] = '/catalog/lodochnye-motory/lodochnye-motory-golfstream'
    prefix_fallbacks['/lodochnye-motory-sea-pro'] = '/catalog/tehnika-lodochnye-motory-gladiator-lodochnye-motory-sea-pro'
    prefix_fallbacks['/lodochnye-motory-parsun'] = '/catalog/lodochnye-motory/lodochnye-motory-parsun'
    prefix_fallbacks['/lodochnye-motory-ns-marine'] = '/catalog/tehnika-lodochnye-motory-tohatsumercuryns-marine'
    prefix_fallbacks['/motobuksirovshchik-baltmotoros'] = '/catalog/tehnika-motobuksirovschiki'
    prefix_fallbacks['/strizh'] = '/catalog/lodki'
    prefix_fallbacks['/stels-kvadrocikli'] = '/catalog/kvadrocikly/kvadrocikly-stels'
    prefix_fallbacks['/stels-snegohody'] = '/catalog/snegohody/snegohody-stels'
    prefix_fallbacks['/kvadrocikl-aodes'] = '/catalog/kvadrocikly/kvadrocikly-aodes'
    prefix_fallbacks['/odezhda-i-ehkipirovka'] = '/odezhda-i-ehkipirovka'
    prefix_fallbacks['/parts'] = '/parts'
    prefix_fallbacks['/tproduct'] = '/parts'

    # Save JSON map for tilda-redirect.php
    redirect_data = {
        'articles': art_to_code,
        'tp_exact': {**cyrillic_redirects, **tp_exact},
        'prefixes': prefix_fallbacks,
    }
    out_json = os.path.join(project_root, 'public', 'api', 'tilda-redirect-map.json')
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(redirect_data, f, ensure_ascii=False)

    # Generate Apache RewriteRule snippet (ready for Stage 6)
    htaccess_lines = [
        '# === 301-РЕДИРЕКТЫ СО СТАРОЙ ТИЛЬДЫ (mirmotorov24.ru) ===',
        '<IfModule mod_rewrite.c>',
        '  RewriteEngine On',
        '  # Служебные ссылки Тильды /tproduct/ и /tpost/ обрабатывает быстрый роутер (1900+ точных совпадений по артикулу)',
        '  RewriteRule ^(.*/)?tproduct(/.*)?$ /api/tilda-redirect.php [L,QSA]',
        '  RewriteRule ^(.*/)?tpost(/.*)?$ /api/tilda-redirect.php [L,QSA]',
        '  RewriteRule ^tilda/ / [R=301,L]',
    ]
    for src, dst in sorted(exact_redirects.items()):
        src_clean = src.lstrip('/')
        if any(ord(ch) > 127 for ch in src_clean):
            # Кириллические URL безопаснее обработать в tilda-redirect.php
            continue
        escaped = src_clean.replace('.', r'\.').replace('+', r'\+').replace('?', r'\?')
        htaccess_lines.append(f'  RewriteRule ^{escaped}/?$ {dst} [R=301,L,NE]')
    htaccess_lines.append('</IfModule>')

    out_ht = os.path.join(project_root, 'scripts', 'tilda-redirects.htaccess.txt')
    with open(out_ht, 'w', encoding='utf-8') as f:
        f.write('\n'.join(htaccess_lines) + '\n')

    print(f'Saved {out_json} ({os.path.getsize(out_json)//1024} KB)')
    print(f'Saved {out_ht} ({len(exact_redirects)} exact rules)')
    print(f'Exact tproduct matches: {len(tp_exact)} / {len(all_tp)}')

    # Return summary stats for artifact creation
    summary = {
        'non_tp_total': len(report_rows),
        'exact_redirects': len(exact_redirects),
        'tp_total': len(all_tp),
        'tp_exact': len(tp_exact),
        'report_rows': sorted(report_rows, key=lambda x: (-x[0], x[1])),
    }
    summary_path = os.path.join(project_root, 'scripts', 'tilda_redirect_summary.json')
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
