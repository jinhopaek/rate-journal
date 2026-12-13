# rate-journal

A small daily snapshot of Korean and US rates for my personal rate journal.

- **Korea** (Bank of Korea ECOS): KTB 3Y / 10Y, AA- corporate 3Y, KRW/USD
- **US** (U.S. Treasury daily yield curve): 2Y / 10Y nominal, 10Y real → breakeven inflation (BEI)
- GitHub Actions runs `fetch.py` every morning (KST) and commits `data.json` and `recent.json`.
- An iPhone Shortcut reads `recent.json` and appends new days to my notes, where I write the reasons and my own view.

Public data only. Not investment advice.
