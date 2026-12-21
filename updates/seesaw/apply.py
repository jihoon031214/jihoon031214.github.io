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
card = card.replace("졸업작품 · 팀 프로젝트", "졸업작품")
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

# Install the portfolio artwork separately from the submitted proposal.
cover = "kdm-thumbnail-v2.webp"
copyfile(assets / cover, site / "assets" / cover)
for page in (site / "a/projects/index.html", site / "a/projects/PRJ-05/index.html"):
    content = page.read_text(encoding="utf-8")
    content = re.sub(r'<img [^>]*src="/assets/kdm-formal.svg"[^>]*>',
                     f'<img src="/assets/{cover}" alt="KDM 금융 데이터 플랫폼 리뉴얼 · 데이터 탐색을 더 명확하게." width="1600" height="1000" loading="eager">',
                     content)
    page.write_text(content, encoding="utf-8")

# SEESAW portfolio cover and result links
art = "seesaw-thumbnail-v2.webp"
copyfile(assets / art, site / "assets" / art)
for page in (project_list, detail):
    html = page.read_text()
    html = re.sub(r'<img src="/assets/seesaw-thumbnail.webp"[^>]*>', f'<img src="/assets/{art}" alt="SEESAW · 바다가 담긴 앨범과 CD, 흰 꽃다발" width="1600" height="1000">', html)
    for label, arrow in (("뮤직비디오 본편 보기","→"), ("인터랙티브 웹 보기","↗"), ("전체 프로젝트로 돌아가기","→")):
        html = html.replace('>'+label+'</a>', '>'+label+' <span class="doc-open-arrow" aria-hidden="true">'+arrow+'</span></a>')
    html = html.replace('</head>',"""<style>
#PRJ-06 .project-list-info h2.project-display-title,
body.refined-site.a-feedback .detail-hero-grid h1.project-display-title {margin-bottom:0}
#PRJ-06 .project-list-info h2.project-display-title + p,
body.refined-site.a-feedback .detail-hero-grid h1.project-display-title + p.body-copy {margin-top:clamp(8px,1vw,12px)}
body.refined-site.a-feedback .project-document-actions[aria-label="SEESAW 결과물"] {
  margin-top:32px; flex-wrap:wrap; row-gap:10px;
}
@media(max-width:680px){
  body.refined-site.a-feedback .project-document-actions[aria-label="SEESAW 결과물"] {margin-top:24px}
}
@media(max-width:440px){
  body.refined-site.a-feedback [aria-label="SEESAW 결과물"] .document-button {width:100%;justify-content:space-between;box-sizing:border-box}
}
</style></head>""")
    page.write_text(html)

# Animate only the home hero, preserving the separate contact symbol.
markup = home.read_text(encoding="utf-8")
start = markup.index('<svg class="a-question-route"')
end = markup.index('</svg>', start) + len('</svg>')
wrapper = markup.rindex('<div class="a-hero-symbol"',0,start)
after = markup.index('</div>',end) + len('</div>')
markup = markup[:wrapper] + """<a class="a-hero-symbol" href="#about-preview" aria-label="소개 살펴보기 · 관찰 설명으로 이동"><svg class="a-question-route" viewBox="0 0 600 520" fill="none" stroke="#2859D6" stroke-width="8" stroke-linecap="round" stroke-linejoin="round">
  <path class="route-ink" pathLength="1" d="M118 172C118 99 171 57 248 57C326 57 380 98 380 165C380 229 337 251 290 281C248 308 243 337 243 366C243 414 265 426 304 426L415 426"/>
  <g class="route-tip" transform="translate(415 426)">
    <path pathLength="1" d="M0 0L-38 -38"/>
    <path pathLength="1" d="M0 0L-38 38"/>
  </g>
  <g class="route-light" pointer-events="none">
    <path stroke="#699aff" stroke-width="11" stroke-dasharray=".15 2"  pathLength="1" d="M118 172C118 99 171 57 248 57C326 57 380 98 380 165C380 229 337 251 290 281C248 308 243 337 243 366C243 414 265 426 304 426L415 426"/>
    <path stroke="#d6f4ff" stroke-width="6" stroke-dasharray=".06 2"  pathLength="1" d="M118 172C118 99 171 57 248 57C326 57 380 98 380 165C380 229 337 251 290 281C248 308 243 337 243 366C243 414 265 426 304 426L415 426"/>
  </g>
</svg></a>""" + markup[after:]
markup = markup.replace('href="#about-preview" aria-label="소개 살펴보기 · 관찰 설명으로 이동"','href="#planning-process" aria-label="소개 살펴보기 · 기획 과정 다섯 단계로 이동"').replace('id="planning-process" aria-label','id="planning-process" tabindex="-1" aria-label')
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
a.a-hero-symbol {display:block;cursor:pointer;line-height:0}
a.a-hero-symbol:focus-visible {outline:2px solid #2859d6;outline-offset:4px;border-radius:16px}
 .route-light {opacity:0;filter:drop-shadow(0 0 7px #498bff)}
@media (prefers-reduced-motion:no-preference) {
  .is-lit .route-light {animation:trace-light .95s ease-in-out both}
  @keyframes trace-light {
    0% {stroke-dashoffset:.16;opacity:0}
    17%,77% {opacity:1}
    100% {stroke-dashoffset:-1.02;opacity:0}
  }
}
</style>
<script>
document.addEventListener('DOMContentLoaded', () => {
  const route = document.querySelector('a.a-hero-symbol');
  const duration = 700;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let frame = 0;
  const cancel = () => { cancelAnimationFrame(frame); frame = 0; };
  for (const type of ['wheel','touchstart','pointerdown','keydown','resize','pagehide'])
    window.addEventListener(type,cancel,{passive:true});
  function glide(event) {
    const anchor = event.currentTarget.hash;
    const target = document.getElementById(anchor.slice(1));
    if (!target) return;
    // Avoid a second scroll from the older app.js anchor handler.
    event.stopImmediatePropagation();
    if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey || event.button !== 0) return;
    event.preventDefault();

    cancel();
    const start = window.scrollY;
    const padding = document.querySelector('.site-header').getBoundingClientRect().height + 12;
    const distance = (target.querySelector('.process-panel') || target).getBoundingClientRect().top - padding;
    const begin = performance.now();
    function step(now) {
      const t = reduced.matches ? 1 : Math.min(1,Math.max(0,(now-begin)/duration));
      window.scrollTo({top:start+distance*(.5-.5*Math.cos(Math.PI*t)),behavior:'instant'});
      if (t<1) frame = requestAnimationFrame(step);
      else {
        frame = 0;
        target.focus({preventScroll:true});
        history.replaceState(null,'',anchor);
      }
    }
    step(begin);
  }
  const light = () => {
    if (!reduced.matches) route.classList.add('is-lit');
  };
  route.addEventListener('animationend',e => {
    if (e.animationName === 'trace-light') route.classList.remove('is-lit');
  });
  for (const el of [route,document.querySelector('.a-hero-next')]) {
    el.addEventListener('pointerenter',light);
    el.addEventListener('focus',light);
  }
  for (const el of document.querySelectorAll('.a-hero-symbol, .a-hero-next, #planning-process .a-process a[href^="#"]')) {
    el.addEventListener('click',glide,true);
  }
});
</script>
</head>""", 1)
home.write_text(markup, encoding="utf-8")
