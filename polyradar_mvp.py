import json
import os
import stat
import time
from pathlib import Path
import requests

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "runtime" / "polyradar"
STATE_FILE = OUT_DIR / "state.json"
REPORT_FILE = OUT_DIR / "latest_report.json"
CONFIG_FILE = BASE_DIR / ".polyradar_config.json"

GAMMA = "https://gamma-api.polymarket.com/markets"
API_KEY_DOCS_URL = "https://docs.polymarket.com/#authentication"


def load_config():
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"  [경고] 설정 파일을 읽는 중 오류가 발생했습니다: {e}")
    return {}


def save_config(config):
    CONFIG_FILE.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    # Restrict file permissions to owner-only on Unix systems (no-op on Windows)
    try:
        os.chmod(CONFIG_FILE, stat.S_IRUSR | stat.S_IWUSR)
    except Exception:
        pass


def setup_api_key():
    """Prompt for Polymarket API key at startup and save for reuse."""
    config = load_config()
    api_key = config.get("api_key", "")

    if api_key:
        print("[설정] 저장된 API 키를 사용합니다.")
        use_saved = input("  새 API 키를 입력하시겠습니까? [y/N]: ").strip().lower()
        if use_saved != "y":
            return api_key

    print()
    print("=" * 60)
    print("  Polymarket Radar - API 키 설정")
    print("=" * 60)
    print()
    print("  Polymarket API 키 발급 방법:")
    print(f"  1. 아래 URL에서 Polymarket 계정 연결 후 API 키를 발급받으세요:")
    print(f"     {API_KEY_DOCS_URL}")
    print()
    print("  API 키 없이도 공개 데이터(시장 목록, 거래량 등)는 조회 가능합니다.")
    print("  API 키를 입력하면 더 많은 기능을 사용할 수 있습니다.")
    print()
    api_key = input("  API 키를 입력하세요 (없으면 Enter 키로 건너뜀): ").strip()

    if api_key:
        save_choice = input("  이 API 키를 저장하여 다음에도 재사용하시겠습니까? [Y/n]: ").strip().lower()
        if save_choice != "n":
            config["api_key"] = api_key
            save_config(config)
            print("  API 키가 저장되었습니다.")
    else:
        print("  API 키 없이 공개 데이터만 사용합니다.")

    print()
    return api_key


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"seen": {}}


def save_state(state):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def f(x, d=0.0):
    try:
        return float(x)
    except Exception:
        return d


def radar_score(m):
    v = f(m.get("volume24hr") or m.get("volume24h") or m.get("volume"))
    liq = f(m.get("liquidity") or m.get("liquidityClob"))
    spread = f(m.get("spread"), 0.02)
    return (v ** 0.5) * (1 + min(liq / 100000, 2.0)) * max(0.2, (0.03 - min(spread, 0.03)) / 0.03)


def fetch_markets(limit=300, api_key=""):
    params = {"active": "true", "closed": "false", "limit": str(limit)}
    headers = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    r = requests.get(GAMMA, params=params, headers=headers, timeout=25)
    r.raise_for_status()
    data = r.json()
    return data if isinstance(data, list) else []


def run_once(api_key=""):
    state = load_state()
    seen = state.get("seen", {})

    markets = fetch_markets(api_key=api_key)
    rows = []

    for m in markets:
        mid = str(m.get("id") or m.get("conditionId") or "")
        if not mid:
            continue
        score = radar_score(m)
        vol = f(m.get("volume24hr") or m.get("volume24h") or m.get("volume"))
        liq = f(m.get("liquidity") or m.get("liquidityClob"))
        q = m.get("question") or m.get("title") or "(no-title)"
        slug = m.get("slug") or ""

        prev = seen.get(mid, {})
        prev_score = f(prev.get("score"))
        spike = (score - prev_score) / max(prev_score, 1e-9) if prev_score > 0 else 0.0

        rows.append({
            "id": mid,
            "question": q,
            "slug": slug,
            "volume24h": vol,
            "liquidity": liq,
            "score": round(score, 4),
            "scoreSpike": round(spike, 4),
            "url": f"https://polymarket.com/event/{slug}" if slug else None,
        })

        seen[mid] = {"score": score, "ts": int(time.time())}

    rows.sort(key=lambda x: (x["score"], x["volume24h"]), reverse=True)
    top = rows[:20]
    hot = [r for r in top if r["scoreSpike"] >= 0.25 or r["score"] >= top[0]["score"] * 0.85][:8] if top else []

    out = {"ts": int(time.time()), "top": top, "hot": hot, "count": len(rows)}

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    state["seen"] = seen
    save_state(state)
    print(json.dumps({"ok": True, "count": len(rows), "hot": len(hot), "report": str(REPORT_FILE)}))


if __name__ == "__main__":
    key = setup_api_key()
    run_once(api_key=key)
