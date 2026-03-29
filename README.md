# Money Ledger

Streamlit으로 만든 간단한 용돈 기입장 앱입니다. 날짜, 항목, 금액, 카테고리를 입력하면 SQLite DB에 저장되고, 저장된 내역을 표와 파이차트로 확인할 수 있습니다.

## 실행 방법

1. 패키지를 설치합니다.

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. 앱을 실행합니다.

   ```powershell
   streamlit run app.py
   ```

## 주요 기능

- 달력 UI로 날짜 선택
- 항목, 금액, 카테고리 입력 후 SQLite 저장
- 저장된 내역 표 조회
- 카테고리별 지출 비중 파이차트 표시
- 사이드바에서 날짜 범위 필터링

## 데이터 저장 위치

- DB 파일: `data/ledger.db`

앱을 실행하면 `data/ledger.db`가 자동 생성됩니다.

## Streamlit Community Cloud 주의사항

Streamlit Community Cloud에서 SQLite 파일은 서버 재시작/재배포 시 초기화될 수 있어 영구 저장소로는 적합하지 않습니다.

실서비스로 데이터 보존이 필요하면 외부 DB를 권장합니다.

- Supabase (PostgreSQL)
- Neon (PostgreSQL)
- PlanetScale (MySQL)