"""Restore the T1 caption title in the static homepage and client bundle."""

import json
from pathlib import Path

from install_t3_result import MANIFEST, ROOT, refresh_bundles


TITLE = 'VLM agents act through a shared harness'
TRACK = 'id:`fig2-t1`,badge:`T1`,label:`Embodied Agency`,'
PANEL = 'id="fig2-t1-panel" aria-labelledby="fig2-t1-tab" aria-live="polite">'


def main():
    manifest = json.loads(MANIFEST.read_text())
    dashboard = ROOT / manifest['app/dashboard-client.tsx']['file']
    assets = {Path(entry['file']).name: (ROOT / entry['file']).read_text()
              for entry in manifest.values() if entry['file'].endswith('.js')}
    source = assets[dashboard.name]
    homepage = ROOT / 'index.html'
    html = homepage.read_text()
    updated_track = TRACK + f'title:`{TITLE}`,'
    updated_panel = PANEL + f'<h3>{TITLE}</h3>'
    if updated_track in source and updated_panel in html:
        return
    if source.count(TRACK + 'rect:') != 1 or html.count(PANEL + '<button') != 1:
        raise ValueError('Expected one untitled T1 tour panel in the homepage and client bundle')

    assets[dashboard.name] = source.replace(TRACK + 'rect:', updated_track + 'rect:')
    html = html.replace(PANEL + '<button', updated_panel + '<button')
    replacements, updates = refresh_bundles(assets, dashboard.name)
    for name, text in updates.items():
        dashboard.with_name(name).write_text(text)
    for path in (MANIFEST, ROOT / 'vinext-client-entry-manifest.json', *ROOT.glob('*.html'), *ROOT.glob('*.rsc')):
        original = path.read_text()
        text = html if path == homepage else original
        for old, new in replacements.items():
            text = text.replace(old, new)
        if text != original:
            path.write_text(text)


if __name__ == '__main__':
    main()
