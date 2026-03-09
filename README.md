# anabelle

웹사이트의 HTML과 정적 리소스(CSS/JS/이미지)를 로컬로 복제하는 간단한 파이썬 프로그램입니다.

## 사용법

```bash
python3 website_copier.py https://example.com -o cloned_example
```

실행 후 `cloned_example/index.html` 파일을 브라우저로 열면 복제된 페이지를 확인할 수 있습니다.

## 참고

- 별도 패키지 설치 없이 Python 3 표준 라이브러리만 사용합니다.
- 단일 페이지 기준으로 동작합니다.
- 링크된 CSS/JS/이미지만 내려받아 경로를 치환합니다.
- 사이트의 이용약관, 저작권, robots 정책을 준수해서 사용하세요.
