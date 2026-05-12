# sol_trade — Project Structure

## Overview

Fully automated Solana DEX trading bot. Scrapes token pairs and OHLC data, runs ML models to generate BUY signals, applies risk filters and stoploss management, then executes on-chain swaps via Jupiter.

---

## System Architecture

```
main.py (12-hour session orchestrator)
   │
   ├─ data/get_pairs.py          ← one-shot pair scrape
   ├─ data/Data_Loop.py          ← background OHLC agent (daemon thread)
   └─ ai/aibot.py                ← AI bot (launches watcher internally)
          │
          └─ signals/watcher.py  ← main daemon loop
                 │
                 ├─ data/Data_Loop_core.py     ← DEX scrape → DB
                 └─ signals/watcher_core.py    ← signal pipeline → trade queue
                        │
                        └─ signals/signal_pipeline.py
                               │
                               ├─ ai/ai_orch.py              ← ML predictions
                               ├─ risk/entry.py              ← LossGuard scan
                               ├─ risk/stoploss_orchestrator.py
                               └─ risk/stoploss_tightener_orch.py
                                      │
                                      └─ trading/trade.py    ← subprocess
                                             │
                                             ├─ trading/trade_2.py
                                             ├─ trading/trade_executor.py
                                             ├─ trading/trade_orch_pipeline.py
                                             ├─ trading/trade_shadow.py
                                             ├─ trading/trade_engine.py   ← Jupiter RPC
                                             └─ trading/signer.py         ← Solana keypair
```

---

## Dependency Layers

```
core          ← no local dependencies
  ↑
data          ← depends on core
  ↑
ai            ← depends on core
  ↑
risk          ← depends on core
  ↑
signals       ← depends on core, ai, risk, data
  ↑
wallet        ← depends on core
  ↑
trading       ← depends on core, wallet
  ↑
sync          ← depends on core, data          (standalone scripts)
simulation    ← depends on core, data          (dev/backtesting only)
utils         ← depends on core               (stateless helpers)
tests         ← depends on all layers          (debug/inspection only)
scripts       ← dev tools, not in pipeline
```

---

## Root-Level Files

| File | Role |
|---|---|
| `main.py` | 12-hour session manager: archive CSVs → run get_pairs → start DataLoop → start aibot → shutdown |
| `config.yaml` | DB paths, ML model paths, feature columns, probability threshold |
| `master_control.csv` | ON/OFF flags: `AI_BOT`, `WATCHER`, `DataLoop`, `Get-pairs` |
| `controller.csv` | Runtime status flags: `status`, `status2` |
| `wallet_state.csv` | On-chain wallet balance snapshot (written by `wallet/wallet_state.py`) |
| `requirements.txt` | Pinned Python dependencies |
| `CLAUDE.md` | Project guide for Claude Code |
| `RULES.md` | Development rules |
| `STRUCTURE.md` | This file |
| `test_main.py` | Root-level integration test entry point |
| `test_coingecko_ohlc.py` | Standalone CoinGecko OHLC fetch test |

---

## Folders

### `core/` — Shared Foundation

Zero inbound dependencies. Everything else imports from here.

| File | Role |
|---|---|
| `config.py` | Project-wide constants (`USDC_MINT`, token decimal registry) |
| `db_utils.py` | `get_db_connection()` / `get_db_connection2()` via `config.yaml` |
| `db_schema/init_db.py` | Creates `tokens`, `supported_tokens`, `ohlc_data` tables |
| `db_schema/db_creator.py` | Full schema setup including trade, risk, AI, module control, tx tables |
| `db_schema/update_db.py` | Resets `trade_risk_state` table |

---

### `data/` — Data Ingestion

Pulls token pairs and OHLC candles from the DEX into local SQLite.

| File | Role |
|---|---|
| `Data_Loop.py` | Background daemon agent — schedules `run_data_loop()` on a configurable interval |
| `Data_Loop_core.py` | Core scrape-and-write: fetches pairs + OHLC from DEX, writes to DB |
| `get_pairs.py` | One-shot DEX pair scraper — writes to `tokens` and `supported_tokens` |
| `utils_prices.py` | Batched price fetch helpers with retry-backoff (≤30 pairs/request) |
| `fetch_coingecko_ohlc.py` | Fetches OHLC from CoinGecko; falls back to GeckoTerminal; fills gaps; writes to `ohlc_data` |

---

### `ai/` — AI Signal Generation

Reads OHLC data, runs ML models, enriches signals, writes to `ai_thought`.

| File | Role |
|---|---|
| `ohlc_predictor.py` | Loads sklearn classifier + regressor; generates `clf_prob`, `reg_pred`, `decision` per pair |
| `ai_orch.py` | Single-cycle orchestrator: predict → filter BUY → enrich → update DB |
| `aibot.py` | Wraps `ai_orch` with module ON/OFF gate and configurable loop interval |
| `ai_signal_updater.py` | Writes enriched signals DataFrame to `ai_thought` table |
| `trade_enricher.py` | Adds timestamps, price fields, decision codes to prediction DataFrame |
| `chog_bot.py` | Alternative bot variant / experimental entry point |

---

### `risk/` — Risk Management

Pure-function risk engines + database orchestrators. Core files have zero side effects.

| File | Role |
|---|---|
| `LossGuard.py` | **Pure**: worst-candle drop + drawdown metrics; returns safe pairs |
| `entry.py` | Orchestrates LossGuard with cooldown tracking; writes `loss_guard_log` |
| `entry_flash.py` | Stateless flash scan — no DB writes; returns safe/no_data dict |
| `stoploss_core.py` | **Pure**: hard-stop + trailing-stop logic; returns SAFE or SELL |
| `stoploss_orchestrator.py` | Reads `trade_risk_state`, runs `stoploss_core`, updates DB |
| `stoploss_tightener_core.py` | **Pure**: ratchets stop price upward only — never loosens |
| `stoploss_tightener_orch.py` | Runs tightener across all active pair_ids; updates `trade_risk_state` |
| `update_live_trades.py` | Updates `live_trades` table based on LossGuard scan results |

---

### `signals/` — Signal Pipeline & Watcher Daemon

Central nervous system. `watcher.py` drives the entire bot; `signal_pipeline.py` is one deterministic pass through all analysis layers.

| File | Role |
|---|---|
| `signal_pipeline.py` | 5-step pass: AI → LossGuard → stoploss → tightener → returns result dict |
| `watcher.py` | Top-level daemon: DB flag gate + DataLoop thread + signal loop |
| `watcher_core.py` | Core watcher: queues pending trades, launches `trading/trade.py` subprocess |

Signal pipeline steps:
1. `ai/aibot.run_ai_bot_cycle`
2. `risk/entry.run_lossguard_cycle`
3. `risk/stoploss_orchestrator.run_stoploss_orch`
4. `risk/stoploss_tightener_orch.run_tightener`
5. Return `{timestamp, new_safe, sell, tightened}`

---

### `trading/` — Trade Execution

Only layer that calls Solana RPC and signs on-chain transactions.

| File | Role |
|---|---|
| `trade.py` | Orchestrator: lock → build signals → execute → update DB → wallet snapshot |
| `trade_2.py` | Builds BUY/SELL signal list from `pending_trades`; guards against duplicate live trades |
| `trade_1.py` | Thin runner: calls `build_trade_signals` + `run_trades`, prints summary |
| `trade_executor.py` | Batch wrapper: calls `execute_trades_batch`, categorises success/fail |
| `trade_orch_pipeline.py` | Core batch pipeline: SELL-first ordering, polling, retry, wallet update |
| `trade_shadow.py` | Translates signal dicts into `execute_swap()` calls with amount calculation |
| `trade_engine.py` | Jupiter swap execution via Solana RPC |
| `signer.py` | Signs `VersionedTransaction` using keypair loaded from `.env` |
| `trade_tracker.py` | Polls Alchemy RPC for transaction confirmation status with retry backoff |
| `batch_trade.py` | Batch trade utility |

Execution chain:
```
trade.py → trade_2 → trade_executor → trade_orch_pipeline → trade_shadow → trade_engine → signer
                                                        └─ trade_tracker (polling)
```

---

### `wallet/` — Wallet & Allocation State

| File | Role |
|---|---|
| `wallet_state.py` | Queries on-chain token balances; saves snapshot to `wallet_state.csv` |
| `allocation_manager.py` | Computes USDC per slot from balance; tracks + expires allocations via `allocation_tracker.csv` |

---

### `sync/` — AWS Data Synchronisation

Bridges local SQLite and AWS EC2 SQLite. Runs as standalone scripts.

| File | Role |
|---|---|
| `bridge_aws.py` | `RemoteSQLiteBridge` class — SSH to EC2 via paramiko; select / insert / delete |
| `sync_from_aws.py` | Downloads new rows from AWS → local archive DB |
| `sync_local_to_aws.py` | Uploads new local rows → AWS DB via SCP + CSV insert |
| `cleanup_aws.py` | Removes stale/orphaned rows from AWS DB |
| `cleanup_stale_ai_thought.py` | Deletes stale `ai_thought` rows + cascade delete in `tokens`/`ohlc_data` |
| `update_pipeline.py` | Full 5-step pipeline: scrape → sync-down → cleanup AWS → cleanup AI → sync-up |
| `update_aws_.py` | Same pipeline with timestamped log file output (`Logger` dual writer) |
| `update_aws_single.py` | Single-table targeted AWS update |
| `insert_csv_aws.py` | CLI: insert a CSV file into a specified AWS SQLite table (used by bridge on remote side) |

---

### `utils/` — Stateless Helpers

| File | Role |
|---|---|
| `utils_controller.py` | Read/write/flip `status` and `status2` fields in `controller.csv` |
| `utils_fallback.py` | Fallback SELL generator: triggers after 20 min if price moves < 0.1% from entry |

---

### `simulation/` — Simulation & Replay (dev only)

Never deployed to production. Provides fake data feeds and deterministic predictor for backtesting.

| File | Role |
|---|---|
| `data_loop_sim.py` | Batch-loads 24 h of OHLC from sim DB → main DB (initial run flag) |
| `data_loop_stream.py` | Streams one OHLC row at a time from sim DB → main DB |
| `sim_ohlc_predictor.py` | Deterministic predictor: top-2 performers get BUY, rest get NO_TRADE |
| `spl_trade_sim.py` | Simulated SPL trade execution (no on-chain calls) |
| `visualize_sim.py` | Plots portfolio value, per-token USD, and holdings from `sim_token_log.csv` |

---

### `models/` — ML Model Artifacts

| File | Role |
|---|---|
| `model_classifier.pkl` | sklearn classifier → `clf_prob` (probability of BUY signal) |
| `model_regressor.pkl` | sklearn regressor → `reg_pred` (price movement prediction) |

Feature list and threshold configured in `config.yaml`.

---

### `tests/` — Debug & Inspection Scripts

Not part of the live pipeline. Safe to run at any time (except `test_db_clear.py`).

| File | Purpose |
|---|---|
| `test.py` | Prints first 5 rows of every DB table |
| `test1.py` | Row counts and timestamp ranges for main + sim DBs |
| `test_visual.py` | Schema check helpers, token retrieval, insert with conflict resolution |
| `test_get_piars.py` | Tests DEX pair scraping logic |
| `test_coin_geck.py` | Tests CoinGecko OHLC fetch |
| `test_db_clear.py` | **Destructive**: clears `pending_trades` and `live_trades` |
| `test_db_input.py` | Inserts test pending trade records into DB |
| `check_trade.py` | Inspects current live trade state |
| `check-price.py` | Quick price lookup for a given token |

---

### `scripts/` — Dev Tools

Not part of the live pipeline.

| File | Purpose |
|---|---|
| `building_context.py` | Builds contextual data summaries for analysis |
| `fetch_ohlc.py` | Standalone OHLC fetch utility |

---

## Databases

| Path | Purpose |
|---|---|
| `db_files/dex_pipeline.db` | Primary live DB (also mirrored on AWS EC2) |
| `db_files/dex_pipeline_local_mod.db` | Local working DB for the signal pipeline |
| `db_files/dex_pipeline_local_sim_mod.db` | Simulation source DB |
| `db_files/dex_pipeline_archive.db` | Local archive synced from AWS |

### Key Tables

| Table | DB | Purpose |
|---|---|---|
| `tokens` | local_mod | Raw token metadata from DEX |
| `supported_tokens` | local_mod | Filtered tokens eligible for trading |
| `ohlc_data` | local_mod | 1-minute OHLC price candles |
| `ai_thought` | local_mod | ML signal output per pair_id |
| `pending_trades` | local_mod | Queued trades waiting for execution |
| `live_trades` | local_mod | Currently open positions |
| `trade_risk_state` | local_mod | Per-pair stoploss state (entry, peak, stop prices) |
| `loss_guard_log` | local_mod | LossGuard scan history |
| `module_control` | local_mod | ON/OFF flags per subsystem |
| `module_status` | local_mod | Last-run timestamps per module |

---

## Running the System

```bash
# Full 12-hour session
python main.py

# Data loop only
python data/Data_Loop.py

# AI bot only
python ai/aibot.py

# Watcher daemon (signal pipeline + trade trigger)
python signals/watcher.py

# AWS data sync pipeline
python sync/update_pipeline.py

# Simulation data feed (initial 24h batch)
python simulation/data_loop_sim.py --initial

# Simulation stream (one row at a time)
python simulation/data_loop_stream.py
```
