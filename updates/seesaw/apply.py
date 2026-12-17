"""Add SEESAW to releases built before the project was published."""
from pathlib import Path
import re
from shutil import copyfile
from sys import argv

site = Path(argv[1])
assets = Path(__file__).parent
project_list = site / "a/projects/index.html"
home = site / "a/index.html"
listing = project_list.read_text(encoding="utf-8")

def update_totals(html):
    html = re.sub(r"전체 (\d+)개 프로젝트", lambda m: f"전체 {int(m[1]) + 1}개 프로젝트", html)
    return re.sub(r"열람 항목 (\d+)개", lambda m: f"열람 항목 {int(m[1]) + 2}개", html)

card = (assets / "card.html").read_text(encoding="utf-8")
if 'id="PRJ-06"' in listing:
    start = listing.rfind('<article', 0, listing.index('id="PRJ-06"'))
    end = listing.index('</article>', start) + len('</article>')
    listing = listing[:start] + card + listing[end:]
else:
    last_card_end = listing.index("</article>", listing.index('id="PRJ-04"')) + len("</article>")
    listing = listing[:last_card_end] + card + listing[last_card_end:]
    listing = update_totals(listing)
    home.write_text(update_totals(home.read_text(encoding="utf-8")), encoding="utf-8")

listing = listing.replace(
    "서비스 기획부터 화면 설계까지, 각 작업의 과정과 문서를 모았습니다.",
    "서비스 기획부터 아티스트 브랜딩까지, 각 작업의 과정과 결과물을 모았습니다.",
)
project_list.write_text(listing, encoding="utf-8")

detail = site / "a/projects/PRJ-06/index.html"
detail.parent.mkdir(parents=True, exist_ok=True)
copyfile(assets / "detail.html", detail)
mv = site / "a/projects/PRJ-06/mv/index.html"
mv.parent.mkdir(parents=True, exist_ok=True)
copyfile(assets / "mv.html", mv)
copyfile(assets / "seesaw-thumbnail.webp", site / "assets/seesaw-thumbnail.webp")

# Apply the KDM case study bundled with this deployment update.
from subprocess import run
from sys import executable
from tempfile import TemporaryDirectory
from zipfile import ZipFile

with TemporaryDirectory() as staging:
    with ZipFile(assets / "kdm-public.zip") as bundle:
        bundle.extractall(staging)
    run([executable, str(Path(staging) / "kdm/apply.py"), str(site)], check=True)

# Animate only the home hero, preserving the separate contact symbol.
markup = home.read_text(encoding="utf-8")
start = markup.index('<svg class="a-question-route"')
end = markup.index('</svg>', start) + len('</svg>')
markup = markup[:start] + """<svg class="a-question-route" viewBox="0 0 600 520" fill="none" stroke="#2859D6" stroke-width="8" stroke-linecap="round" stroke-linejoin="round">
  <path class="route-ink" pathLength="1" d="M118 172C118 99 171 57 248 57C326 57 380 98 380 165C380 229 337 251 290 281C248 308 243 337 243 366C243 414 265 426 304 426L415 426"/>
  <g class="route-tip" transform="translate(415 426)">
    <path pathLength="1" d="M0 0L-38 -38"/>
    <path pathLength="1" d="M0 0L-38 38"/>
  </g>
</svg>""" + markup[end:]
if 'class="route-ink"' in markup and '@keyframes ink-flow' not in markup:
    markup = markup.replace('</head>', """<style>
@media (prefers-reduced-motion:no-preference) {
  .route-ink,.route-tip path {stroke-dasharray:1 2}
  .route-ink {animation:ink-flow 1.18s cubic-bezier(.43,.03,.24,1) both}
  .route-tip path {animation:ink-flow .26s 1.08s cubic-bezier(.18,.7,.25,1) both}
  @keyframes ink-flow {
    0% {stroke-dashoffset:1;opacity:0}
    5% {opacity:1}
    100% {stroke-dashoffset:0;opacity:1}
  }
}
</style>
<script>
document.addEventListener('DOMContentLoaded', () => {
  const route = document.querySelector('.a-question-route');
  const link = document.querySelector('.a-hero-next');
  const ink = route.querySelector('.route-ink');
  const tip = route.querySelector('.route-tip');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let amount = 0, frame, touchTimer, tapped = false;
  const hovered = new Set();
  function draw(t) {
    const x = 243 + 27*t;
    const angle = Math.PI*t/2;
    const dx = Math.cos(angle), dy = Math.sin(angle);
    const bx = x + 61*(1-t), by = 426 - 32*t;
    const length = 111 - 44*t;
    const endX = bx + length*dx, endY = by + length*dy;
    const handle = 39 - 29*t;
    ink.setAttribute('d','M118 172C118 99 171 57 248 57C326 57 380 98 380 165C380 229 337 251 '+(290+20*t)+' 281C'+(248+22*t)+' 308 '+x+' 337 '+x+' 366C'+x+' '+(414-38*t)+' '+(bx-handle*dx)+' '+(by-handle*dy)+' '+bx+' '+by+'L'+endX+' '+endY);
    tip.setAttribute('transform','translate('+endX+' '+endY+') rotate('+90*t+')');
  }
  function update() {
    const target = Number(tapped || hovered.size > 0 || link.matches(':focus-visible'));
    cancelAnimationFrame(frame);
    const from = amount, start = performance.now();
    if (reduced.matches || from === target) return draw(amount = target);
    function tick(now) {
      const u = Math.min(1,Math.max(0,(now-start)/(target ? 480 : 420)));
      amount = from + (target-from)*u*u*(3-2*u);
      draw(amount);
      if (u < 1) frame = requestAnimationFrame(tick);
    }
    frame = requestAnimationFrame(tick);
  }
  for (const el of [route,link]) {
    el.addEventListener('pointerenter', e => {
      if (e.pointerType === 'touch') return;
      hovered.add(el);
      update();
    });
    el.addEventListener('pointerleave', () => { hovered.delete(el); update(); });
    el.addEventListener('pointerdown', e => {
      if (e.pointerType !== 'touch') return;
      clearTimeout(touchTimer);
      tapped = true;
      update();
      touchTimer = setTimeout(() => { tapped = false; update(); },850);
    });
  }
  link.addEventListener('focus',update);
  link.addEventListener('blur',update);
  reduced.addEventListener('change',update);
});
</script>
</head>""", 1)
home.write_text(markup, encoding="utf-8")
