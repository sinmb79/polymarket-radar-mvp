# Polymarket Radar MVP

## 설정 (API 키)

Polymarket API 키는 아래 페이지에서 발급받을 수 있습니다:

**👉 https://docs.polymarket.com/#authentication**

API 키 없이도 공개 데이터(시장 목록, 거래량 등)를 조회할 수 있습니다.
API 키를 입력하면 더 많은 기능을 사용할 수 있습니다.

처음 실행 시 API 키 입력 여부를 묻는 메시지가 표시됩니다.
입력한 API 키는 스크립트 폴더의 `.polyradar_config.json`에 저장되어 다음 실행 시 재사용됩니다.

> ⚠️ **보안 주의**: `.polyradar_config.json`에는 API 키가 평문으로 저장됩니다.
> 공용 컴퓨터에서는 저장하지 않거나, 사용 후 파일을 삭제하세요.
> 이 파일은 `.gitignore`에 포함되어 있어 Git에 커밋되지 않습니다.

## Files
- `polyradar_mvp.py`: active market scoring + hot market detection
- `run_polyradar_loop.ps1`: 5-minute loop runner (no hardcoded paths)
- `polyradar_dashboard.py`: local dashboard (`http://127.0.0.1:8766`)

## Run
```powershell
python .\polyradar_mvp.py
powershell -File .\run_polyradar_loop.ps1
python .\polyradar_dashboard.py
```

Radar outputs are saved under `./runtime/polyradar/` so data can be validated later.
