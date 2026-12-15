"""Add a direct link to the published report in the homepage CTAs."""

import json
import re
from pathlib import Path

from install_t3_result import MANIFEST, ROOT, refresh_bundles


REPORT_PATH = '/RoboQuiz-1.0.pdf'
LINK_TEXT = 'Technical report (PDF)'
REACT_LINK = (
    '(0,U.jsx)(`a`,{className:`heroSecondary`,'
    f'href:`{REPORT_PATH}`,target:`_blank`,rel:`noreferrer`,children:`{LINK_TEXT}`' + '})'
)
HTML_LINK = (
    f'<a class="heroSecondary" href="{REPORT_PATH}" '
    f'target="_blank" rel="noreferrer">{LINK_TEXT}</a>'
)


def main():
    manifest = json.loads(MANIFEST.read_text())
    dashboard = ROOT / manifest['app/dashboard-client.tsx']['file']
    assets = {Path(entry['file']).name: (ROOT / entry['file']).read_text()
              for entry in manifest.values() if entry['file'].endswith('.js')}
    source = assets[dashboard.name]
    homepage = ROOT / 'index.html'
    html = homepage.read_text()
    if source.count(REACT_LINK) == html.count(HTML_LINK) == 2:
        return
    marker = '(0,U.jsx)(b,{size:17})]}),(0,U.jsx)(Pi,{})'
    if source.count(marker) != 2:
        raise ValueError('Expected a community CTA after each homepage leaderboard button')
    html, matches = re.subn(
        r'(<div class="heroCtas(?: storyCtas)?"><button\b[^>]*>Explore leaderboards .*?</button>)',
        lambda match: match[0] + HTML_LINK,
        html,
    )
    if matches != 2:
        raise ValueError('Expected two prerendered homepage leaderboard buttons')
    assets[dashboard.name] = source.replace(marker, marker.replace('(0,U.jsx)(Pi,{})', REACT_LINK + ',(0,U.jsx)(Pi,{})'))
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
