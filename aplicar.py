
import re
import struct
import zipfile
import os
import shutil
import collections
from pathlib import Path

# Caminhos
HC_APK = os.path.expanduser(
    '~/Documentos/hc-ref/app/SystemUI.apk'
)
ICS_APK = os.path.expanduser(
    '~/Documentos/cm9-ref/SystemUI.apk'
)
HC_RES = os.path.expanduser(
    '~/Documentos/hc-ref/hc-systemui/res'
)

PREFIX = 'com_android_systemui_'
DEST = 'drawable-sw600dp-mdpi'

# Nome da pasta no APK -> nome da pasta extraída pelo Apktool
HC_ORDER = [
    ('drawable-xlarge-mdpi', 'drawable-xlarge-mdpi-v4'),
    ('drawable-mdpi', 'drawable-mdpi-v4'),
    ('drawable-nodpi', 'drawable-nodpi-v4')
]

ICS_OK = [
    'drawable-sw600dp-mdpi',
    'drawable-mdpi',
    'drawable-nodpi'
]

# PNGs Honeycomb -> nomes dos recursos internos do tema
MAP = {
    'ic_sysbar_back_default': 'ic_sysbar_back_default',
    'ic_sysbar_back_pressed': 'ic_sysbar_back_pressed',
    'ic_sysbar_home_default': 'ic_sysbar_home_default',
    'ic_sysbar_home_pressed': 'ic_sysbar_home_pressed',
    'ic_sysbar_recent_default': 'ic_sysbar_recent_default',
    'ic_sysbar_recent_pressed': 'ic_sysbar_recent_pressed',
    'ic_sysbar_menu_default': 'ic_sysbar_menu_big_default',
    'ic_sysbar_menu_pressed': 'ic_sysbar_menu_big_pressed'
}

# Recursos originais do CM9 que serão substituídos
REDIRECIONAMENTOS = [
    'ic_sysbar_back',
    'ic_sysbar_home',
    'ic_sysbar_recent',
    'ic_sysbar_menu_big'
]


def indice(apk):
    d = collections.defaultdict(dict)

    with zipfile.ZipFile(apk) as z:
        for n in z.namelist():
            m = re.match(
                r'res/(drawable[^/]*)/([^/]+?)(\.9)?\.png$',
                n
            )

            if m:
                w, h = struct.unpack(
                    '>II', z.read(n)[16:24]
                )

                d[m.group(2)][m.group(1)] = (
                    w, h, bool(m.group(3))
                )

    return d


# Criar índices dos APKs
hc = indice(HC_APK)
ics = indice(ICS_APK)

xml_path = 'res/xml/com_android_systemui.xml'
xml = Path(xml_path).read_text(encoding='utf-8')

os.makedirs(f'res/{DEST}', exist_ok=True)
os.makedirs('res/drawable', exist_ok=True)

ok = []
dif = []

# Importar os oito PNGs
for nome, alvo in MAP.items():

    if nome not in hc:
        print('Honeycomb não contém:', nome)
        continue

    # Descobrir o recurso-base correspondente no CM9
    base = (
        alvo.replace('_default', '')
            .replace('_pressed', '')
    )

    if base not in ics:
        print('Destino não encontrado no CM9:', base)
        continue

    var = hc[nome]

    # Encontrar a pasta original e a pasta extraída
    origem = next(
        (
            (apk_pasta, pasta_extraida)
            for apk_pasta, pasta_extraida in HC_ORDER
            if apk_pasta in var
        ),
        None
    )

    if not origem:
        print('Variante não encontrada:', nome)
        continue

    pasta_apk, pasta_extraida = origem

    w, h, nove = var[pasta_apk]

    # Dimensões disponíveis no CM9
    tam = {
        p: (x, y)
        for p, (x, y, n) in ics[base].items()
        if p in ICS_OK
    }

    nove_ics = any(
        n for p, (_, _, n) in ics[base].items()
        if p in ICS_OK
    )

    if (w, h) not in tam.values() or nove != nove_ics:
        dif.append(
            f'{nome} -> {base}: '
            f'HC {w}x{h} | CM9 {tam}'
        )
        print('Incompatível:', nome)
        continue

    ext = '.9.png' if nove else '.png'

    # Caminho do PNG extraído pelo Apktool
    src = os.path.join(
        HC_RES,
        pasta_extraida,
        nome + ext
    )

    if not os.path.exists(src):
        print('Arquivo não encontrado:', src)
        continue

    destino = (
        f'res/{DEST}/{PREFIX}{alvo}{ext}'
    )

    shutil.copy2(src, destino)

    ok.append(alvo)

    print('Copiado:', nome, '->', destino)


# Criar selectors somente quando os dois estados existem
selectors_criados = []

for nome in REDIRECIONAMENTOS:

    default = f'{nome}_default'
    pressed = f'{nome}_pressed'

    # Os PNGs do menu usam menu_big nos nomes de destino
    if default not in ok or pressed not in ok:
        print('Selector não criado (PNG ausente):', nome)
        continue

    selector = f'''<?xml version="1.0" encoding="utf-8"?>
<selector xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:state_pressed="true"
        android:drawable="@drawable/{PREFIX}{pressed}" />
    <item android:drawable="@drawable/{PREFIX}{default}" />
</selector>
'''

    caminho = (
        Path('res/drawable')
        / f'{PREFIX}{nome}.xml'
    )

    caminho.write_text(selector, encoding='utf-8')

    selectors_criados.append(nome)

    print('Selector criado:', nome)


# Adicionar somente redirecionamentos ausentes
novos = []

for nome in selectors_criados:

    entrada = f'name="drawable/{nome}"'

    if entrada not in xml:
        novos.append(nome)

if novos:

    linhas = ''.join(
        f'    <item name="drawable/{nome}">'
        f'@drawable/{PREFIX}{nome}</item>\n'
        for nome in novos
    )

    xml = xml.replace(
        '</resource-redirections>',
        linhas + '</resource-redirections>'
    )

    Path(xml_path).write_text(
        xml,
        encoding='utf-8'
    )


# Relatório
with open('relatorio.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(dif))


print('\n========== RESULTADO ==========')
print('PNGs copiados:', len(ok))
print('Selectors criados:', len(selectors_criados))
print('Novos redirecionamentos XML:', len(novos))
print('Incompatibilidades:', len(dif))
print('================================')
