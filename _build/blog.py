"""Ratgeber (Blog) von sg-impact.de erzeugen, ohne die übrigen Seiten neu zu bauen.

Aufruf aus dem Projektordner:  python3 _build/blog.py
Quelle: ein JSON pro Beitrag in _build/ratgeber/<slug>.json (Felder siehe unten).
Erzeugt: ratgeber.html, ratgeber-<slug>.html, ergänzt sitemap.xml und llms.txt,
setzt den Menüpunkt „Ratgeber“ in alle bestehenden Seiten (nur einmal).

Beitrag-JSON:
  slug, titel (SEO-Titel, max ~60 Zeichen), h1, beschreibung (max ~155 Zeichen),
  datum (JJJJ-MM-TT), aktualisiert (optional), kurzantwort (2-3 Sätze, direkte Antwort),
  inhalt (HTML: h2/h3/p/ul/ol/table, keine h1), faq [[frage, antwort], ...],
  quellen [[name, url], ...] (optional), verwandt [slug, ...] (optional)
"""
import glob, json, os, re, sys, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

SRC = os.path.join(B.HERE, 'ratgeber')
MONATE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember']
AUTOR = {'@type': 'Person', 'name': 'Simeon Giesbrecht', 'url': B.BASE + '/#ueber-mich', 'jobTitle': 'Webdesigner für Handwerksbetriebe'}


def datum(d):
    j, m, t = d.split('-')
    return '%d. %s %s' % (int(t), MONATE[int(m) - 1], j)


def lade():
    posts = [json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(SRC, '*.json'))]
    return sorted(posts, key=lambda p: p['datum'], reverse=True)


def teaser(p, i):
    return ('<a class="card reveal" href="ratgeber-%s.html"%s><span class="tag">%s</span><h3>%s</h3><p>%s</p>'
            '<span class="more">Weiterlesen →</span></a>' % (p['slug'], B.delay(i, 0.06), datum(p['datum']),
                                                            H.escape(p['h1']), H.escape(p['beschreibung'])))


def beitrag(p, alle):
    by = {x['slug']: x for x in alle}
    faq = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in p.get('faq', []))
    quellen = ''
    if p.get('quellen'):
        quellen = '<div class="art-quellen"><h2>Quellen</h2><ul>' + ''.join(
            '<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (u, H.escape(n)) for n, u in p['quellen']) + '</ul></div>'
    verwandt = [by[s] for s in p.get('verwandt', []) if s in by and s != p['slug']]
    if not verwandt:
        verwandt = [x for x in alle if x['slug'] != p['slug']][:3]
    mehr = ('<section class="tint"><div class="container"><div class="section-head reveal"><h2>Weitere Beiträge</h2></div>'
            '<div class="grid-3">' + ''.join(teaser(x, i) for i, x in enumerate(verwandt[:3])) + '</div></div></section>') if verwandt else ''
    stand = p.get('aktualisiert') or p['datum']
    meta = 'Von Simeon Giesbrecht · %s' % datum(p['datum'])
    if stand != p['datum']:
        meta += ' · aktualisiert am %s' % datum(stand)
    body = (
        B.hero_page(H.escape(p['h1']), meta, [('Ratgeber', 'ratgeber.html'), (H.escape(p['h1']), 'ratgeber-%s.html' % p['slug'])]) +
        '<section><div class="container"><article class="article">'
        '<div class="art-kurz"><strong>Kurz gesagt</strong><p>%s</p></div>' % p['kurzantwort'] +
        p['inhalt'] +
        ('<div class="art-faq"><h2>Häufige Fragen</h2>' + faq + '</div>' if faq else '') +
        '<div class="art-autor"><img src="assets/img/simeon.jpg" alt="Simeon Giesbrecht" width="72" height="75" loading="lazy">'
        '<p><strong>Simeon Giesbrecht</strong>Ich baue Webseiten für Handwerksbetriebe, die gefunden werden und Anfragen bringen. '
        '<a href="index.html#ueber-mich">Mehr über mich</a></p></div>' + quellen +
        '</article></div></section>' + mehr +
        B.cta('Soll deine Webseite mehr Anfragen bringen?',
              'Im kostenlosen Erstgespräch schauen wir gemeinsam auf deine Seite und was sie besser machen kann.'))
    url = B.BASE + '/ratgeber-%s.html' % p['slug']
    ld = [{'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': p['h1'], 'description': p['beschreibung'],
           'datePublished': p['datum'], 'dateModified': stand, 'inLanguage': 'de', 'mainEntityOfPage': url,
           'author': AUTOR, 'publisher': {'@id': B.BASE + '/#business'}, 'image': B.BASE + '/assets/img/simeon.jpg'}]
    if p.get('faq'):
        ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': re.sub('<[^>]+>', '', q),
             'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a)}} for q, a in p['faq']]})
    return dict(file='ratgeber-%s.html' % p['slug'], active='ratgeber.html', title=p['titel'], desc=p['beschreibung'],
                body=body, ld=ld, crumbs=[('Ratgeber', 'ratgeber.html'), (p['h1'], 'ratgeber-%s.html' % p['slug'])])


def uebersicht(alle):
    karten = ''.join(teaser(p, i) for i, p in enumerate(alle)) or '<p>Die ersten Beiträge erscheinen in Kürze.</p>'
    body = (B.hero_page('Ratgeber: Webseiten, Anfragen und Sichtbarkeit für Handwerksbetriebe',
                        'Ehrliche Antworten auf die Fragen, die Handwerker zu ihrer Webseite am häufigsten stellen.',
                        [('Ratgeber', 'ratgeber.html')]) +
            B.section('<div class="grid-3">' + karten + '</div>', '') +
            B.cta('Deine Frage ist nicht dabei?', 'Schreib mir kurz, worum es geht. Ich antworte persönlich.'))
    ld = [{'@context': 'https://schema.org', '@type': 'Blog', 'name': 'SG-Impact Ratgeber', 'url': B.BASE + '/ratgeber.html',
           'author': AUTOR, 'blogPost': [{'@type': 'BlogPosting', 'headline': p['h1'],
                                          'url': B.BASE + '/ratgeber-%s.html' % p['slug'], 'datePublished': p['datum']} for p in alle]}]
    return dict(file='ratgeber.html', active='ratgeber.html', title='Ratgeber für Handwerker-Webseiten | SG-Impact',
                desc='Ratgeber von SG-Impact: Kosten, Relaunch, Google-Sichtbarkeit und KI-Suche, verständlich erklärt für Handwerksbetriebe.',
                body=body, ld=ld, crumbs=[('Ratgeber', 'ratgeber.html')])


def menue_einsetzen():
    for f in glob.glob(os.path.join(B.OUT, '*.html')):
        s = open(f, encoding='utf-8').read()
        neu = s
        if 'href="ratgeber.html"' not in s.split('</header>')[0]:
            neu = re.sub(r'(<nav class="nav-links"[^>]*>.*?)(<a href="faq\.html")', r'\1<a href="ratgeber.html">Ratgeber</a>\2',
                         neu, count=1, flags=re.S)
        if '<li><a href="ratgeber.html">Ratgeber</a></li>' not in neu:
            neu = neu.replace('<li><a href="faq.html">FAQ</a></li>',
                              '<li><a href="ratgeber.html">Ratgeber</a></li><li><a href="faq.html">FAQ</a></li>', 1)
        if neu != s:
            open(f, 'w', encoding='utf-8').write(neu)


def sitemap(alle):
    p = os.path.join(B.OUT, 'sitemap.xml')
    s = open(p, encoding='utf-8').read()
    eintraege = [('ratgeber.html', alle[0]['datum'] if alle else B.TODAY, '0.8')] + [
        ('ratgeber-%s.html' % x['slug'], x.get('aktualisiert') or x['datum'], '0.7') for x in alle]
    for f, d, prio in eintraege:
        loc = B.BASE + '/' + f
        zeile = '  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>' % (loc, d, prio)
        if '<loc>%s</loc>' % loc in s:
            s = re.sub(r'  <url><loc>%s</loc>.*?</url>' % re.escape(loc), zeile, s)
        else:
            s = s.replace('</urlset>', zeile + '\n</urlset>')
    open(p, 'w', encoding='utf-8').write(s)


def llms(alle):
    p = os.path.join(B.OUT, 'llms.txt')
    s = open(p, encoding='utf-8').read()
    block = '## Ratgeber\n\n' + ''.join('- [%s](%s/ratgeber-%s.html): %s\n' % (x['h1'], B.BASE, x['slug'], x['beschreibung'])
                                        for x in alle)
    s = re.sub(r'\n*## Ratgeber\n\n(?:- .*\n)*', '\n', s).rstrip() + '\n\n' + block
    open(p, 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    alle = lade()
    for p in alle:
        print('geschrieben:', B.layout(beitrag(p, alle)))
    print('geschrieben:', B.layout(uebersicht(alle)))
    menue_einsetzen()
    sitemap(alle)
    llms(alle)
    print('Menü, sitemap.xml und llms.txt aktualisiert')
