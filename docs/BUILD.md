# 재빌드

준비물: Python 3(numpy, Pillow, capstone, keystone-engine), 원본 ISO, 나눔스퀘어네오·서울한강체 글꼴, xdelta3. 작업 폴더의 상위 폴더에 원본 ISO와 글꼴을 둔다.

```powershell
python tools/build.py          # 글자 그림을 모두 다시 그려 (한글).iso 생성
python tools/verify.py         # ISO를 되읽어 색인·압축·바꾸지 않은 파일을 검사
python tools/widescreen.py     # PCSX2 와이드 패치 생성
python tools/hashes.py         # xdelta 생성(압축 없음)과 해시 기록
```

공개본은 도구 안의 일본어 낱말을 `〈원문〉`으로 가리고, 번역(`translation/`)도 원문 없이 번호와 한국어만 남겼다. 그래서 이 저장소만으로는 바로 빌드되지 않으며, 제작 방법을 살펴보기 위한 자료다.
