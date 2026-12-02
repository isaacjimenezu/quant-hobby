from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import os

from dotenv import load_dotenv
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockQuotesRequest
from alpaca.data.enums import DataFeed

# --- Configuración ---
SYMBOLS = ["SPY", "ONEY"]
NY = ZoneInfo("America/New_York")
START_TIMES = [datetime(2026, 11,25,10,0, tzinfo=NY), datetime(2026, 11,25,14,0, tzinfo=NY),
         datetime(2026, 11,18,10,0, tzinfo=NY),datetime(2026, 11,18,14,0, tzinfo=NY)]

MINUTOS = 5
FEED = DataFeed.SIP

ROOT = next(p for p in Path(__file__).resolve().parents if (p / ".git").exists())

load_dotenv(ROOT / ".env")
key = os.getenv("ALPACA_API_KEY")
secret = os.getenv("ALPACA_SECRET_KEY")
assert key and secret, "No se cargaron las keys: revisa nombres y ubicación del .env"

client = StockHistoricalDataClient(key, secret)

for symbol in SYMBOLS:
    for start in START_TIMES:
        end = start + timedelta(minutes=MINUTOS)
        request = StockQuotesRequest(
            symbol_or_symbols=symbol,
            start=start,
            end=end,
            feed=FEED,
        )
        df = client.get_stock_quotes(request).df
        print(f"{symbol}: {len(df)} cotizaciones entre {start:%Y%m%d_%H%M} y {end:%H:%M} (NY)")
        print(df.head(3))

        out = ROOT / "data" / f"quotes_{symbol}_{start:%Y%m%d_%H%M}_{MINUTOS}min.csv"
        df.to_csv(out)
        print(f"Guardado en {out.relative_to(ROOT)}\n")