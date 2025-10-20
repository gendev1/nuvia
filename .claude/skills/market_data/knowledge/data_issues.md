# Data Issues Log

This file tracks data quality issues and resolutions.

## Format
Each entry should include:
- Timestamp
- Symbol
- Issue description
- Resolution or workaround
- Status (resolved/ongoing)

---

## Example Entry

### 2025-10-19 14:23:00
**Symbol:** TSLA
**Issue:** Missing data for 2023-03-15 to 2023-03-17 (3 days)
**Cause:** Market closed (extended weekend)
**Resolution:** Forward-filled missing values
**Status:** Resolved

---

(New issues will be appended below by the system)

## 2025-10-19T17:13:11.375045
**Symbol:** SPY

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'RSI', 'BB_upper', 'BB_middle', 'BB_lower']
- **WARNING** (continuity): 5 extreme price moves (> 5 sigma) detected

## 2025-10-19T17:14:53.948135
**Symbol:** SPY

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'RSI', 'BB_upper', 'BB_middle', 'BB_lower']
- **WARNING** (continuity): 5 extreme price moves (> 5 sigma) detected

## 2025-10-19T17:40:26.468895
**Symbol:** SPY

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'SMA_50', 'SMA_200']
- **WARNING** (continuity): 5 extreme price moves (> 5 sigma) detected

## 2025-10-19T17:49:07.393966
**Symbol:** SPY

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'SMA_20', 'SMA_50', 'SMA_200', 'RSI', 'BB_upper', 'BB_middle', 'BB_lower', 'ATR']
- **WARNING** (continuity): 6 extreme price moves (> 5 sigma) detected

## 2025-10-19T17:49:07.920050
**Symbol:** QQQ

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'SMA_20', 'SMA_50', 'SMA_200', 'RSI', 'BB_upper', 'BB_middle', 'BB_lower', 'ATR']
- **WARNING** (continuity): 3 extreme price moves (> 5 sigma) detected

## 2025-10-19T17:49:08.299810
**Symbol:** IWM

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'SMA_20', 'SMA_50', 'SMA_200', 'RSI', 'BB_upper', 'BB_middle', 'BB_lower', 'ATR']
- **WARNING** (continuity): 4 extreme price moves (> 5 sigma) detected

## 2025-10-19T18:16:52.468815
**Symbol:** SPY

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 6 extreme price moves (> 5 sigma) detected

## 2025-10-19T18:16:52.794667
**Symbol:** QQQ

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 3 extreme price moves (> 5 sigma) detected

## 2025-10-19T18:16:53.091038
**Symbol:** IWM

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 4 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:37.789968
**Symbol:** AAPL

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 4 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:38.310775
**Symbol:** ABBV

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 5 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:38.599432
**Symbol:** AMD

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']

## 2025-10-19T21:25:39.007050
**Symbol:** AXP

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 7 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:39.418037
**Symbol:** BAC

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 5 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:39.876335
**Symbol:** BMY

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 3 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:40.318562
**Symbol:** COP

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 5 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:40.756280
**Symbol:** CVS

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 6 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:41.272172
**Symbol:** CVX

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 5 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:47.953972
**Symbol:** DFS
**Date range:** 2020-01-01 to 2024-12-31
**Error:** No data returned for DFS
**Resolution:** Failed after 3 retries

## 2025-10-19T21:25:54.449296
**Symbol:** DVN
**Date range:** 2020-01-01 to 2024-12-31
**Error:** Validation failed for DVN
**Resolution:** Failed after 3 retries

## 2025-10-19T21:25:54.702652
**Symbol:** GOOGL

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 1 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:55.111183
**Symbol:** GS

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 7 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:55.473880
**Symbol:** HD

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 4 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:55.779892
**Symbol:** INTC

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 4 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:56.207000
**Symbol:** JNJ

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 6 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:56.621495
**Symbol:** JPM

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 7 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:57.197036
**Symbol:** KO

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 5 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:57.650128
**Symbol:** LLY

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 6 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:57.993551
**Symbol:** LOW

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 5 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:58.218668
**Symbol:** LULU

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 3 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:58.479419
**Symbol:** MA

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 6 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:58.900117
**Symbol:** MCD

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 6 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:25:59.560892
**Symbol:** META

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 6 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:00.032457
**Symbol:** MPC

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 9 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:00.328380
**Symbol:** MS

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 5 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:00.570656
**Symbol:** MSFT

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 2 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:00.825186
**Symbol:** NKE

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 8 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:01.021471
**Symbol:** NVDA

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 2 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:01.319486
**Symbol:** NVO

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 3 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:01.630026
**Symbol:** OXY

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 4 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:01.953107
**Symbol:** PEP

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 6 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:08.369368
**Symbol:** PFE
**Date range:** 2020-01-01 to 2024-12-31
**Error:** Validation failed for PFE
**Resolution:** Failed after 3 retries

## 2025-10-19T21:26:08.630753
**Symbol:** PSX

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 3 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:08.984219
**Symbol:** SLB

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 3 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:09.236377
**Symbol:** UNH

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 6 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:09.447642
**Symbol:** V

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 5 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:09.999695
**Symbol:** XOM

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 4 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:10.329542
**Symbol:** YUM

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 4 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:39.820475
**Symbol:** DFS
**Date range:** 2020-01-01 to 2024-12-31
**Error:** No data returned for DFS
**Resolution:** Failed after 3 retries

## 2025-10-19T21:26:40.071246
**Symbol:** DVN

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 4 extreme price moves (> 5 sigma) detected

## 2025-10-19T21:26:46.390471
**Symbol:** PFE
**Date range:** 2020-01-01 to 2024-12-31
**Error:** Validation failed for PFE
**Resolution:** Failed after 3 retries

## 2025-10-19T21:27:16.957107
**Symbol:** DFS
**Date range:** 2020-01-01 to 2024-12-31
**Error:** No data returned for DFS
**Resolution:** Failed after 3 retries

## 2025-10-19T21:27:17.345157
**Symbol:** PFE

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change']
- **WARNING** (continuity): 2 extreme price moves (> 5 sigma) detected

## 2025-10-19T22:30:54.344450
**Symbol:** SPY

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'BB_upper', 'BB_middle', 'BB_lower', 'RSI']
- **WARNING** (continuity): 6 extreme price moves (> 5 sigma) detected

## 2025-10-20T02:26:26.153546
**Symbol:** AAPL
**Date range:** 2024-01-01 to 2025-10-20
**Error:** No data returned for AAPL
**Resolution:** Failed after 3 retries

## 2025-10-20T02:26:32.701012
**Symbol:** META
**Date range:** 2024-01-01 to 2025-10-20
**Error:** No data returned for META
**Resolution:** Failed after 3 retries

## 2025-10-20T02:26:40.258964
**Symbol:** AMZN
**Date range:** 2024-01-01 to 2025-10-20
**Error:** No data returned for AMZN
**Resolution:** Failed after 3 retries

## 2025-10-20T02:26:46.786881
**Symbol:** NFLX
**Date range:** 2024-01-01 to 2025-10-20
**Error:** No data returned for NFLX
**Resolution:** Failed after 3 retries

## 2025-10-20T02:26:53.336307
**Symbol:** GOOGL
**Date range:** 2024-01-01 to 2025-10-20
**Error:** No data returned for GOOGL
**Resolution:** Failed after 3 retries

## 2025-10-20T02:26:59.876660
**Symbol:** NVDA
**Date range:** 2024-01-01 to 2025-10-20
**Error:** No data returned for NVDA
**Resolution:** Failed after 3 retries

## 2025-10-20T02:28:43.267712
**Symbol:** AAPL
**Date range:** 2024-01-01 to 2025-10-18
**Error:** No data returned for AAPL
**Resolution:** Failed after 3 retries

## 2025-10-20T02:28:49.549193
**Symbol:** META
**Date range:** 2024-01-01 to 2025-10-18
**Error:** No data returned for META
**Resolution:** Failed after 3 retries

## 2025-10-20T02:28:55.842368
**Symbol:** AMZN
**Date range:** 2024-01-01 to 2025-10-18
**Error:** No data returned for AMZN
**Resolution:** Failed after 3 retries

## 2025-10-20T02:29:02.134193
**Symbol:** NFLX
**Date range:** 2024-01-01 to 2025-10-18
**Error:** No data returned for NFLX
**Resolution:** Failed after 3 retries

## 2025-10-20T02:29:08.424648
**Symbol:** GOOGL
**Date range:** 2024-01-01 to 2025-10-18
**Error:** No data returned for GOOGL
**Resolution:** Failed after 3 retries

## 2025-10-20T02:29:14.725976
**Symbol:** NVDA
**Date range:** 2024-01-01 to 2025-10-18
**Error:** No data returned for NVDA
**Resolution:** Failed after 3 retries

## 2025-10-20T02:29:37.110758
**Symbol:** AAPL
**Date range:** 2024-01-01 to 2024-12-31
**Error:** No data returned for AAPL
**Resolution:** Failed after 3 retries

## 2025-10-20T02:32:44.363076
**Symbol:** AAPL
**Date range:** 2024-01-01 to 2024-10-18
**Error:** No data returned for AAPL
**Resolution:** Failed after 3 retries

## 2025-10-20T02:35:36.430018
**Symbol:** AAPL

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'SMA_15', 'SMA_30']
- **WARNING** (continuity): 2 extreme price moves (> 5 sigma) detected

## 2025-10-20T02:35:36.609331
**Symbol:** META

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'SMA_15', 'SMA_30']
- **WARNING** (continuity): 2 extreme price moves (> 5 sigma) detected

## 2025-10-20T02:35:36.765999
**Symbol:** AMZN

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'SMA_15', 'SMA_30']
- **WARNING** (continuity): 1 extreme price moves (> 5 sigma) detected

## 2025-10-20T02:35:36.926525
**Symbol:** NFLX

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'SMA_15', 'SMA_30']
- **WARNING** (continuity): 2 extreme price moves (> 5 sigma) detected

## 2025-10-20T02:35:37.037022
**Symbol:** GOOGL

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'SMA_15', 'SMA_30']
- **WARNING** (continuity): 2 extreme price moves (> 5 sigma) detected

## 2025-10-20T02:35:37.159812
**Symbol:** NVDA

- **WARNING** (completeness): Missing values in columns: ['Returns', 'Log_Returns', 'Volume_Change', 'SMA_15', 'SMA_30']
- **WARNING** (continuity): 2 extreme price moves (> 5 sigma) detected
