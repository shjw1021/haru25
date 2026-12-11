# 시험 던전 (앱)

강의 파일 하나가 보스 하나인 시험 대비 게임. **앱 열기: https://shjw1021.github.io/haru25/dungeon/** (휴대폰에서 열고 「홈 화면에 추가」하면 별도 앱으로 설치됨)

- 원본: Claude 아티팩트 https://claude.ai/artifact/SPA3sC4wfucHgCsEY728or — AI 기능(문제 생성·심화 해설·기억 고리·Drive 동기화)은 여기서 작동
- 앱 안의 💬 버튼: 시험 던전 Claude 채팅방 열기 · Claude 버전 열기 · 수정 요청 보내기
- 문제를 푼 뒤 「💬 Claude에게 묻기」: 문제·보기·정답·내 답·해설을 담은 새 Claude 대화를 연다
- 기록(XP·도감·복습)은 기기 브라우저에 저장된다

## 업데이트
1. Claude 채팅에서 아티팩트를 수정
2. 아티팩트 index.html → `dungeon/src/dungeon.html`, 새 이미지 → `dungeon/img/`
3. `cd dungeon && python3 build.py` (공개 저장소라 이름·학번이 자동으로 지워짐)
4. 커밋·푸시 — 매일 밤 9:43 자동 동기화 작업이 대신한다
