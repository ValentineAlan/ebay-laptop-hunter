"""Server-rendered buying pages. Reads cached evidence; never schedules research."""
import hashlib
import html
import json
import math
import re
import statistics
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

ORIGIN = 'https://laptoplander.com'
GUIDE_PATH = '/used-laptop-buying-guide'
CATEGORIES = {
    '/used-laptops-under-200': (
        'Used laptops under £200 UK',
        'Compare UK laptop listings below £200 including delivery. Check condition, missing accessories and upgrade costs before deciding whether a low price is good value.',
        'total < 200',
        'At this budget, prioritise a working machine with an SSD, sufficient memory and a usable battery. A missing charger, replacement battery or operating-system licence can change the total cost. Auction prices can rise before the listing ends.'),
    '/windows-11-used-laptops': (
        'Windows 11 compatible used laptops UK',
        'Browse used laptops whose detected CPU is classified as officially supported for Windows 11. Verify the complete machine requirements before buying.',
        "win11_state IN ('OFFICIAL', 'OFFICIAL_BASIC')",
        'A supported processor is only part of compatibility. Confirm TPM 2.0, UEFI Secure Boot capability, memory and storage with the seller. An advertisement saying Windows 11 is installed does not establish official support. Check the exact CPU rather than relying on a model-family name.'),
    '/usb-c-charging-used-laptops': (
        'Used laptops with USB-C charging UK',
        'Find used laptops flagged as supporting USB-C Power Delivery charging. Confirm the exact variant and required charger wattage with the seller.',
        'usbc_pd = 1',
        'A USB-C socket does not necessarily accept charging. Confirm Power Delivery input on the exact laptop, the required wattage and whether a suitable charger and cable are included. A phone charger may be insufficient even when the connector fits.'),
}


def escape(value):
    return html.escape(str(value or ''), quote=True)


def model_path(brand, model):
    name = f'{brand} {model}'
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')[:90]
    digest = hashlib.sha256(name.casefold().encode()).hexdigest()[:10]
    return f'/used-laptop-prices/{slug}-{digest}'


def evidence_groups(conn, assess):
    """Deduplicate sold listings, exclude uncertain conditions, and require recent GBP evidence."""
    cutoff = (datetime.now(timezone.utc) - timedelta(days=90)).isoformat()
    groups = {}
    seen = set()
    assessments = {}
    # Missing conditions cannot qualify. Reject them before materialising rows,
    # and fetch only the evidence fields actually used by guide rendering.
    rows = conn.execute('''SELECT item_id, title, brand, model, currency,
        delivered_price, sold_condition, cpu, ram_gb, storage_gb,
        last_sold, collected_at FROM sold_comparables
        WHERE last_sold >= ? AND collected_at >= ? AND currency = 'GBP'
        AND delivered_price > 0 AND brand != '' AND model != ''
        AND sold_condition IS NOT NULL AND sold_condition != ''
        ORDER BY collected_at DESC''', (cutoff, cutoff))
    for raw in rows:
        row = dict(raw)
        if not math.isfinite(row['delivered_price']):
            continue
        if not re.search(r'used|refurbished|pre.?owned', row.get('sold_condition') or '', re.I):
            continue
        key = (row['brand'].casefold().strip(), row['model'].casefold().strip())
        identity = (key, row['item_id'])
        if identity in seen:
            continue
        # Keep only accepted identities in seen: an excluded latest observation
        # must not hide an older qualifying record for the same sold item.
        assessment_key = (row.get('title') or '', row['sold_condition'])
        if assessment_key not in assessments:
            assessments[assessment_key] = assess(*assessment_key)['decision']
        if assessments[assessment_key] != 'USE':
            continue
        seen.add(identity)
        groups.setdefault(key, []).append(row)
    return {key: rows for key, rows in groups.items() if len(rows) >= 5}


def page(path, title, description, body, *, indexable=True):
    canonical = ORIGIN + path
    crumbs = [('/', 'LaptopLander')]
    if path != '/buying-guides':
        crumbs.append(('/buying-guides', 'Buying guides'))
    crumbs.append((path, title))
    breadcrumb = {
        '@type': 'BreadcrumbList', '@id': canonical + '#breadcrumb',
        'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': name, 'item': ORIGIN + url}
            for i, (url, name) in enumerate(crumbs, 1)
        ],
    }
    schema = json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'WebSite', '@id': ORIGIN + '/#website',
             'url': ORIGIN + '/', 'name': 'LaptopLander', 'inLanguage': 'en-GB'},
            {'@type': 'CollectionPage', '@id': canonical + '#webpage',
             'url': canonical, 'name': title, 'description': description,
             'inLanguage': 'en-GB', 'isPartOf': {'@id': ORIGIN + '/#website'},
             'breadcrumb': {'@id': canonical + '#breadcrumb'}},
            breadcrumb,
        ],
    }).replace('<', '\\u003c')
    breadcrumb_html = '<nav aria-label="Breadcrumb"><ol>' + ''.join(
        f'<li><a href="{escape(url)}">{escape(name)}</a></li>'
        if i < len(crumbs) - 1 else f'<li aria-current="page">{escape(name)}</li>'
        for i, (url, name) in enumerate(crumbs)
    ) + '</ol></nav>'
    related = [(url, values[0]) for url, values in CATEGORIES.items() if url != path]
    related_html = '<section><h2>More laptop buying guides</h2><ul>' + ''.join(
        f'<li><a href="{escape(url)}">{escape(name)}</a></li>' for url, name in related
    ) + '</ul></section>' if path != '/buying-guides' else ''
    robots = 'index,follow' if indexable else 'noindex,follow'
    return f'''<!doctype html><html lang="en-GB"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | LaptopLander</title>
<meta name="description" content="{escape(description)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{escape(canonical)}">
<meta property="og:site_name" content="LaptopLander">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{escape(canonical)}"><meta property="og:type" content="website">
<script type="application/ld+json">{schema}</script>
<style>body{{font:17px/1.65 system-ui,sans-serif;color:#172033;background:#f5f7fb;margin:0}}
main{{max-width:960px;margin:auto;padding:24px}}a{{color:#174bb8}}nav{{display:flex;gap:20px;flex-wrap:wrap}}
h1{{line-height:1.2}}section{{background:white;border:1px solid #dce2ec;border-radius:12px;padding:20px;margin:20px 0}}
table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:12px;border-bottom:1px solid #ddd}}
.scroll{{overflow:auto}}footer{{margin-top:32px}}small{{color:#536075}}</style></head>
<body><main><nav aria-label="Main"><a href="/">LaptopLander deals</a><a href="/buying-guides">Buying guides</a></nav>
{breadcrumb_html}<h1>{escape(title)}</h1><p>{escape(description)}</p>
<p>LaptopLander compares eBay UK listings and sold-price evidence. We find deals; we do not sell laptops.</p>{body}{related_html}
<footer><a href="/privacy">Privacy notice</a></footer></main></body></html>'''


def listing_table(conn, condition, params=()):
    cutoff = datetime.now(timezone.utc).isoformat()
    rows = conn.execute(f'''SELECT * FROM listings WHERE active = 1
        AND total > 0 AND postage IS NOT NULL AND ({condition})
        AND (end_date IS NULL OR end_date = '' OR end_date > ?)
        ORDER BY total ASC LIMIT 30''', (*params, cutoff)).fetchall()
    if not rows:
        return '<p>No matching listings are currently available. The buying guidance remains available while stock changes.</p>'
    cells = []
    for row in rows:
        report = '/report?item_id=' + quote(row['item_id'], safe='')
        cells.append(f'<tr><td><a href="{report}">{escape(row["title"])}</a><br><small>{escape(row["condition"])} · {escape(row["status"])}</small></td><td>£{row["total"]:.2f}</td></tr>')
    return '<p>Cached listing prices include delivery. Availability and auction prices can change; these are matching listings, not all qualified bargains.</p><div class="scroll"><table><thead><tr><th scope="col">Laptop and condition</th><th scope="col">Current delivered price</th></tr></thead><tbody>' + ''.join(cells) + '</tbody></table></div>'


def handle(handler, path, connect, assess):
    # Only redirect known equivalents; unknown URLs must retain their 404.
    aliases = {'/index.html': '/', '/laptops-under-200': '/used-laptops-under-200'}
    clean_path = path.rstrip('/')
    target = aliases.get(clean_path)
    if target is None and path.endswith('/') and clean_path in (*CATEGORIES, '/buying-guides'):
        target = clean_path
    if target:
        handler.send_response(301)
        handler.send_header('Location', ORIGIN + target)
        handler.send_header('Content-Length', '0')
        handler.end_headers()
        return True
    if path == '/robots.txt':
        text = 'User-agent: *\nAllow: /\nDisallow: /settings\nDisallow: /diagnostics\nDisallow: /analytics\nDisallow: /live-deals\nDisallow: /valuation-evidence\nSitemap: ' + ORIGIN + '/sitemap.xml\n'
        send_text(handler, text, 'text/plain; charset=utf-8')
        return True
    if path not in CATEGORIES and path not in ('/buying-guides', '/sitemap.xml', GUIDE_PATH) and not path.startswith('/used-laptop-prices/'):
        return False
    conn = connect()
    try:
        needs_models = path in ('/buying-guides', '/sitemap.xml') or path.startswith('/used-laptop-prices/')
        groups = evidence_groups(conn, assess) if needs_models else {}
        models = {model_path(rows[0]['brand'], rows[0]['model']): rows for rows in groups.values()}
        top = sorted(models, key=lambda p: (-len(models[p]), p))[:5]
        if path == '/sitemap.xml':
            paths = ['/', '/buying-guides', GUIDE_PATH, *CATEGORIES, *sorted(models)]
            xml = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{ORIGIN}{escape(p)}</loc></url>' for p in paths) + '</urlset>'
            send_text(handler, xml, 'application/xml; charset=utf-8')
            return True
        if path == '/buying-guides':
            body = '<section><h2>Choose a laptop</h2><ul>' + ''.join(f'<li><a href="{p}">{escape(v[0])}</a></li>' for p, v in CATEGORIES.items()) + '</ul></section><section><h2>Used laptop price guides</h2>'
            body += '<ul>' + ''.join(f'<li><a href="{p}">{escape(models[p][0]["brand"])} {escape(models[p][0]["model"])} used prices UK</a> — {len(models[p])} sold listings</li>' for p in top) + '</ul>' if top else '<p>Price guides appear when at least five distinct recent sold listings meet the evidence requirements.</p>'
            # Link every eligible model so sitemap entries are also discoverable in HTML.
            if len(models) > 5:
                body += '<h3>More model guides</h3><ul>' + ''.join(f'<li><a href="{p}">{escape(models[p][0]["brand"])} {escape(models[p][0]["model"])}</a></li>' for p in sorted(models) if p not in top) + '</ul>'
            body += '</section><section><h2>Buying a used laptop on eBay UK</h2><p>Use the <a href="' + GUIDE_PATH + '">step-by-step used laptop buying guide</a> to check seller claims, condition, compatibility and total cost.</p></section><section><h2>Used laptop buying checklist</h2><ul>'
            body += '<li>Match the exact processor, RAM and storage, not just the laptop family name. Different configurations can have very different values.</li>'
            body += '<li>Read the condition description and inspect photographs for screen damage, broken hinges, missing keys and missing chargers.</li>'
            body += '<li>Ask about battery health and whether the machine has BIOS passwords, company management or account locks that prevent normal use.</li>'
            body += '<li>Compare the delivered price and likely replacement costs. An auction bid is not the final sale price.</li>'
            body += '<li>Check the seller\'s stated returns and warranty terms on eBay before buying.</li></ul></section>'
            title, description = 'Used laptop buying guides and prices UK', 'Choose a used laptop by budget, Windows 11 CPU support or USB-C charging, and compare model prices using recent sold evidence.'
        elif path == GUIDE_PATH:
            title = 'How to Buy a Used Laptop on eBay UK'
            description = 'A practical checklist for checking a used laptop listing, exact specifications, battery, condition, Windows 11 compatibility and total cost before you bid or buy.'
            body = '''<section><h2>1. Start with the work you need it to do</h2>
<p>Write down the tasks, software and screen size you need before comparing listings. A low price is poor value if the laptop lacks a required feature or needs expensive repairs.</p></section>
<section><h2>2. Identify the exact model and configuration</h2>
<p>Ask for the full model number and the exact processor, memory and storage fitted to the unit being sold. Broad names such as “Core i5”, “ThinkPad T series” or “Latitude” cover many generations and configurations. Compare like with like, and treat specifications in the title as unverified until they match the photos, service tag or seller’s written confirmation.</p>
<p>Check whether memory and storage can be upgraded, and whether the advertised capacity is installed or merely supported.</p></section>
<section><h2>3. Check condition in the photos and description</h2>
<p>Inspect the screen for cracks, bright spots and pressure marks; the keyboard and touchpad for missing or damaged keys; and the case, hinges and ports for damage. Look for clear photos of the actual laptop rather than stock images. Read the condition notes for faults, repairs, missing parts and cosmetic wear.</p>
<p>Confirm whether a compatible charger is included. If it is not, price a suitable replacement before deciding what the listing is worth.</p></section>
<section><h2>4. Ask about battery, firmware and organisation locks</h2>
<p>Battery life depends on age, use and configuration. Ask for a recent battery-health report or a realistic estimate of unplugged use; “battery included” does not mean it holds a useful charge.</p>
<p>For a business laptop, ask the seller to confirm that it starts without a BIOS or firmware password and is no longer enrolled in an employer’s device-management system. If the seller cannot demonstrate normal setup and use, treat that as a material risk.</p></section>
<section><h2>5. Verify operating-system compatibility</h2>
<p>If you need Windows 11, check the exact processor against Microsoft’s supported-processor information and confirm the other system requirements with the seller. A laptop running Windows 11, or an advert claiming it is compatible, does not by itself prove that the hardware is officially supported.</p>
<p><a href="/windows-11-used-laptops">Browse listings flagged for supported Windows 11 CPUs</a>, then verify the complete laptop configuration.</p></section>
<section><h2>6. Check charging and ports by exact variant</h2>
<p>Do not assume that every USB-C port accepts charging. Confirm USB-C Power Delivery input on the exact model and check the required charger wattage. Also confirm that the ports you need are present and working.</p>
<p><a href="/usb-c-charging-used-laptops">Browse laptops flagged for USB-C charging</a>; verify the specific variant and charger requirements before purchase.</p></section>
<section><h2>7. Compare the full delivered price with recent sold prices</h2>
<p>Add postage and any likely costs for a charger, battery, storage upgrade or repair. Compare the result with recently sold laptops of the same model and similar specifications and condition. Asking prices show what sellers hope to receive; sold listings provide better evidence of completed sales.</p>
<p>LaptopLander’s <a href="/buying-guides">buying guides and recent used-laptop price pages</a> can help with that comparison. Sold-price summaries are not exact valuations: configuration, condition, battery health and warranty affect value.</p>
<p>For a strict budget, browse <a href="/used-laptops-under-200">used laptops under £200</a>. Availability and auction prices change, so recheck the total before bidding.</p></section>
<section><h2>8. Read the listing and seller terms before paying</h2>
<p>Check the item location, dispatch estimate, stated returns, warranty, included accessories and any exclusions. For auctions, set a maximum total price in advance and include postage and likely replacement costs in that limit.</p>
<p>Keep questions and payment within eBay and review the current eBay buyer-protection terms for the listing. If an important specification or condition detail remains unclear, ask the seller before committing.</p></section>
<section><h2>Quick checklist</h2><ul>
<li>Exact model, processor, memory and storage confirmed</li>
<li>Actual item photos show the screen, keyboard, case and ports</li>
<li>Faults, battery condition and included charger checked</li>
<li>Firmware password and device-management status clarified</li>
<li>Windows 11 support or USB-C charging verified for the exact variant</li>
<li>Delivered price and likely upgrade or repair costs compared with sold evidence</li>
<li>Seller terms and maximum auction price reviewed</li>
</ul></section>'''
        elif path in CATEGORIES:
            title, description, condition, advice = CATEGORIES[path]
            body = '<section><h2>What to check before buying</h2><p>' + escape(advice) + '</p></section><section><h2>Matching UK listings</h2>' + listing_table(conn, condition) + '</section>'
        elif path in models:
            rows = models[path]
            first = rows[0]
            title = f'{first["brand"]} {first["model"]} used prices UK'
            description = f'Recent UK sold-price evidence for {first["brand"]} {first["model"]}, with specification differences and current listings.'
            prices = [r['delivered_price'] for r in rows]
            body = f'<section><h2>Observed sold prices</h2><p>Median delivered price: <strong>£{statistics.median(prices):.2f}</strong> across {len(rows)} distinct sold listings. Observed range: £{min(prices):.2f}–£{max(prices):.2f}.</p><p>These are cached GBP records sold and collected within the last 90 days. Duplicate listing IDs, new items, unknown conditions and listings with detected faults are excluded. Each listing counts once, regardless of units sold. Prices may be listing averages. No specification or condition adjustment is applied.</p><p>This is a model-level summary, not an exact valuation: CPU, RAM, storage, battery health and warranty can materially change value. Confirm those details before comparing a listing with the median.</p></section>'
            body += '<section><h2>Sold evidence by specification</h2><div class="scroll"><table><thead><tr><th scope="col">CPU / RAM / storage</th><th scope="col">Condition</th><th scope="col">Delivered</th><th scope="col">Last sold</th></tr></thead><tbody>'
            for r in rows[:50]:
                spec = f'{r["cpu"] or "CPU unknown"} / {r["ram_gb"] or "?"} GB / {r["storage_gb"] or "?"} GB'
                body += f'<tr><td>{escape(spec)}</td><td>{escape(r["sold_condition"])}</td><td>£{r["delivered_price"]:.2f}</td><td>{escape(r["last_sold"])}</td></tr>'
            body += '</tbody></table></div><p>Evidence collected: ' + escape(max(r['collected_at'] for r in rows)) + '.</p></section><section><h2>Current listings</h2>' + listing_table(conn, 'LOWER(brand) = ? AND LOWER(model) = ?', (first['brand'].lower(), first['model'].lower())) + '</section>'
        else:
            handler._send_html(page(path, 'Price guide unavailable', 'There is not enough current evidence to publish this guide.', '<p><a href="/buying-guides">Browse available guides</a></p>', indexable=False), status=404)
            return True
        handler._send_html(page(path, title, description, body))
        return True
    finally:
        conn.close()


def send_text(handler, text, content_type):
    content = text.encode('utf-8')
    handler.send_response(200)
    handler.send_header('Content-Type', content_type)
    handler.send_header('Content-Length', str(len(content)))
    handler.end_headers()
    handler.wfile.write(content)
