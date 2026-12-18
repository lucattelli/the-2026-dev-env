"""Telegram quote alerts against the previous daily close."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from decimal import Decimal
import json
import os
from pathlib import Path
import sys
from urllib.parse import quote
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ASSETS = {'BRL=X': ('Dólar (USD/BRL)', 'R$', 1),
          'GBPBRL=X': ('Libra (GBP/BRL)', 'R$', 1),
          'UBER': ('Uber (NYSE: UBER)', 'US$', 3)}
BRASILIA = ZoneInfo('America/Sao_Paulo')
HOME = Path(os.getenv('HERMES_HOME') or Path.home() / '.hermes')
STATE = HOME / 'finance-watch' / 'market-alerts.json'


def alert_key(symbol, session, price, prior, threshold, seen):
    change = (Decimal(str(price)) / Decimal(str(prior)) - 1) * 100
    key = f'{symbol}:{session}:{"up" if change > 0 else "down"}'
    return key if abs(change) >= threshold and key not in seen else None


def fetch(symbol):
    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol, safe="")}?range=1mo&interval=1d'
    with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=12) as response:
        result = json.load(response)['chart']['result'][0]
    meta = result['meta']
    zone = ZoneInfo(meta['exchangeTimezoneName'])
    observed = datetime.fromtimestamp(meta['regularMarketTime'], zone)
    price = float(meta['regularMarketPrice'])
    closes = result['indicators']['quote'][0]['close']
    prior = next(float(c) for t, c in reversed(list(zip(result['timestamp'], closes)))
                 if c and datetime.fromtimestamp(t, zone).date() < observed.date())
    if meta['symbol'] != symbol or meta['currency'] != ('USD' if symbol == 'UBER' else 'BRL') or not 0 < price < float('inf') or not 0 < prior < float('inf'):
        raise ValueError('Cotação inválida')
    return observed, price, prior


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true', help='Mostra dados e não altera o estado')
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    if not args.check and now.astimezone(BRASILIA).weekday() >= 5:
        return
    seen = set(json.loads(STATE.read_text())) if STATE.exists() and not args.check else set()
    new, alerts, errors = set(), [], []
    with ThreadPoolExecutor(max_workers=3) as pool:
        tasks = {s: pool.submit(fetch, s) for s in ASSETS}
        for symbol, (name, unit, threshold) in ASSETS.items():
            try:
                observed, price, prior = tasks[symbol].result()
            except Exception as exc:
                errors.append(f'{symbol}: {exc}')
                continue
            session = observed.date().isoformat()
            timestamp = observed.astimezone(BRASILIA).strftime('%d/%m às %Hh%M')
            change = (price / prior - 1) * 100
            price_text = f'{price:.4f}' if unit == 'R$' else f'{price:.2f}'
            line = (f'• {name}: {unit} {price_text.replace(".", ",")} '
                    f'({change:+.2f}'.replace('.', ',') + '% ante o fechamento anterior)' +
                    f' — {timestamp}, horário de Brasília. https://finance.yahoo.com/quote/{quote(symbol, safe="")}/')
            if args.check:
                print(line)
                continue
            if observed.date() != now.astimezone(observed.tzinfo).date():
                continue
            if not 0 <= (now - observed).total_seconds() < (8 if symbol == 'UBER' else 3)*3600:
                continue
            key = alert_key(symbol, session, price, prior, threshold, seen)
            if key:
                new.add(key)
                alerts.append(line)
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        if args.check or len(errors) == len(ASSETS):
            raise SystemExit(1)
    if alerts:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        cutoff = now.date().isoformat()[:7]
        tmp = STATE.with_suffix('.tmp')
        tmp.write_text(json.dumps(sorted({key for key in seen if key.split(':')[1][:7] >= cutoff} | new)))
        tmp.replace(STATE)
        print('📊 Alerta de cotação\n\n' + '\n'.join(alerts) + '\n\nFonte: Yahoo Finance. Os dados podem ter atraso.')


if __name__ == '__main__':
    main()
