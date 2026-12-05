# tallCheck 온라인 도움말

게시 주소는 https://jjmobileapps.github.io/docs/TallCheck/help/ 입니다.
GitHub Pages는 `JJMobileApps/docs`의 `main` 브랜치 루트에서 정적 파일을 게시합니다.

한국어는 기존 루트 주소를 사용합니다. 나머지는 `en/`, `ja/`, `zh-Hans/`, `zh-Hant/`, `de/`, `es/`, `fr/`, `hi/`, `id/`, `pt-BR/`, `ru/`에서 제공합니다. 앱은 Android의 현재 앱 언어로 URL을 선택하며, 번역 리소스가 없는 언어는 영어판을 엽니다. 웹의 언어 메뉴는 현재 주제를 선택한 언어로 엽니다.

각 언어는 같은 다섯 페이지를 유지합니다.

- `index.html`은 시작하기와 아이·기록 등록을 안내합니다.
- `prepare.html`은 용지와 마커 준비, 렌즈 거리, 수평 원점, 기준 측정과 원거리 마커 보정을 안내합니다.
- `measure.html`은 벽을 이용하거나 벽 없이 키를 측정하는 두 가지 방법을 안내합니다.
- `photo.html`은 인식 모델 준비부터 사진 편집, 자르기, 검토와 저장까지 안내합니다.
- `faq.html`은 측정 오차, 업데이트, 프리미엄과 백업 질문을 다룹니다.

`assets/`의 공용 안내 그림에는 언어별 문장이 들어 있지 않습니다. 그림 설명과 대체 텍스트는 각 HTML 문서에서 번역합니다. 주제 파일명과 문단 링크의 ID는 언어 간 동일하게 유지하세요. 문서를 수정할 때 언어 메뉴, `hreflang`, 앱의 `help_online_url` 도착 주소도 확인하세요.

저장소 루트에서 `python -m http.server 8129`를 실행하면 `/TallCheck/help/` 경로에서 미리 볼 수 있습니다.
