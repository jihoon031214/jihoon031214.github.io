"""Publish the current PDFs and offer downloads inside the ABOUT viewer."""
from pathlib import Path
from shutil import copyfile
from sys import argv
import re

site = Path(argv[1])
assets = Path(__file__).parent
for name in ('resume', 'introduction'):
    destination = site / 'assets' / (name + '.pdf')
    destination.parent.mkdir(parents=True, exist_ok=True)
    copyfile(assets / (name + '.pdf'), destination)

for path in site.rglob('*.html'):
    text = path.read_text(encoding='utf-8')
    updated = re.sub(r'(/assets/(?:resume|introduction)\.pdf)(?:\?[^"\'<> ]*)?', r'\1?v=20261209-documents', text)
    updated = updated.replace('/assets/introduction.pdf?v=20261209-documents', '/assets/introduction.pdf?v=ee661badf6e4')
    updated = updated.replace("/assets/resume.pdf?v=20261209-documents", "/assets/resume.pdf?v=96fbf055d44b")
    if path.as_posix().endswith('/a/about/index.html'):
        updated = re.sub(r'<div class="document-action-group">(<a\b[^>]*data-document="(?:이력서|자기소개서)"[^>]*>.*?</a>)<a\b[^>]*class="document-file-download"[^>]*>.*?</a></div>', r'\1', updated)
        updated = re.sub(r'<style id="document-download-actions">.*?</style>', '', updated)
        if 'class="document-save"' not in updated:
            updated = updated.replace('<button class="document-close"', '<a class="document-save" href="#" download aria-label="현재 문서 PDF 다운로드">PDF 다운로드</a><button class="document-close"', 1)
        style = '<style id="document-download-actions">.document-save{font-size:.875rem;line-height:1.5;border-bottom:1px solid var(--line);padding:8px 0;white-space:nowrap;color:var(--ink)}.document-save:hover,.document-save:focus-visible{color:var(--accent,#3c51c8);border-color:currentColor}@media(max-width:680px){.document-bar .document-save{order:4;font-size:.8125rem}.document-bar .document-new-tab{order:3}.document-bar .document-close{order:2}}</style>'
        updated = updated.replace('</head>', style + '</head>', 1)
        updated = re.sub(r'(/a/app\.js)(?:\?[^"\']*)?', r'\1?v=20261209-viewer-download', updated)
    if updated != text:
        path.write_text(updated, encoding='utf-8')

app = site / 'a' / 'app.js'
text = app.read_text(encoding='utf-8')
if "const save = dialog.querySelector('.document-save');" not in text:
    old = "    const newTab = dialog.querySelector('.document-new-tab');"
    assert text.count(old) == 1, 'ABOUT document viewer changed'
    text = text.replace(old, old + "\n    const save = dialog.querySelector('.document-save');", 1)
    old = '    newTab.href = path;'
    assert text.count(old) == 1, 'ABOUT document viewer changed'
    text = text.replace(old, old + "\n    if (save) {\n      save.href = path;\n      save.download = displayTitle === '이력서' ? '문지훈_이력서.pdf' : '문지훈_자기소개서.pdf';\n      save.setAttribute('aria-label', displayTitle + ' PDF 다운로드');\n    }", 1)
    app.write_text(text, encoding='utf-8')
