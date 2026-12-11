# 하루훈련

### 👉 [앱 열기: shjw1021.github.io/haru25](https://shjw1021.github.io/haru25/)

<img src="icons/icon-192.png" width="96" alt="하루훈련 아이콘">

기억력, 어휘·문장, 한문, 기초 상식을 매일 조금씩 훈련하는 설치형 웹앱(PWA)입니다.
GitHub Pages로 배포하며, 휴대폰 브라우저에서 열고 「홈 화면에 추가」하면 앱처럼 실행됩니다. 한 번 열면 오프라인에서도 열립니다.

## 구성

| 탭 | 앱 파일 | 원본(Claude 아티팩트) |
| --- | --- | --- |
| 기억력 훈련장 | `apps/memory.html` | https://claude.ai/artifact/VLMqkA4g2tVXn61vaCCGon |
| 어휘·문장 훈련장 | `apps/words.html` | https://claude.ai/artifact/WvrhvwPqRfEuAQbgZGFiX7 |
| 한문 훈련장 | `apps/hanmun.html` | https://claude.ai/artifact/EAq86u1pb8CuQFGPBZXfXy |
| 기초 상식 퀴즈 | `apps/quiz.html` | https://claude.ai/artifact/6JstEchmERPYj53wUx4K6T |

- `index.html` 앱 셸: 오늘의 학습, 훈련장 목록, 아래 탭
- `src/` 아티팩트에서 가져온 원본 HTML
- `build.py` 원본을 앱 페이지로 변환(링크를 앱 탭으로 바꾸고 `version.json`, 캐시 이름 갱신)
- `sw.js`, `manifest.webmanifest`, `icons/` 설치·오프라인 설정

## 업데이트 흐름

콘텐츠의 원본은 Claude 아티팩트입니다. Claude가 아티팩트를 고치면 아래 순서로 앱에 반영합니다.

1. 각 아티팩트를 읽어 `src/<id>.html`에 그대로 저장
2. `python3 build.py`
3. 바뀐 파일을 커밋하고 `main`에 푸시 → GitHub Pages가 1~2분 안에 다시 배포

매일 밤 예약 작업이 이 과정을 자동으로 실행합니다. 앱의 페이지는 네트워크를 먼저 확인하므로, 다음에 앱을 열 때 새 내용이 보입니다.

## 참고

- 어휘·문장 훈련장의 「Claude에게 첨삭 받기」는 claude.ai 안에서만 작동합니다. 앱에서는 자가 점검표와 기록 저장을 씁니다.
- 학습 기록은 각 기기의 브라우저에 저장됩니다. 앱의 기록과 claude.ai 아티팩트의 기록은 서로 별개입니다.
