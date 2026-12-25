import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def _s(key, default=""):
    return (os.getenv(key) or default).strip()


def _b(key, default):
    v = os.getenv(key)
    return default if v is None or not v.strip() else v.strip().lower() in ("1", "true", "yes", "on")


def _f(key, default):
    try:
        return float(os.getenv(key, default))
    except ValueError:
        return float(default)


def _i(key, default):
    try:
        return int(float(os.getenv(key, default)))
    except ValueError:
        return int(default)


def _list(key, default=""):
    return [x.strip().upper() for x in _s(key, default).split(",") if x.strip()]


ALPACA_API_KEY = _s("ALPACA_API_KEY")
ALPACA_SECRET_KEY = _s("ALPACA_SECRET_KEY")
ALPACA_PAPER = _b("ALPACA_PAPER", True)
# Second lock for real money: BOTH ALPACA_PAPER=false AND this must be set.
ALLOW_LIVE = _b("I_UNDERSTAND_LIVE_TRADING_RISK", False)

DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "market.db"
LIBRARY_DIR = ROOT / "library"
REPORTS_DIR = ROOT / "reports"
LOG_DIR = ROOT / "logs"
STATE_DIR = ROOT / "state"
KILL_SWITCH = ROOT / "STOP_TRADING"
for _d in (DATA_DIR, LIBRARY_DIR, REPORTS_DIR, LOG_DIR, STATE_DIR):
    _d.mkdir(exist_ok=True)

GROQ_API_KEY = _s("GROQ_API_KEY")
GEMINI_API_KEY = _s("GEMINI_API_KEY")
MISTRAL_API_KEY = _s("MISTRAL_API_KEY")
OPENROUTER_API_KEY = _s("OPENROUTER_API_KEY")
OLLAMA_HOST = _s("OLLAMA_HOST", "http://localhost:11434")
LLM_ENABLED = _b("LLM_ENABLED", True)

LLM_CHAIN_SMART = _s(
    "LLM_CHAIN_SMART",
    "groq:openai/gpt-oss-120b,gemini:gemini-flash-latest,mistral:mistral-medium-latest,"
    "groq:qwen/qwen3.8-27b,openrouter:openai/gpt-oss-120b:free,ollama:qwen3.5:4b,ollama:llama3.2:3b",
)
LLM_CHAIN_FAST = _s(
    "LLM_CHAIN_FAST",
    "groq:openai/gpt-oss-20b,gemini:gemini-flash-lite-latest,mistral:mistral-small-latest,"
    "groq:qwen/qwen3.8-27b,ollama:qwen3.5:4b,ollama:llama3.2:3b",
)
LLM_TRADE_MODE = _s("LLM_TRADE_MODE", "veto").lower()

SEC_USER_AGENT = _s("SEC_USER_AGENT", "StocksBot personal-research contact@example.com")
EXCLUDE_SYMBOLS = set(_list("EXCLUDE_SYMBOLS"))
EXTRA_SYMBOLS = _list("EXTRA_SYMBOLS")
DAY_CORE = _list(
    "DAY_CORE_SYMBOLS",
    "SPY,QQQ,IWM,AAPL,MSFT,NVDA,AMZN,GOOGL,META,AMD,AVGO,NFLX,JPM,BAC,XOM,CVX,"
    "UNH,LLY,COST,WMT,HD,V,MA,CRM,ORCL,ADBE,INTC,MU,QCOM,PLTR,UBER,COIN,SHOP,"
    "SMCI,ARM,DIS,BA,CAT,GS,PYPL",
)
ETFS = ["SPY", "QQQ", "IWM", "DIA", "VTI", "SCHD", "VNQ", "XLK", "XLF", "XLE", "XLV",
        "XLY", "XLP", "XLI", "XLU", "XLB", "XLRE", "XLC", "SMH", "GLD", "TLT"]

RISK_PROFILES = {
    "conservative": dict(risk=0.6, slot=0.8, conv_cap=1.3, daily=0.02, probation=0.35, reserve=0.05, desk_loss=0.75),
    "balanced":     dict(risk=1.0, slot=1.0, conv_cap=1.5, daily=0.03, probation=0.50, reserve=0.02, desk_loss=1.0),
    "aggressive":   dict(risk=2.0, slot=1.6, conv_cap=2.0, daily=0.06, probation=0.75, reserve=0.01, desk_loss=1.5),
}
RISK_PROFILE = _s("RISK_PROFILE", "balanced").lower()
PROFILE = RISK_PROFILES.get(RISK_PROFILE, RISK_PROFILES["balanced"])
ACCOUNT_DAILY_LOSS_PCT = _f("ACCOUNT_DAILY_LOSS_PCT", PROFILE["daily"])
CASH_RESERVE_PCT = _f("CASH_RESERVE_PCT", PROFILE["reserve"])          # never spend the last bit of cash
PROBATION_TRADING = _b("PROBATION_TRADING", True)
PROBATION_SIZE = _f("PROBATION_SIZE", PROFILE["probation"])
PDT_EQUITY = 25_000.0
PDT_BUFFER = _f("PDT_BUFFER", 0.02)
SMALL_ACCOUNT_MAX_POSITIONS = {"day": _i("SMALL_MAX_POSITIONS_DAY", 2), "swing": _i("SMALL_MAX_POSITIONS_SWING", 5),
                               "long": _i("SMALL_MAX_POSITIONS_LONG", 6)}
AUTO_REALLOCATE = _b("AUTO_REALLOCATE", True)
REALLOCATE_STEP = _f("REALLOCATE_STEP", 0.05)
MAX_NEW_PER_DAY = {"long": _i("MAX_NEW_PER_DAY_LONG", 2)}
REPORT_TIMES_ET = _s("REPORT_TIMES_ET", "00:30,08:30,16:30")


@dataclass
class Desk:
    name: str
    title: str
    timeframe: str
    sleeve: float
    sleeve_min: float
    sleeve_max: float
    max_positions: int
    risk_per_trade: float
    daily_loss_pct: float
    cost_per_side: float
    hold_range: tuple
    stop_range: tuple
    target_range: tuple
    min_stop: float         # floors so a stop is never inside the noise
    path_len: int
    path_step: int
    decision_step: int
    history_days: int
    train_symbols: int
    min_trades: int
    evolve_cooldown_min: int
    periods_per_year: int = 252
    bench: str = "SPY"
    close_targets: bool = False
    holdout_frac: float = 0.25
    test_frac: float = 0.0
    robust_blocks: int = 1
    hidden: int = 8
    max_stop: float = 0.5


DESKS = {
    "day": Desk(
        name="day", title="Day trading", timeframe="15Min",
        sleeve=_f("SLEEVE_DAY", 0.20), sleeve_min=0.15, sleeve_max=0.60,
        max_positions=_i("MAX_POSITIONS_DAY", 5), risk_per_trade=0.005, daily_loss_pct=0.04,
        cost_per_side=0.0005, hold_range=(2, 26), stop_range=(0.5, 4.0), target_range=(0.5, 8.0),
        min_stop=0.004, path_len=26, path_step=1, decision_step=1,
        history_days=_i("DAY_HISTORY_DAYS", 120), train_symbols=60, min_trades=60,
        evolve_cooldown_min=15,
    ),
    "swing": Desk(
        name="swing", title="Swing trading", timeframe="1Day",
        sleeve=_f("SLEEVE_SWING", 0.35), sleeve_min=0.10, sleeve_max=0.40,
        max_positions=_i("MAX_POSITIONS_SWING", 8), risk_per_trade=0.0075, daily_loss_pct=0.05,
        cost_per_side=0.0005, hold_range=(2, 20), stop_range=(1.0, 5.0), target_range=(1.0, 10.0),
        min_stop=0.015, path_len=20, path_step=1, decision_step=1,
        history_days=_i("SWING_HISTORY_DAYS", 1100), train_symbols=700, min_trades=80,
        evolve_cooldown_min=45,
    ),
    "long": Desk(
        name="long", title="Long-term investing", timeframe="1Day",
        sleeve=_f("SLEEVE_LONG", 0.45), sleeve_min=0.25, sleeve_max=0.60,
        max_positions=_i("MAX_POSITIONS_LONG", 12), risk_per_trade=_f("RISK_PER_TRADE_LONG", 0.0125), daily_loss_pct=0.08,
        cost_per_side=0.0005, hold_range=(4, 50), stop_range=(3.0, 15.0), target_range=(4.0, 40.0),
        min_stop=0.06, path_len=50, path_step=5, decision_step=5,
        history_days=_i("LONG_HISTORY_DAYS", 2200), train_symbols=700, min_trades=60,
        evolve_cooldown_min=180,
        max_stop=_f("MAX_STOP_LONG", 0.15),   # a real safety net: never let a position fall more than 15%
        robust_blocks=3,
    ),
}
MAX_PER_SECTOR = {"swing": _i("MAX_PER_SECTOR_SWING", 3), "long": _i("MAX_PER_SECTOR_LONG", 3)}
LAB_PRIORITY = _list("LAB_PRIORITY", "day,long,swing")
TRAIN_EVERY_MIN = {"day": _i("TRAIN_EVERY_MIN_DAY", 30), "long": _i("TRAIN_EVERY_MIN_LONG", 60),
                   "swing": _i("TRAIN_EVERY_MIN_SWING", 180)}
RUN_SIZE = {"day": (32, 20), "long": (48, 25), "swing": (32, 15)}
PROMOTE_MARGIN = _f("PROMOTE_MARGIN", 0.10)
DAY_CLOSE_ALL_MIN = 950
LAB_WORKERS = _i("LAB_WORKERS", max(1, min(6, (os.cpu_count() or 2) - 4)))


def validate():
    if not ALPACA_API_KEY or not ALPACA_SECRET_KEY:
        raise SystemExit("Missing ALPACA_API_KEY / ALPACA_SECRET_KEY in .env")
    if not ALPACA_PAPER and not ALLOW_LIVE:
        raise SystemExit(
            "ALPACA_PAPER=false but I_UNDERSTAND_LIVE_TRADING_RISK is not true. "
            "Refusing to trade real money. Stay on paper until results are proven."
        )
