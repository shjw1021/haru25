"""src/ 의 아티팩트 원본을 앱용 apps/ 페이지로 바꾼다.

사용: python3 build.py
- src/<id>.html : Claude 아티팩트에서 그대로 가져온 HTML (Artifact read 결과)
- apps/<id>.html : 앱이 실제로 여는 파일 (이 스크립트가 만든다)
- version.json   : 마지막 동기화 날짜
"""
import datetime, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent

# 아티팩트 주소 → 앱 안의 탭 이름. 새 훈련장을 추가하면 여기와 index.html의 APPS에 함께 넣는다.
APPS = {
    "memory": "https://claude.ai/artifact/VLMqkA4g2tVXn61vaCCGon",
    "words":  "https://claude.ai/artifact/WvrhvwPqRfEuAQbgZGFiX7",
    "hanmun": "https://claude.ai/artifact/EAq86u1pb8CuQFGPBZXfXy",
    "quiz":   "https://claude.ai/artifact/6JstEchmERPYj53wUx4K6T",
    "dungeon": "https://claude.ai/artifact/SPA3sC4wfucHgCsEY728or",
}

# 자체 디자인을 그대로 쓰는 페이지 (공통 테마를 덮어쓰지 않음)
NO_THEME = {"dungeon"}

# 공개 저장소이므로 개인 식별 정보는 빌드할 때 지운다
SCRUB = [
    (r'\*{0,2}Jiwoo Kang,?\s*2022134012\*{0,2}', '(이름·학번 생략)'),
    (r'2022134012', '(학번)'),
    (r'Jiwoo Kang|Kang Jiwoo|JIWOO KANG', '(이름)'),
    (r'_강지우', ''),
    (r'강지우', '(이름)'),
]

# 앱 안에서 AI 기능(문제 생성·심화 해설·Drive 읽기)은 claude.ai에서만 작동한다는 안내
AI_NOTE = ('<a id="haru-ai-note" href="{url}" target="_blank" rel="noopener" '
           'style="position:fixed;right:10px;bottom:10px;z-index:9999;font:600 11px -apple-system,sans-serif;'
           'padding:6px 10px;border-radius:999px;background:#efeafd;color:#5b51b8;text-decoration:none;'
           'box-shadow:0 2px 8px rgba(80,70,160,.15)">✨ AI 기능은 Claude에서 열기 ↗</a>')

SKELETON_HEAD = ('<!doctype html><html lang="ko"><head><meta charset="utf-8">'
                 '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
                 '<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);'
                 'padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font:14px -apple-system,'
                 'BlinkMacSystemFont,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>'
                 '</head><body>\n')
SKELETON_TAIL = '\n</body></html>\n'


def convert(html: str, app_id: str = "") -> str:
    html = html.strip()
    for pat, rep in SCRUB:
        html = re.sub(pat, rep, html)
    if not html.lower().startswith('<!doctype'):
        html = SKELETON_HEAD + html + SKELETON_TAIL
    # 앱 안에서는 맨 위·아래 여백을 셸이 처리하므로 안쪽 페이지의 safe-area 여백을 없앤다
    html = html.replace('padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)', 'padding:0')
    # 다른 훈련장으로 가는 링크는 앱 탭으로 바꾼다
    # 앱 공통 테마를 페이지 맨 끝에 넣어 원래 스타일을 덮어쓴다
    if app_id in NO_THEME:
        i = html.lower().rfind('</body>')
        note = AI_NOTE.format(url=APPS[app_id])
        html = html[:i] + note + html[i:] if i >= 0 else html + note
    elif 'href="../theme.css"' not in html:
        i = html.lower().rfind('</body>')
        tag = '<link rel="stylesheet" href="../theme.css">'
        html = html[:i] + tag + html[i:] if i >= 0 else html + tag
    for app_id, url in APPS.items():
        html = re.sub(r'href="' + re.escape(url) + r'"(\s+target="_blank")?(\s+rel="noopener")?',
                      f'href="../index.html#{app_id}" target="_top"', html)
    return html


def main():
    (ROOT / 'apps').mkdir(exist_ok=True)
    built = []
    for app_id in APPS:
        src = ROOT / 'src' / f'{app_id}.html'
        if not src.exists():
            print(f'건너뜀: {src.name} 없음')
            continue
        raw = src.read_text(encoding='utf-8')
        clean = raw
        for pat, rep in SCRUB:
            clean = re.sub(pat, rep, clean)
        if clean != raw:  # 원본 사본에도 개인정보가 남지 않게 한다
            src.write_text(clean, encoding='utf-8')
        (ROOT / 'apps' / f'{app_id}.html').write_text(convert(clean, app_id), encoding='utf-8')
        built.append(app_id)
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
    (ROOT / 'version.json').write_text(json.dumps({'updated': today, 'apps': built}, ensure_ascii=False) + '\n', encoding='utf-8')
    # 서비스 워커 캐시 이름을 날짜로 바꿔 새 콘텐츠가 확실히 반영되게 한다
    sw = ROOT / 'sw.js'
    sw.write_text(re.sub(r"const CACHE = 'haru25-[^']*';", f"const CACHE = 'haru25-{today}';", sw.read_text(encoding='utf-8')), encoding='utf-8')
    print('만든 페이지:', ', '.join(built), '/ 날짜', today)


if __name__ == '__main__':
    main()
