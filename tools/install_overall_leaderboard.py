"""Use the leaderboard's Overall metric for the default ranking graphic."""

import json
import re
from pathlib import Path

from install_t3_result import MANIFEST, ROOT, refresh_bundles


def update_dashboard(source):
    replacements = (
        (
            r"function Cn\(e\)\{[^{}]+\}function wn\(e=wt\(\)\)\{let t=xn\(e,Cn\);",
            r"function wn(e=wt()){let t=xn(e,row=>row.overall);",
        ),
        (
            r"Each method's mean over the six capability scores; a method needs all six to be ranked\. Real-robot methods \(T4\) show their success rate over all real cases\.",
            "Each track uses the same Overall metric as its leaderboard.",
        ),
        (
            r"r=t\.length,\[i,a\]=\(0,m\.useState\)\(0\),\[o,s\]=\(0,m\.useState\)\(!1\),\[c,l\]=\(0,m\.useState\)\(\(\)=>vr\(t\[0\],!1,0\)\)",
            r"r=t.length,[i,a]=(0,m.useState)(r),[o,s]=(0,m.useState)(!1),[c,l]=(0,m.useState)(()=>vr(t[0],!0,0))",
        ),
        (
            "Mean over the six capabilities",
            "Overall standings by track",
        ),
    )
    if all(replacement in source for _, replacement in replacements):
        return source
    for pattern, replacement in replacements:
        source, count = re.subn(pattern, lambda match: replacement, source)
        if count != 1:
            raise ValueError(f"Expected one dashboard match for {pattern!r}, found {count}")
    return source


def main():
    manifest = json.loads(MANIFEST.read_text())
    dashboard = ROOT / manifest['app/dashboard-client.tsx']['file']
    assets = {Path(entry['file']).name: (ROOT / entry['file']).read_text()
              for entry in manifest.values() if entry['file'].endswith('.js')}
    original = assets[dashboard.name]
    assets[dashboard.name] = update_dashboard(original)
    if assets[dashboard.name] == original:
        return
    replacements, updates = refresh_bundles(assets, dashboard.name)
    for name, text in updates.items():
        dashboard.with_name(name).write_text(text)
    for path in (MANIFEST, ROOT / 'vinext-client-entry-manifest.json', *ROOT.glob('*.html'), *ROOT.glob('*.rsc')):
        original = text = path.read_text()
        for old, new in replacements.items():
            text = text.replace(old, new)
        if text != original:
            path.write_text(text)


if __name__ == '__main__':
    main()
