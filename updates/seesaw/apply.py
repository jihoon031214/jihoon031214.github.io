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
markup = markup[:start] + """<svg class="a-question-route" viewBox="0 0 600 520" fill="none">
      <g stroke="#2859D6" stroke-width="8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M118 172c0-73 53-115 130-115 78 0 132 41 132 108 0 64-43 86-90 116-42 27-47 56-47 85v16c0 25 19 44 44 44h115" pathLength="1" class="route-line"/>
        <path class="route-turn" pathLength="1" d="M402 426a52 52 0 0 1 52 52"/>
        <path class="route-tip" d="M365 389l37 37-37 37"/>
      </g>
    </svg>""" + markup[end:]
if 'class="route-line"' in markup and '.route-turn {' not in markup:
    markup = markup.replace('</head>', """<style>
.route-turn { stroke-dasharray:1; stroke-dashoffset:1; }
.route-tip { transform-origin:402px 478px; }
.a-hero-grid:has(.a-hero-next:is(:focus-visible,:active,.touch-turn), .a-question-route:hover) .route-turn { stroke-dashoffset:0; }
.a-hero-grid:has(.a-hero-next:is(:focus-visible,:active,.touch-turn), .a-question-route:hover) .route-tip { transform:rotate(90deg); }
@media (hover:hover) {
  .a-hero-grid:has(.a-hero-next:hover) .route-turn { stroke-dashoffset:0; }
  .a-hero-grid:has(.a-hero-next:hover) .route-tip { transform:rotate(90deg); }
}
@media (prefers-reduced-motion:no-preference) {
  .route-line { stroke-dasharray:1; animation:route-draw .85s ease-in-out both; }
  .route-tip { animation:route-show .15s .8s both; transition:transform .35s ease-in-out; }
  .route-turn { transition:stroke-dashoffset .35s ease-in-out; animation:route-show .15s .8s both; }
  @keyframes route-draw { from {stroke-dashoffset:1} to {stroke-dashoffset:0} }
  @keyframes route-show { from {opacity:0} to {opacity:1} }
}
</style>
<script>
document.addEventListener('DOMContentLoaded', () => {
  const link = document.querySelector('.a-hero-next');
  link?.addEventListener('click', () => {
    if (!matchMedia('(hover:none) and (prefers-reduced-motion:no-preference)').matches) return;
    link.classList.add('touch-turn');
    setTimeout(() => link.classList.remove('touch-turn'), 800);
  });
});
</script>
</head>""", 1)
home.write_text(markup, encoding="utf-8")


