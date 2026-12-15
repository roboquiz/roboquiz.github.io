"""Integrate a validated T3 result into this static release's dashboard data."""
import argparse
import hashlib
from html import escape
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / '.vite/manifest.json'
SETTINGS = ('ID', 'V', 'S', 'B', 'REC')
MODEL_ID = 'pelican-unify-2.0-nano-preview'
REPLACED_IDS = {MODEL_ID, 'pelican-unify-2.0'}
T3_MARKER = '"T3":['


def t3_data(source):
    assert source.count(T3_MARKER) == 1
    offset = source.index(T3_MARKER) + len(T3_MARKER) - 1
    roster, length = json.JSONDecoder().raw_decode(source[offset:])
    return roster, offset, length


def update_payload(source, result):
    roster, offset, length = t3_data(source)
    existing = next(entry for entry in roster if entry['id'] == 'OpenWAM')
    tasks = result['tasks']
    assert set(tasks) == {key.lower() for key in existing['tasks']}
    assert all(set(cells) == set(SETTINGS) for cells in tasks.values())
    assert sum(cell['n'] for cells in tasks.values() for cell in cells.values()) == result['n']
    assert sum(cell['successes'] for cells in tasks.values() for cell in cells.values()) == result['successes']
    public_tasks = {key: {setting: {field: tasks[key.lower()][setting][field]
                                   for field in ('n', 'successes', 'subtask')}
                          for setting in SETTINGS}
                    for key in existing['tasks']}

    def score(tag):
        return {key: round(result['metrics'][tag][key], 1) for key in ('tsr', 'score')}

    model = dict(id=MODEL_ID, label=result['model'], team=result['team'], tags={tag: score(tag) for tag in existing['tags']},
                 overall=score('Overall'),
                 summary={key: result['metrics']['Overall'][key] for key in ('tsr', 'subtask')},
                 settings={setting: {key: result['settings'][setting][key] for key in ('tsr', 'subtask')}
                           for setting in SETTINGS},
                 cases=result['n'], tasks=public_tasks,
                 detail=f"{len(tasks)} tasks · {result['n']} scored episodes")
    roster = [entry for entry in roster if entry['id'] not in REPLACED_IDS] + [model]
    roster.sort(key=lambda entry: entry['overall']['score'], reverse=True)
    source = source[:offset] + json.dumps(roster, separators=(',', ':')) + source[offset + length:]
    team_rule = '[/^Pelican-Unify-2\\.0-Nano-Preview$/i,{org:`Pelican-Unify`,src:`/brand/methods/x-humanoid.png`,bleed:!1}],'
    if team_rule not in source:
        source = source.replace('[/^Pelican/i,', team_rule + '[/^Pelican/i,')
    return (source.replace('detail:`Fine-tuned on 2,400 demos`', 'detail:e.detail??`Fine-tuned on 2,400 demos`')
            .replace('type:`Policy`,detail:e.detail', 'type:`Policy`,team:e.team,detail:e.detail')
            .replace('org:Yt(e.label)', 'org:e.team??Yt(e.label)')
            .replace('All 600 simulation cases per policy in Isaac Sim.',
                     '600 registered Isaac Sim cases per policy; outcomes use scored cases.'))


def update_marquee(html, roster, result):
    ordered = [entry['label'] for entry in roster]
    model, team = escape(result['model']), escape(result['team'])
    new_item = (f'<li><span class="methodLogo " title="{team}" style="width:30px;height:30px">'
                '<img src="/brand/methods/x-humanoid.png" alt="" width="30" height="30" decoding="async" '
                f'fetchPriority="low"/></span><span><b>{model}</b></span></li>')
    count = 0

    def reorder(match):
        nonlocal count
        items = {re.search(r'<b>(.*?)</b>', item).group(1): item
                 for item in re.findall(r'<li>.*?</li>', match[2])}
        items[model] = new_item
        assert set(ordered) <= items.keys()
        count = len(items)
        return match[1] + ''.join(item for label, item in items.items() if label not in ordered) + ''.join(
            items[label] for label in ordered) + match[3]

    html, occurrences = re.subn(r'(<ul class="fxMarqueeRow"[^>]*>)(.*?)(</ul>)', reorder, html)
    if occurrences:
        html = re.sub(r'(id="method-marquee-title">)\d+', rf'\g<1>{count}', html)
        html = re.sub(r'(--fx-marquee-duration:)[\d.]+s', rf'\g<1>{count * 2.6:g}s', html)
    return html


def rewrite_release(assets, dashboard, result):
    payload = update_payload(assets[dashboard], result)
    if payload == assets[dashboard]:
        return {}, {}
    assets[dashboard] = payload
    return refresh_bundles(assets, dashboard)


def refresh_bundles(assets, dashboard):
    affected = {dashboard}
    while True:
        dependents = {name for name, text in assets.items() if any(target in text for target in affected)}
        if dependents <= affected:
            break
        affected.update(dependents)
    stamp = hashlib.sha256(''.join(assets[name] for name in sorted(affected)).encode()).hexdigest()[:12]
    names = {name: re.sub(r'-[^-]+\.js$', f'-{stamp}.js', name) for name in sorted(affected)}
    pattern = re.compile('|'.join(re.escape(name) for name in names))
    return names, {names[name]: pattern.sub(lambda match: names[match.group()], assets[name]) for name in names}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result', type=Path)
    result = json.loads(parser.parse_args().result.read_text())
    assert (result['model'], result['team'], result['evaluator']) == (
        'Pelican-Unify-2.0-Nano-Preview', 'Pelican-Unify', 'evaluation600-v3')
    manifest = json.loads(MANIFEST.read_text())
    dashboard = ROOT / manifest['app/dashboard-client.tsx']['file']
    assets = {Path(entry['file']).name: (ROOT / entry['file']).read_text()
              for entry in manifest.values() if entry['file'].endswith('.js')}
    replacements, updates = rewrite_release(assets, dashboard.name, result)
    roster, _, _ = t3_data(assets[dashboard.name])
    for name, text in updates.items():
        dashboard.with_name(name).write_text(text)
    for path in [MANIFEST, ROOT / 'vinext-client-entry-manifest.json', *ROOT.glob('*.html'), *ROOT.glob('*.rsc')]:
        original = text = path.read_text()
        for old, new in replacements.items():
            text = text.replace(old, new)
        if path.name == 'index.html':
            text = update_marquee(text, roster, result)
        if text != original:
            path.write_text(text)


if __name__ == '__main__':
    main()
