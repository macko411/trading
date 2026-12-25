# IFVG Continuation

A TradingView Pine Script v6 strategy for studying one-minute inverse fair value gap setups. A companion Python tool checks whether plotted setups agree with the strategy's directional bias, volatility filters and target math.

## Run the strategy

1. Open a standard one-minute candlestick chart in TradingView. Record the symbol, exchange, date range and chart session.
2. Paste the entire contents of `continuation.pine` into the Pine Editor, save it and add it to the chart. Keep **Show Trade Markings** enabled.
3. Inspect a +S or -S marker in the Data Window. White marks the planned entry, red the stop and aqua the target. Compare these levels to the simulated fills in Strategy Tester.
4. Save the settings and repeat with a single filter changed. Include realistic instrument-specific costs in any performance study. The source defaults to zero commission.

## How a setup forms

- The previous completed 5-minute and 15-minute bars must agree. Each bias uses an 8/16 EMA difference, its 11-period simple average and a 10-period RSI with thresholds of 49 and 51. Neutral readings preserve the preceding direction.
- In a bullish pullback the close must clear the highest upper boundary of the opposing bearish gaps. A bearish setup requires a close below the lowest lower boundary of the opposing bullish gaps.
- The stop goes one tick beyond the relevant pullback candle-body extreme. The default target is 1.5 times the planned distance to the stop.
- The entry also requires a flat position, available session and passing filters.

| Default filter | Condition |
| --- | --- |
| 5m ATR | At least 0.75 times its baseline and strictly below 3.5 times that baseline |
| 5m Bollinger width | At least 2% expansion for one bar |
| 5m Choppiness Index | Below 55 |
| Sessions | London 03:00–12:00 and New York 08:00–17:00 in fixed GMT+0. Asia disabled |

## Check a chart export

Use Python 3.12 with the standard library. Run from this directory.

```sh
python3 audit.py example.csv
python3 -m unittest -v
```

The synthetic fixture has one blank bar and two setups. The long has entry 100, stop 98 and target 103. The short reverses the distances. Expected output is `Valid setups: 1 long, 1 short. Errors: 0`.

For your own data, use a chart export containing the plot columns shown in the first row of `example.csv`. A trade history export lacks those diagnostics. If a plot is missing, copy the corresponding Data Window values into the example layout. Use one strategy instance per file. Extra columns are ignored.

```sh
python3 audit.py my-chart.csv --rr 1.5 --tolerance 0.01
```

Set RR to match your strategy input. Tolerance is the permitted absolute difference in target price units, default zero. Exit codes are 0 for passing setups, 1 for inconsistent rows and 2 for missing columns, invalid arguments or no setups. Try changing the example long target to 104 and rerun with default settings to see a line-specific failure.

The checker verifies internal consistency only. It cannot detect missing signals, reconstruct the market, verify actual fills or measure returns.

## Behaviors to investigate

- The engine stores new gaps before testing intersection. A formation candle can touch its own boundary. Compare this with requiring a later retest.
- A trigger marks its directional leg used before the final filters run. A rejected trigger can therefore block another attempt until bias changes.
- A setup in the London and New York overlap consumes both allowances. Session times use a fixed offset, without seasonal clock changes.
- The ATR requests lack the previous-bar offset used for bias and CHOP. Compare live readings with reloaded history around five-minute boundaries.
- Sizing divides the equity budget by the planned price distance. It omits contract multipliers, currency conversion and lot increments. Actual fills can differ from the signal close. The default 1% input cannot guarantee a maximum realized loss.

## Contributing

For a reproducible issue, include the symbol, exchange, timeframe, UTC timestamp, settings, expected behavior and observed markers. Use synthetic data where possible. Exclude credentials, account identifiers and restricted data. For checker changes, include a failing fixture and run the test suite. For Pine changes, record a before-and-after chart example and compilation result.

This is a research strategy with simulated orders. It has no broker integration. No performance claims are made.
