# Yahoo Finance Exporter

Script Python per scaricare dati finanziari da Yahoo Finance ed esportarli in JSON e/o in grafici candlestick PNG.

## Cosa fa

Per ogni ticker richiesto lo script:

1. **Recupera** i dati OHLCV (Open, High, Low, Close, Volume) da Yahoo Finance.
2. **Genera** un file JSON con i dati grezzi e i metadati.
3. **Genera** un'immagine PNG con il grafico candlestick e il volume.

Il tutto è configurabile tramite `config.json` e sovrascrivibile da riga di comando.

## Requisiti

- Python 3.10+
- Dipendenze gestite tramite `uv` (vedi `pyproject.toml`)

Installazione rapida:

```bash
uv sync
```

## Configurazione

Il file `config.json` contiene la configurazione di default:

```json
{
  "tickers": [
    { "symbol": "AAPL", "days": 30, "interval": "1d" },
    { "symbol": "MSFT", "days": 30, "interval": "1d" },
    { "symbol": "GOOGL", "days": 30, "interval": "1d" },
    { "symbol": "BTC-USD", "days": 30, "interval": "1d" }
  ],
  "output_folder": "../../raw/assets/charts",
  "defaults": {
    "days": 30,
    "interval": "1d"
  },
  "outputs": {
    "json": false,
    "png": true
  }
}
```

| Campo | Descrizione |
|-------|-------------|
| `tickers` | Lista dei ticker da processare. Ogni entry può essere una stringa `"AAPL"` o un oggetto con `symbol`, `days` e `interval`. |
| `defaults` | Valori di default per `days` e `interval` se non specificati nel singolo ticker. |
| `output_folder` | Cartella di destinazione per i file generati. |
| `outputs` | Abilita/disabilita la generazione di `json` e `png`. |

## Utilizzo da terminale

### Nessun argomento

Processa tutti i ticker definiti in `config.json`:

```bash
uv run main.py
```

### Uno o più ticker

Puoi passare uno o più simboli come argomenti posizionali. In questo caso lo script ignorerà la lista in `config.json` e processerà **solo** i ticker passati da CLI, usando i `defaults` per `days` e `interval`.

```bash
# Singolo ticker
uv run main.py TSLA

# Multipli ticker
uv run main.py TSLA AAPL BTC-USD MSFT
```

### Help

```bash
uv run main.py --help
```

## Output

Per ogni ticker processato, nella cartella configurata in `output_folder`, vengono creati:

- `<SYMBOL>.json` — Dati grezzi con timestamp, OHLCV e metadati (se `outputs.json` è `true`).
- `<SYMBOL>.png` — Grafico candlestick con volume in stile dark (se `outputs.png` è `true`).

Esempio di output su terminale:

```
✓ TSLA: 22 samples saved (json=TSLA.json, png=TSLA.png)
✗ BTC-USD: No data found for ticker 'BTC-USD' (period=30d, interval=1d)
```
