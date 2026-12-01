import re, struct, zipfile, os, collections
HC  = os.path.expanduser('~/Documentos/hc-ref/app/SystemUI.apk')       # ajuste
ICS = os.path.expanduser('~/Documentos/cm9-ref/SystemUI.apk')
def indice(p):
    z = zipfile.ZipFile(p); d = collections.defaultdict(dict)
    for n in z.namelist():
        m = re.match(r'res/(drawable[^/]*)/([^/]+?)(\.9)?\.png$', n)
        if m:
            w, h = struct.unpack('>II', z.read(n)[16:24])
            d[m.group(2)][m.group(1)] = f'{w}x{h}'
    return d
hc, ics = indice(HC), indice(ICS)
iguais = [n for n in hc if n in ics]
print('so no Honeycomb:', len([n for n in hc if n not in ics]))
print('so no ICS      :', len([n for n in ics if n not in hc]))
print('mesmo nome     :', len(iguais))
with open('comparacao.csv', 'w') as f:
    f.write('nome;honeycomb;ics\n')
    for n in sorted(set(hc) | set(ics)):
        f.write(f"{n};{' '.join(f'{k}={v}' for k,v in hc.get(n,{}).items())};{' '.join(f'{k}={v}' for k,v in ics.get(n,{}).items())}\n")
