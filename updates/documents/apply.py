"""Publish approved documents and expose view/download actions on ABOUT."""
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
    if path.as_posix().endswith('/a/about/index.html') and 'document-file-download' not in updated:
        def actions(match):
            anchor = match[0]
            name = 'resume' if '/resume.pdf' in anchor else 'introduction'
            title = '이력서' if name == 'resume' else '자기소개서'
            url = re.search(r'href="([^"]+)"', anchor)[1]
            return '<div class="document-action-group">' + anchor + f'<a class="document-file-download" href="{url}" download="문지훈_{title}.pdf" aria-label="{title} PDF 다운로드">{title} 다운로드</a></div>'
        updated = re.sub(r'<a\b[^>]*data-document="(?:이력서|자기소개서)"[^>]*>.*?</a>', actions, updated)
        style = '<style id="document-download-actions">.document-action-group{display:flex;flex-direction:column;align-items:center;gap:10px}.document-action-group>.button{width:100%}.document-file-download{font-size:1rem;line-height:1.5;text-decoration:underline;text-underline-offset:4px;color:var(--muted);padding:4px 8px}.document-file-download:hover,.document-file-download:focus-visible{color:var(--accent,#3c51c8)}.document-section .button-row{align-items:flex-start}</style>'
        updated = updated.replace('</head>', style + '</head>')
    if updated != text:
        path.write_text(updated, encoding='utf-8')
