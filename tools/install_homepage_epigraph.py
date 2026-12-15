"""Apply the homepage epigraph styling to a static release."""

import hashlib
import re

from install_t3_result import ROOT


EPIGRAPH_CSS = """
.heroStage .heroQuote {
  position: relative;
  box-sizing: border-box;
  max-width: min(100%, 34rem);
  padding: .125rem 0 .125rem clamp(.875rem, 1.5vw, 1.375rem);
}
.heroStage .heroQuote::before {
  content: "";
  position: absolute;
  inset: .25rem auto .25rem 0;
  width: 2px;
  border-radius: 2px;
  background: linear-gradient(#564eb0, #dda96f);
}
.heroStage .heroQuote p {
  color: #342f50;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(1.3rem, 1.95vw, 1.9rem);
  font-style: italic;
  font-weight: 400;
  line-height: 1.3;
  letter-spacing: -.015em;
  text-wrap: pretty;
}
.heroStage .heroQuote .heroQuoteLead {
  color: #342f50;
  background: none;
  -webkit-text-fill-color: currentColor;
  width: auto;
  margin: 0;
  font-weight: inherit;
}
.heroStage .heroQuote figcaption {
  margin-top: .7rem;
  color: #615c77;
  font-size: .875rem;
  letter-spacing: .015em;
}
.heroStage .heroQuote figcaption::before { content: none; }
@media (max-width: 480px) {
  .heroStage .heroQuote p > span { display: inline; }
  .heroStage .heroQuote p { font-size: 1.24rem; }
}
"""


def main():
    homepage = ROOT / 'index.html'
    match = re.search(r'/_next/static/css/index\.[\w-]+\.css', homepage.read_text())
    if not match:
        raise ValueError('Homepage is missing the release stylesheet')
    old_url = match.group()
    source = ROOT / old_url.lstrip('/')
    original = source.read_bytes()
    epigraph = EPIGRAPH_CSS.encode()
    if original.endswith(epigraph):
        return
    updated = original + epigraph
    digest = hashlib.sha256(updated).hexdigest()[:12]
    target = source.with_name(f'index.{digest}.css')
    target.write_bytes(updated)
    for path in (*ROOT.glob('*.html'), *ROOT.glob('*.rsc')):
        current = path.read_text()
        if source.name in current:
            path.write_text(current.replace(source.name, target.name))


if __name__ == '__main__':
    main()
