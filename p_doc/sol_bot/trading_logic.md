# Trading Logic — Full Pipeline Reference

## Master Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          ohlc_data (SQLite)                                 │
│          All pairs · All candles · No pre-filter                            │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        AI SIGNAL GENERATION                                 │
│                                                                             │
│  prepare_features()  →  classifier  →  clf_prob >= 0.5?                    │
│                          regressor  →  reg_pred (stored, not gating)        │
│                                             │                               │
│                                    BUY / NO_TRADE                           │
│                                             │                               │
│                              enrich_signals() + price join                  │
│                                             │                               │
│                              upsert → ai_thought                            │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                │  WHERE decision = 1
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          LOSSGUARD GATE                                     │
│                                                                             │
│  For each AI-selected pair — fetch last 200 candles                         │
│                                                                             │
│  worst_candle_dump >= 12%  ──► BLOCKED                                      │
│  drawdown >= 20%           ──► BLOCKED                                      │
│  both pass                 ──► SAFE                                         │
│                                                                             │
│  (1-hour cooldown — re-uses previous scan result within window)             │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                │  SAFE only
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                      SEED trade_risk_state                                  │
│                                                                             │
│  entry_price  = current close                                               │
│  peak_price   = current close                                               │
│  stop_price   = entry * 0.90   (10% hard floor)                             │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                     ENTRY SPARK (momentum confirmation)                     │
│                                                                             │
│  For each SAFE pair — read last 11 candles from ohlc_data                  │
│                                                                             │
│  last candle return  = (close - open) / open                               │
│  vol_ratio           = last candle volume / 10-candle avg volume            │
│                                                                             │
│  return < 0.1%   ──► HELD (no momentum, wait next cycle)                   │
│  vol_ratio < 1.0 ──► HELD (no volume confirmation)                         │
│  both pass       ──► SPARK confirmed → proceed                             │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                │  SPARK confirmed only
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         WATCHER / QUEUE                                     │
│                                                                             │
│  lookup contract address from supported_tokens                              │
│  skip if already in live_trades or pending_trades                           │
│  queue_trade(contract, decision=1) → pending_trades                         │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                      TRADE SIGNAL BUILDER (trade_2)                         │
│                                                                             │
│  purge pending rows older than 60 s                                         │
│  skip BUYs already in live_trades                                           │
│                                                                             │
│  allocation:                                                                │
│    1. claim_recycled_slot()  (SELL proceeds, priority)                      │
│    2. get_dynamic_allocation()  (USDC / 5 slots, 24 h window)               │
│    allocation < $1 USDC  ──► skip BUY                                       │
│                                                                             │
│  order: SELLs first, BUYs after                                             │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        PREFLIGHT (trade_orch_pipeline)                      │
│                                                                             │
│  SOL balance < 0.002  ──► drop all BUYs (no gas)                           │
│  total BUY USDC > wallet USDC  ──► drop all BUYs                           │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                │  approved signals only
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                     ON-CHAIN EXECUTION (Jupiter)                            │
│                                                                             │
│  Order: REFILL → SELL → BUY                                                 │
│  Up to 3 re-quote/re-send retries per signal                                │
│  Poll for confirmation: 15 × 2 s = 30 s window                             │
│  On SELL confirm: USDC gained → register_recycled_slot()                    │
│  On fail: recycled capital returned to pool                                 │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                │  BUY confirmed → live_trades (OPEN)
                                │
              ┌─────────────────┴──────────────────────────────────────┐
              │             EVERY PIPELINE CYCLE                       │
              │  (runs on ALL open positions, independently of AI/LG)  │
              │                                                        │
              ▼                                                        │
   ┌──────────────────────────────────────────────┐                   │
   │  1. STOPLOSS ORCHESTRATOR                    │                   │
   │     (hard stop + trailing)                   │                   │
   │                                              │                   │
   │  peak = max(peak, current)                   │                   │
   │  hard_stop  = entry × 0.90                   │                   │
   │  stop = max(stop, hard_stop)                 │                   │
   │                                              │                   │
   │  if profit >= 10%:                           │                   │
   │    trail = peak × 0.90                       │                   │
   │    stop  = max(stop, trail)                  │                   │
   │                                              │                   │
   │  current <= stop?                            │                   │
   │    YES → SELL signal                         │                   │
   │    NO  → SAFE, update DB                     │                   │
   └──────────────┬───────────────────────────────┘                   │
                  │ SAFE                                               │
                  ▼                                                    │
   ┌──────────────────────────────────────────────┐                   │
   │  2. PROFIT PROTECTION RATCHET (tightener)    │                   │
   │     Runs on ALL open positions every cycle   │                   │
   │     LossGuard result does NOT gate this      │                   │
   │                                              │                   │
   │  profit = (current - entry) / entry          │                   │
   │                                              │                   │
   │  profit >= +2%   → stop floor = entry        │ ← break-even      │
   │  profit >= +5%   → stop floor = entry × 1.02 │ ← lock 2%         │
   │  profit >= +10%  → stop floor = entry × 1.05 │ ← lock 5%         │
   │  profit >= +20%  → stop floor = entry × 1.12 │ ← lock 12%        │
   │  profit >= +50%  → stop floor = entry × 1.30 │ ← lock 30%        │
   │  profit >= +100% → stop floor = entry × 1.60 │ ← lock 60%        │
   │                                              │                   │
   │  stop = max(new_floor, current_stop)         │ ← never loosens   │
   └──────────────┬───────────────────────────────┘                   │
                  │                                                    │
                  ▼                                                    │
   ┌──────────────────────────────────────────────┐                   │
   │  3. FALLBACK SELL CHECK                      │                   │
   │                                              │                   │
   │  position age > 20 min AND                   │                   │
   │  |price_change from entry| < 0.1%            │                   │
   │    → force SELL (dead / stuck position)      │                   │
   └──────────────┬───────────────────────────────┘                   │
                  │ SELL signal (any source)                           │
                  └────────────────────────────────────────────────────┘
                                     │
                                     ▼
                         queue_trade(contract, 0)
                         → pending_trades → trade engine → on-chain SELL
```

---

## Section 1 — OHLC to Model Input

**File:** `ai/ohlc_predictor.py`

`load_ohlc_from_db()` pulls the entire `ohlc_data` table — every pair, every candle, no filter.
It then iterates `pair_id` by `pair_id`. For each group, `prepare_features()` engineers the model inputs:

| Feature | Derivation |
|---|---|
| `open, high, low, close, volume` | raw candle columns, passed through |
| `return` | `close.pct_change()` — 1-candle momentum |
| `return_3` | `close.pct_change(3)` — 3-candle momentum |
| `return_10` | `close.pct_change(10)` — 10-candle momentum |
| `rolling_vol` | 5-candle std dev of `return` — local volatility |
| `rolling_mean` | 5-candle rolling avg of close |
| `volume_ratio` | `volume / 10-candle avg volume` — volume surge indicator |
| `body_ratio` | `|close - open| / (high - low)` — candle conviction (0–1) |
| `close_vs_mean` | `(close - rolling_mean) / rolling_mean` — mean reversion signal |

All NaNs are filled with `0` before the model sees them. No outlier clipping, no scaling.

The model receives **all historical candles** per pair, but only the **last row's output is used** (`probs[-1]`, `reg_preds[-1]`). The history exists solely to make the rolling/lagged features meaningful on the final candle.

---

## Section 2 — The Two Models

### Classifier (`model_classifier.pkl`)

Binary: "will this token pump?"

- Reads momentum (`return_3`, `return_10`), position relative to mean (`close_vs_mean`), volume confirmation (`volume_ratio`), candle quality (`body_ratio`, `rolling_vol`).
- Outputs `clf_prob` — probability of a BUY-worthy move.
- **Gate:** `clf_prob >= 0.5` → `decision = "BUY"`. Below → `"NO_TRADE"`.
- Threshold is set in `config.yaml: prob_threshold: 0.5`.

### Regressor (`model_regressor.pkl`)

Continuous: predicts a future price value.

- Runs on the same 13 features in the same forward pass.
- Outputs `reg_pred` — stored in `ai_thought.reg_pred`.
- **Currently stored only** — nothing downstream reads it to gate a trade. Available for future use or manual inspection.

---

## Section 3 — From Prediction to `ai_thought`

```
run_predictions()
  → DataFrame: pair_id | clf_prob | clf_signal | reg_pred | decision
        │
        │  + separate SQL: latest close per pair
        ▼
enrich_signals()
  adds: TIME_QUEUED, DECISION (1/0), LAST_PRICE, IN_PRICE=None, TRADE_STAT=0
        │
        ▼
update_ai_signals()  (upsert, pair_id is PRIMARY KEY)
  - tokens no longer BUY → decision = 0  (stays in table, invisible downstream)
  - existing BUY tokens  → update price, prob, timestamp
  - new BUY tokens       → insert row
```

---

## Section 4 — LossGuard (Pre-Entry Risk Gate — Danger Filter)

**Files:** `risk/LossGuard.py`, `risk/entry.py`

LossGuard reads only from `ai_thought WHERE decision = 1`. It never sees NO_TRADE pairs.
LossGuard gates **new BUYs only** — it has no role in managing existing positions.

```
For each AI-selected pair:

  ┌─ fetch last 200 candles from ohlc_data ─────────────────────────────┐
  │                                                                      │
  │  worst_candle_dump = max((open - low) / open)  over all candles      │
  │  drawdown          = (rolling_10_high - close) / rolling_10_high     │
  │                                                                      │
  │  worst_candle_dump >= 0.12  (12%)  ──► BLOCKED                      │
  │  drawdown          >= 0.20  (20%)  ──► BLOCKED                      │
  │  both below limits          ──► SAFE                                 │
  └──────────────────────────────────────────────────────────────────────┘

Cooldown logic (entry.py):
  last scan < 1 hour ago  ──► reuse previous SAFE/BLOCKED result (no rescan)
  no prior scan            ──► scan now
  last scan >= 1 hour ago  ──► rescan
```

Result is logged to `loss_guard_log` table. Only `SAFE` pairs proceed to trade queuing.

---

## Section 4b — Entry Spark (Pre-Entry Momentum Gate)

**File:** `risk/entry_spark.py`  
**Called from:** `signals/watcher_core.py`, after LossGuard confirms SAFE

LossGuard filters out *dangerous* tokens (big dumps, deep drawdown).
Entry Spark filters out *directionless* tokens — AI said BUY, LossGuard said safe, but the market isn't actually moving up right now.

```
For each SAFE pair — read last 11 candles (DESC order):

  last candle return = (close - open) / open
  vol_ratio          = last candle volume / avg(previous 10 candles volume)
  (volume average excludes the last candle so it can't self-satisfy)

  return < 0.1%   ──► HELD — no upward momentum, skip this cycle
  vol_ratio < 1.0 ──► HELD — move not confirmed by volume
  both pass       ──► SPARK — active buying, proceed to queue
```

A HELD pair is not blocked permanently — it is simply not queued this cycle.
On the next pipeline cycle it is re-evaluated from scratch.

**Why both conditions together:**

A 0.1% green candle alone can happen on a thin book with no real buying behind it.
Volume above the rolling average confirms real market participation.
Together they filter out low-conviction ticks and flat entry moments.

**Effect on the system:**

| Scenario | Before spark gate | After spark gate |
|---|---|---|
| Token flat at signal time | Enters, sits in danger zone 10–20 min | Held, re-checked next cycle |
| Token in minor pullback | Enters during dip, risks hard stop | Held until momentum returns |
| Token already moving | Enters normally | Enters — both conditions pass |
| Token spikes between cycles | Would have been missed anyway | Same — no regression |

---

## Section 5 — Trade State Seeding & Allocation

When a new pair clears LossGuard, `run_stoploss_orch()` is called immediately to seed `trade_risk_state`:

```
entry_price  = current_price  (the close at signal time)
peak_price   = current_price
stop_price   = current_price × 0.90
hard_stop_pct        = 0.10
trail_start_pct      = 0.10
trail_distance_pct   = 0.10
```

Allocation (in `trade_2.py`):

```
1. claim_recycled_slot()
     → oldest available recycled slot (SELL proceeds freed from a prior trade)
     → consumed immediately (deleted from allocation_slots)

2. get_dynamic_allocation()
     → USDC balance - $2 SOL reserve buffer
     → divide by 5 slots
     → register new "planned" slot for 24 h window
     → reuse same per-slot size if planned slots already exist this session

   < $1.00 USDC  ──► BUY dropped entirely
```

---

## Section 6 — Live Position Risk (Post-Buy)

Every signal pipeline cycle checks every OPEN position. Two independent engines run in sequence.

### Engine 1 — Stoploss Orchestrator (hard stop + trailing)

**File:** `risk/stoploss_orchestrator.py` → `risk/stoploss_core.py`

This is the primary protection layer. It runs first, before the tightener.

| Parameter | Value |
|---|---|
| `hard_stop_pct` | 10% below entry — absolute floor, never changes |
| `trail_start_pct` | 10% profit to activate trailing |
| `trail_distance_pct` | 10% below the peak price |

```
Each cycle:

  peak = max(peak, current)             ← peak only ever moves up

  hard_stop = entry × 0.90             ← fixed floor, set at entry time
  stop = max(stop, hard_stop)          ← stop can never go below hard floor

  if profit >= 10%:
    trail = peak × 0.90                ← trails 10% below the highest seen price
    stop  = max(stop, trail)           ← trailing can only raise the stop

  current <= stop?
    YES, current <= hard_stop  → SELL (HARD_STOP)
    YES, current <= trail_stop → SELL (TRAILING_STOP)
    NO                         → SAFE
```

### Engine 2 — Profit Protection Ratchet (tightener)

**File:** `risk/stoploss_tightener_core.py` → `risk/stoploss_tightener_orch.py`

Runs **every cycle on ALL open positions** — not gated by LossGuard or AI decision.
The ratchet only ever moves the stop up. It never loosens.

```
Profit Protection Tiers
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Profit Reached    Stop Floor         What is protected
  ─────────────     ──────────         ─────────────────
  < +2%             no change          hard stop (-10%) owns this zone
  ≥ +2%             entry              full capital — can no longer lose
  ≥ +5%             entry × 1.02       2% gain locked
  ≥ +10%            entry × 1.05       5% gain locked
  ≥ +20%            entry × 1.12       12% gain locked
  ≥ +50%            entry × 1.30       30% gain locked
  ≥ +100%           entry × 1.60       60% gain locked

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Rule: stop = max(tier_floor, current_stop)  ← ratchet, never loosens
```

**How the two engines interact:**

The stoploss orchestrator runs first and writes `stop_price` to the DB.
The tightener then reads that value and can only raise it further.
On the next cycle the orchestrator reads the already-raised stop and preserves it via `max()`.

```
Example — trade at +15% profit, peak = current = entry × 1.15

  Orchestrator:
    hard_stop  = entry × 0.90
    trail      = entry × 1.15 × 0.90 = entry × 1.035   (trailing active at +10%)
    stop       = max(prev_stop, entry × 1.035)

  Tightener (runs after):
    tier at +10% gives floor = entry × 1.05
    stop = max(entry × 1.035, entry × 1.05) = entry × 1.05   ← tier wins

  Next cycle if price drops to entry × 1.08:
    Orchestrator reads stop = entry × 1.05
    trail = entry × 1.15 × 0.90 = entry × 1.035
    stop  = max(entry × 1.05, entry × 1.035) = entry × 1.05  ← ratchet preserved
    current (entry × 1.08) > stop (entry × 1.05) → SAFE

  If price drops to entry × 1.04:
    current (entry × 1.04) < stop (entry × 1.05) → SELL (TRAILING_STOP)
    → 5% gain is locked in and collected
```

**Where trailing (orchestrator) takes over from tiers (tightener):**

The main trailing stop becomes higher than the tier floor once the peak has climbed
far enough above the tier boundary. At that point the `max()` in the orchestrator
keeps the trailing stop in control.

```
Example — trade at +30%, peak = entry × 1.30

  Tier floor (20% tier): entry × 1.12
  Main trail:            entry × 1.30 × 0.90 = entry × 1.17   ← trail wins
  → stop = entry × 1.17 (12% locked, more than tier's 12%)
```

### Engine 3 — Fallback Sell

**File:** `signals/signal_pipeline.py`

Completely independent of AI, stoploss, and tightener. Fires when:
- Position is older than **20 minutes** from `entry_time`
- Price has moved less than **0.1%** from `entry_price`

Force-queues a SELL. Handles positions stuck in dead markets.

---

## Section 7 — How AI Touches the Sell Decision

The AI never generates a SELL signal directly. Its influence on exits is indirect:

| Mechanism | How |
|---|---|
| **No gate on tightener** | The profit ratchet runs on ALL open positions every cycle regardless of AI or LossGuard. A flip to NO_TRADE does not stop the ratchet. |
| **No gate on hard stop** | The stoploss orchestrator runs on all active trades regardless of AI state. |
| **No direct SELL** | `reg_pred` is stored but never used by any sell logic. |

The AI's only real influence post-entry is that it originally selected the token. Once in a position, risk management runs autonomously.

---

## Section 8 — Full Sell Flow

```
SELL trigger (any of three sources):
  ├── stoploss_orch:  current_price <= stop_price
  │     HARD_STOP:     price fell 10%+ below entry before break-even
  │     TRAILING_STOP: price fell back from peak, crossed the trailing floor
  ├── tightener:      (indirectly — ratchets stop up so orch triggers sooner)
  └── fallback:       flat > 20 min, |delta| < 0.1%

         ↓
signal_pipeline returns sell = [pair_id, ...]

         ↓
watcher_core.run_watcher_signal_based()
  └── lookup contract from supported_tokens
  └── skip if not in live_trades (already closed)
  └── skip if (contract, 0) already in pending_trades
  └── queue_trade(contract, decision=0) → pending_trades

         ↓
trade_2.build_trade_signals()
  └── SELL signals have no allocation check — always built
  └── placed first in the signal list (before BUYs)

         ↓
trade_orch_pipeline.execute_trades_batch()
  └── SELL executes via handle_signal() → Jupiter swap (token → USDC)
  └── poll for on-chain confirmation (15 × 2 s)
  └── on confirm:
        usdc_gained = usdc_after - usdc_before
        register_recycled_slot(usdc_gained)   -- freed capital re-enters pool
        notify_trade_exit()                   -- Telegram notification

         ↓
live_trades row → status updated (CLOSED)
allocation_slots ← new recycled slot (24 h window, consumed by next BUY)
```

---

## Section 9 — Profit Protection Worked Examples

```
Token enters at $1.00. Hard stop seeds at $0.90.

  Price → $1.02  (+2%)    Stop floor: $1.00  (break-even locked — can't lose)
  Price → $1.05  (+5%)    Stop floor: $1.02  (2% locked)
  Price → $1.10  (+10%)   Stop floor: $1.05  (5% locked)
                          Main trail: $1.10 × 0.90 = $0.99 — tier wins
  Price → $1.20  (+20%)   Stop floor: $1.12  (12% locked)
                          Main trail: $1.20 × 0.90 = $1.08 — tier wins
  Price → $1.30  (+30%)   Stop floor: $1.12  (still 20% tier)
                          Main trail: $1.30 × 0.90 = $1.17 — trail wins
                          → stop = $1.17 (17% locked by trail)
  Price → $1.50  (+50%)   Stop floor: $1.30  (30% locked by tier)
                          Main trail: $1.50 × 0.90 = $1.35 — trail wins
                          → stop = $1.35 (35% locked by trail)
  Price → $2.00  (+100%)  Stop floor: $1.60  (60% locked by tier)
                          Main trail: $2.00 × 0.90 = $1.80 — trail wins
                          → stop = $1.80 (80% locked by trail)

Ratchet: if price drops from $2.00 back to $1.85 — stop stays at $1.80.
         Trade exits at $1.80, collecting 80% gain.
```

---

## Key Numbers Reference

| Parameter | Value | Where set |
|---|---|---|
| Classifier threshold | 0.50 | `config.yaml: prob_threshold` |
| Entry spark min candle return | 0.1% | `entry_spark.py: CANDLE_RETURN_MIN` |
| Entry spark min volume ratio | 1.0× | `entry_spark.py: VOLUME_RATIO_MIN` |
| Entry spark volume lookback | 10 candles | `entry_spark.py: VOL_LOOKBACK` |
| LossGuard max single candle dump | 12% | `LossGuard.py: MAX_SINGLE_CANDLE_DROP` |
| LossGuard max drawdown | 20% | `LossGuard.py: MAX_DRAWDOWN` |
| LossGuard lookback window | 200 candles | `LossGuard.py: LOOKBACK_CANDLES` |
| LossGuard cooldown | 1 hour | `entry.py: INTERVAL` |
| Hard stop | 10% below entry | `stoploss_orchestrator.py: BASE_HARD_STOP` |
| Trailing activates at | +10% profit | `stoploss_orchestrator.py: BASE_TRAIL_START` |
| Trailing distance | 10% below peak | `stoploss_orchestrator.py: BASE_TRAIL_DISTANCE` |
| Break-even tier | +2% profit | `stoploss_tightener_core.py: PROFIT_TIERS` |
| Tier 2 lock | +5% profit → lock 2% | `stoploss_tightener_core.py: PROFIT_TIERS` |
| Tier 3 lock | +10% profit → lock 5% | `stoploss_tightener_core.py: PROFIT_TIERS` |
| Tier 4 lock | +20% profit → lock 12% | `stoploss_tightener_core.py: PROFIT_TIERS` |
| Tier 5 lock | +50% profit → lock 30% | `stoploss_tightener_core.py: PROFIT_TIERS` |
| Tier 6 lock | +100% profit → lock 60% | `stoploss_tightener_core.py: PROFIT_TIERS` |
| Trade slots | 5 | `allocation_manager.py: NUM_SLOTS` |
| Slot expiry | 24 hours | `allocation_manager.py: DEFAULT_SLOT_HOURS` |
| SOL gas reserve | $2.00 USD | `allocation_manager.py: SOL_RESERVE_USD` |
| Min trade size | $1.00 USDC | `trade_2.py: MIN_TRADE_USDC` |
| Signal max age | 60 seconds | `trade_2.py: MAX_SIGNAL_AGE_SECONDS` |
| Fallback sell age | 20 minutes | `signal_pipeline.py: FALLBACK_MINUTES` |
| Fallback price tolerance | 0.1% | `signal_pipeline.py: FALLBACK_PRICE_TOLERANCE` |
| Min SOL for gas | 0.002 SOL | `trade_orch_pipeline.py: MIN_SOL_FOR_GAS` |
| Tx retry attempts | 3 | `trade_orch_pipeline.py: MAX_ATTEMPTS` |
| Tx poll attempts | 15 × 2 s | `trade_orch_pipeline.py: MAX_POLL_ATTEMPTS` |
