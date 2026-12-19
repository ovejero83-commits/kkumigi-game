# 꾸미기 놀이터 안드로이드 앱 (구글 플레이용)

웹 게임(`index.html`)을 WebView 앱으로 감싼 것입니다. 인터넷 없이 동작합니다.

- 패키지 이름: `io.github.ovejero83commits.kkumigi` (플레이에 올린 뒤에는 바꿀 수 없음)
- minSdk 29 (안드로이드 10 이상), targetSdk 36
- 앱 전용 변경: 글꼴 내장, '다른 폰에 설치' 버튼 숨김, '사진첩에 저장' 버튼 추가, 뒤로가기 버튼 처리

## 게임을 고친 뒤 새 버전 만들기
1. 맨 위 `index.html`을 고친다.
2. `python3 android/tools/make_app_html.py Jua-Regular.ttf` 로 `assets/index.html`과 글꼴을 다시 만든다.
3. `android/app/build.gradle`의 `versionCode`를 1 올리고 `versionName`도 바꾼다.
4. push 하면 GitHub Actions(`Android AAB`)가 서명 전 AAB를 만들어 초안(Draft) 릴리스에 붙인다.
5. 업로드 키로 서명: `jarsigner -keystore kkumigi-upload.jks -sigalg SHA256withRSA -digestalg SHA-256 app-release.aab upload`
6. Play Console에 올린다.

업로드 키(`*.jks`)는 저장소에 올리지 않습니다.
