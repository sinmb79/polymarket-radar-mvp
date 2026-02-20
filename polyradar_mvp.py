import json
import time
from pathlib import Path
import requests

OUT_DIR = Path(r"C:\Users\sinmb\.openclaw\workspace\runtime\polyradar")
STATE_FILE = OUT_DIR / "state.json"
REPORT_FILE = OUT_DIR / "latest_report.json"

GAMMA = "https://gamma-api.polymarket.com/markets"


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
    # high vol + decent liquidity + narrow spread preferred
    return (v ** 0.5) * (1 + min(liq / 100000, 2.0)) * max(0.2, (0.03 - min(spread, 0.03)) / 0.03)


def fetch_markets(limit=300):
    params = {
        "active": "true",
        "closed": "false",
        "limit": str(limit),
    }
    r = requests.get(GAMMA, params=params, timeout=25)
    r.raise_for_status()
    data = r.json()
    return data if isinstance(data, list) else []


def run_once():
    state = load_state()
    seen = state.get("seen", {})

    markets = fetch_markets()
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

    out = {
        "ts": int(time.time()),
        "top": top,
        "hot": hot,
        "count": len(rows),
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    state["seen"] = seen
    save_state(state)
    print(json.dumps({"ok": True, "count": len(rows), "hot": len(hot), "report": str(REPORT_FILE)}))


if __name__ == "__main__":
    run_once()
