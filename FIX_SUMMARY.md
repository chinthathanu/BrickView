# Fix Summary: NoneType Formatting Error and Plotly Scatter Width Error

## Issues Fixed

### 1. NoneType Formatting Error (Average_Loan_Amount)

**Problem:**
- The `Average_Loan_Amount` column in the Buyer Insights page could contain NULL/NaN values
- Attempting to format these values with `"${:,.2f}"` caused a `TypeError: unsupported format string passed to NoneType.__format__`

**Solution:**
- Added null handling before applying the style format:
  ```python
  loan_amount["Average_Loan_Amount"] = loan_amount["Average_Loan_Amount"].fillna(0)
  ```
- This fills any NULL values with 0 before formatting, preventing the TypeError

**Location:** `src/app.py`, Buyer Insights section, "Average Loan Amount by Buyer Type" chart

---

### 2. Plotly Scatter Width Error

**Problem:**
- Using `fig.update_traces(line_color='#667eea', width=3)` caused a Plotly error:
  - "Invalid property 'width' for Scatter traces"
- For Plotly Scatter traces, line width must be set via `line=dict(width=...)`, not as a top-level parameter

**Solution:**
- Changed from:
  ```python
  fig.update_traces(line_color='#667eea', width=3)
  ```
- To:
  ```python
  fig.update_traces(line=dict(color='#667eea', width=3))
  ```

**Location:** `src/app.py`, Sales & Market section, "Monthly Sales Trend" chart

---

## How to Verify

### Quick Test Steps:
1. **Navigate to Buyer Insights page**
   - The "Average Loan Amount by Buyer Type" table should load without TypeError
   - Values should be properly formatted as currency (e.g., "$150,000.00")

2. **Navigate to Sales & Market page**
   - The "Monthly Sales Trend" line chart should render correctly
   - Line should appear with the specified color (#667eea) and width (3px)

3. **Check terminal logs**
   - No errors should appear when navigating between pages

### Run the Dashboard:
```bash
cd /Users/satyapunnamaneni/data-science-template/BrickView
streamlit run src/app.py
```

---

## Files Modified
- `src/app.py` - Both fixes applied

## Changes Summary
| Issue | Line # | Before | After |
|-------|--------|--------|-------|
| Null handling | ~820 | N/A | `loan_amount["Average_Loan_Amount"].fillna(0)` |
| Plotly width | ~600 | `width=3` (top-level) | `line=dict(color='#667eea', width=3)` |

