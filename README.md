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
| `symbol_map` | **Traduce il ticker leggibile usato nelle metric page del wiki nel simbolo che Yahoo Finance indicizza.** Il PNG viene salvato col nome del simbolo **risolto**, che è quello che le metric page già embeddano (es. `![[^GSPC.png]]`). |
| `unquotable` | Ticker reali ma **senza serie su Yahoo**: vengono saltati con un messaggio `–`, senza contare come errore. |

### Perché serve `symbol_map`

Le metric page del wiki portano nel campo `ticker:` il ticker **leggibile** (`SPX`, `XAU`, `BTC`, `US30Y`), che non è quello con cui Yahoo indicizza lo strumento. Passarlo direttamente produce due esiti, e **il secondo è il pericoloso**:

1. **Fallimento esplicito** — `SPX`, `VIX`, `XAU`, `US10Y` non esistono su Yahoo: nessun dato, errore visibile.
2. **Risoluzione silenziosa all'asset sbagliato** — il ticker nudo collide con una società quotata omonima e lo script scarica dati validi ma **di un altro strumento**:

| Ticker wiki | Cosa intende | Cosa restituiva Yahoo | Simbolo corretto |
|-------------|--------------|-----------------------|------------------|
| `TRX` | Tron | TRX Gold Corporation | `TRX-USD` |
| `BTC` | Bitcoin | Grayscale Bitcoin Mini Trust ETF | `BTC-USD` |
| `ETH` | Ether | Grayscale Ethereum Mini Trust ETF | `ETH-USD` |
| `HG` | Rame | Hamilton Insurance Group | `HG=F` |
| `WTI` | Greggio WTI | W&T Offshore, Inc. | `CL=F` |
| `MOVE` | Indice ICE BofA MOVE | Corvex, Inc. (e `^MOVE` → ETF Northern Trust) | **nessuno** |

Il caso 2 non genera errori: senza la mappa, il grafico sbagliato entra nel wiki senza che nulla lo segnali. **Prima di aggiungere una voce a `symbol_map`, verificare sempre il `longName` restituito da Yahoo, non solo che i dati arrivino.**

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
✓ SPX → ^GSPC: 30 samples saved (png=^GSPC.png)
– MOVE: nessuna serie su Yahoo Finance, saltato (vedi 'unquotable' in config.json)
✗ FOOBAR: No data found for ticker 'FOOBAR' (period=30d, interval=1d)
```

Le tre righe significano cose diverse: `✓ X → Y` è un ticker tradotto dalla mappa, `–` è un ticker noto e deliberatamente saltato, `✗` è un errore da indagare.
