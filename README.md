# Polymarket Radar MVP

## Files
- `polyradar_mvp.py`: active market scoring + hot market detection
- `run_polyradar_loop.ps1`: 5-minute loop runner
- `polyradar_dashboard.py`: local dashboard (`http://127.0.0.1:8766`)

## Run
```powershell
python .\polyradar_mvp.py
powershell -File .\run_polyradar_loop.ps1
python .\polyradar_dashboard.py
```

Radar outputs are saved under `./runtime/polyradar/` so data can be validated later.
