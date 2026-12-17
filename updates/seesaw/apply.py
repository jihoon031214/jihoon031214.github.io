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
