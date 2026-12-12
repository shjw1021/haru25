"""시험 던전 앱 빌드: src/dungeon.html(Claude 아티팩트 원본) → index.html(앱).

사용: python3 build.py   (haru25/dungeon 폴더에서)
- 공개 저장소이므로 이름·학번·다른 학생 이름을 src와 index.html 모두에서 지운다.
- PWA 설정(manifest, 아이콘, 서비스 워커)과 Claude 연결 버튼(claude-link.js)을 넣는다.
"""
import datetime, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent
ARTIFACT = "https://claude.ai/artifact/SPA3sC4wfucHgCsEY728or"
CHAT = "https://claude.ai/code/session_01Mxqcg6yCZKdJ7tbWg5WnDz"   # 앱을 만들고 고치는 Claude 채팅방

SCRUB = [
    (r'\*{0,2}(Jiwoo Kang,?\s*20221340\d\d|20221340\d\d\s*Jiwoo Kang)\*{0,2}', '(이름·학번 생략)'),
    (r'20221340\d\d', '(학번)'),
    (r'Jiwoo Kang|Kang Jiwoo|JIWOO KANG|Jiwoo', '(이름)'),
    (r'_강지우', ''), (r'강지우', '(이름)'),
    (r'Doohyeo?n?g[ _]?Lee|Doohyeo?n?g', '(동료)'), (r'이두형|박도영', '(동료)'),
]

HEAD = ('<link rel="manifest" href="manifest.webmanifest?v=2"><meta name="theme-color" content="#fff3c9">'
        '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-title" content="시험 던전"><title>시험 던전</title>'
        '<link rel="apple-touch-icon" href="icons/apple-touch-icon-v2.png"><link rel="icon" href="icons/favicon-64-v2.png" sizes="64x64"><link rel="icon" href="icons/icon-192-v2.png" sizes="192x192">')


def scrub(s):
    for pat, rep in SCRUB:
        s = re.sub(pat, rep, s)
    return s


def main():
    src = ROOT / 'src' / 'dungeon.html'
    clean = scrub(src.read_text(encoding='utf-8'))
    src.write_text(clean, encoding='utf-8')
    link = (ROOT / 'claude-link.js').read_text(encoding='utf-8').replace('__CHAT__', CHAT).replace('__ART__', ARTIFACT)
    tail = ("<script>" + link + "</script>"
            "<script>if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js')</script>")
    html = re.sub(r'<title>.*?</title>', '', clean, flags=re.S)
    i = html.lower().find('</head>'); html = html[:i] + HEAD + html[i:]
    i = html.lower().rfind('</body>'); html = html[:i] + tail + html[i:]
    (ROOT / 'index.html').write_text(html, encoding='utf-8')
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
    imgs = sorted('img/' + p.name for p in (ROOT / 'img').glob('*'))
    sw = (ROOT / 'sw.template.js').read_text(encoding='utf-8')
    (ROOT / 'sw.js').write_text(sw.replace('__CACHE__', 'dungeon-' + today).replace('__IMGS__', json.dumps(imgs)), encoding='utf-8')
    (ROOT / 'version.json').write_text(json.dumps({'updated': today}) + '\n', encoding='utf-8')
    print('index.html', len(html), 'bytes ·', len(imgs), 'images ·', today)


if __name__ == '__main__':
    main()
