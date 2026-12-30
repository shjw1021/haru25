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
}

SKELETON_HEAD = ('<!doctype html><html lang="ko"><head><meta charset="utf-8">'
                 '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
                 '<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);'
                 'padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font:14px -apple-system,'
                 'BlinkMacSystemFont,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>'
                 '</head><body>\n')
SKELETON_TAIL = '\n</body></html>\n'


# 각 훈련장 맨 위에 붙이는 일러스트 머리말 (앱 전용). 색은 theme.css 의 [data-app] 이 정한다.
HERO = {
    "memory": ("기억력 훈련장", "말랑말랑 기억력", ""),
    "words":  ("어휘·문장 훈련장", "또박또박 말과 글", ""),
    "hanmun": ("한문 훈련장", "한 글자씩 콕콕", ""),
    "quiz":   ("기초 상식 퀴즈", "매일 한 턴 상식", ""),
}
ILLU = json.loads((ROOT / 'icons' / 'illu.json').read_text(encoding='utf-8'))


# 셸의 야간 모드 버튼(haru25-theme: dark/light/없음)을 iframe 안 페이지에도 적용한다.
# 각 페이지의 prefers-color-scheme 미디어 규칙을 켜거나 꺼서 시스템 설정 대신 고른 모드를 따르게 한다.
THEME_JS = ('<script id="haru-theme-js">(function(){const O=new WeakMap();'
  'function walk(rs,t){for(const r of rs){if(r.media&&r.cssRules){if(!O.has(r))O.set(r,r.media.mediaText);const o=O.get(r);'
  'const d=/prefers-color-scheme:\\s*dark/.test(o),l=/prefers-color-scheme:\\s*light/.test(o);'
  'if(d||l){let v=o;if(t){const on=(d&&t==="dark")||(l&&t==="light");v=on?o.replace(/\\(prefers-color-scheme:\\s*(dark|light)\\)/g,"all"):"not all"}'
  'if(r.media.mediaText!==v)r.media.mediaText=v}walk(r.cssRules,t)}}}'
  'function apply(){let t=null;try{t=localStorage.getItem("haru25-theme")}catch(e){}if(t!=="dark"&&t!=="light")t=null;'
  'for(const sh of document.styleSheets){let rs;try{rs=sh.cssRules}catch(e){continue}walk(rs,t)}'
  'document.documentElement.dataset.theme=t||""}'
  'apply();addEventListener("storage",e=>{if(e.key==="haru25-theme")apply()});addEventListener("load",apply)})();</script>')


# 학습 시간 기록: 화면이 보이고 최근 90초 안에 누르거나 입력했으면 5초씩 더한다.
# haru25-time-YYYY-MM-DD = {memory: 초, words: 초, ...}. 앱 홈이 이 값을 모아 하루 총 학습 시간을 보여 준다.
TIME_JS = ('<script id="haru-time-js">(function(){const APP=document.documentElement.dataset.app||"etc";let last=Date.now();'
  '["pointerdown","keydown","touchstart","wheel","input"].forEach(e=>addEventListener(e,()=>{last=Date.now()},{passive:true,capture:true}));'
  'const key=()=>{const d=new Date();return "haru25-time-"+d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0")};'
  'const get=()=>{try{return JSON.parse(localStorage.getItem(key())||"{}")||{}}catch(e){return {}}};'
  'function paint(){const el=document.getElementById("haru-time");if(el)el.textContent="오늘 "+Math.floor((get()[APP]||0)/60)+"분"}'
  'function tick(){let hid=false;try{hid=!!(window.frameElement&&window.frameElement.hidden)}catch(e){}'
  'if(document.visibilityState!=="visible"||hid||Date.now()-last>90000)return;const o=get();o[APP]=(o[APP]||0)+5;try{localStorage.setItem(key(),JSON.stringify(o))}catch(e){}paint()}'
  'setInterval(tick,5000);paint()})();</script>')


def hero(app_id: str) -> str:
    name = {"memory": "기억력", "words": "어휘·문장", "hanmun": "한문", "quiz": "상식 퀴즈"}.get(app_id, HERO[app_id][0])
    return (f'<div class="app-hero" role="banner"><h1>{name}</h1>'
            '<span class="tm" id="haru-time">오늘 0분</span></div>')


A0, A1 = '<!--haru-art-->', '<!--/haru-art-->'   # 덧입힌 부분 표시. 다시 만들 때 먼저 지운다.


def strip(html: str) -> str:
    """아티팩트에 덧입혀 둔 테마·머리말을 걷어 내 원본으로 되돌린다 (동기화로 src/에 섞여 들어와도 안전하게)."""
    html = re.sub(re.escape(A0) + r'.*?' + re.escape(A1), '', html, flags=re.S)
    return re.sub(r'(<html\b[^>]*?) data-app="[a-z]+"', r'\1', html, count=1)


def dress(html: str, app_id: str, fonts: str, extra: str = '', home: str = '') -> str:
    """공통 테마(theme.css)와 큰 제목 머리말을 페이지에 입힌다."""
    css = re.sub(r'@import url\([^)]*\);\s*', '', (ROOT / 'theme.css').read_text(encoding='utf-8'))
    pager = '<script id="haru-pager">' + (ROOT / 'pager.js').read_text(encoding='utf-8') + '</script>'
    tag = A0 + fonts + '<style id="haru-theme">' + css + '</style>' + extra + TIME_JS + pager + A1
    i = html.lower().rfind('</body>')
    html = html[:i] + tag + html[i:] if i >= 0 else html + tag
    if app_id:
        html = re.sub(r'<html\b', f'<html data-app="{app_id}"', html, count=1)
        m = re.search(r'<body[^>]*>', html)
        if m:
            html = html[:m.end()] + A0 + home + hero(app_id) + A1 + html[m.end():]
    return html


def convert(html: str, app_id: str = '') -> str:
    """앱(apps/)용: 테마 + 야간 모드 연동 + 다른 훈련장 링크를 앱 탭으로."""
    html = strip(html.strip())
    if not html.lower().startswith('<!doctype'):
        html = SKELETON_HEAD + html + SKELETON_TAIL
    # 앱 안에서는 맨 위·아래 여백을 셸이 처리하므로 안쪽 페이지의 safe-area 여백을 없앤다
    html = html.replace('padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)', 'padding:0')
    fonts = ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
             '')
    html = dress(html, app_id, fonts, THEME_JS)
    for _id, url in APPS.items():
        html = re.sub(r'href="' + re.escape(url) + r'"(\s+target="_blank")?(\s+rel="noopener")?',
                      f'href="../index.html#{_id}" target="_top"', html)
    return html


def artifact(html: str, app_id: str) -> str:
    """claude.ai 아티팩트용: 같은 테마와 머리말(허용된 글꼴 주소만 씀). 링크는 그대로 둔다."""
    html = strip(html.strip())
    fonts = ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
             '')
    # claude.ai에서는 훈련장마다 따로 열리므로, 맨 위에 「하루훈련」 홈으로 가는 링크를 둔다 (앱은 위쪽 뒤로 버튼·아래 탭이 있음)
    home = ('<nav class="home-link"><a href="https://claude.ai/artifact/XJe7bjeRVLV78ZQJ9819KQ" target="_blank" rel="noopener">'
            '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>하루훈련</a></nav>')
    return dress(html, app_id, fonts, home=home)


def main():
    (ROOT / 'apps').mkdir(exist_ok=True)
    built = []
    for app_id in APPS:
        src = ROOT / 'src' / f'{app_id}.html'
        if not src.exists():
            print(f'건너뜀: {src.name} 없음')
            continue
        raw = src.read_text(encoding='utf-8')
        (ROOT / 'apps' / f'{app_id}.html').write_text(convert(raw, app_id), encoding='utf-8')
        (ROOT / 'art').mkdir(exist_ok=True)
        (ROOT / 'art' / f'{app_id}.html').write_text(artifact(raw, app_id), encoding='utf-8')  # 아티팩트에 올릴 판
        built.append(app_id)
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
    (ROOT / 'version.json').write_text(json.dumps({'updated': today, 'apps': built}, ensure_ascii=False) + '\n', encoding='utf-8')
    # 서비스 워커 캐시 이름을 날짜로 바꿔 새 콘텐츠가 확실히 반영되게 한다
    sw = ROOT / 'sw.js'
    sw.write_text(re.sub(r"const CACHE = 'haru25-[^']*';", f"const CACHE = 'haru25-{today}-{datetime.datetime.now().strftime('%H%M')}';", sw.read_text(encoding='utf-8')), encoding='utf-8')
    print('만든 페이지:', ', '.join(built), '/ 날짜', today)


if __name__ == '__main__':
    main()
