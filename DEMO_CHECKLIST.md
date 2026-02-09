# 🎯 BrickView Dashboard - Mentor Demo Checklist

## Quick Demo Flow (5-7 minutes)

### ⏱️ Preparation (Before Demo)
- [ ] Ensure database exists: `db/brickview.db`
- [ ] Verify data loaded: 20,000 listings, 12 cities
- [ ] Open terminal: `streamlit run src/app.py`
- [ ] Browser opens with dashboard

---

## Demo Script

### Step 1: Initial Impression (1 min)
> "Welcome to BrickView - a real estate analytics dashboard built with Streamlit and Plotly."

✅ **Actions:**
- [ ] Show Overview page with KPI cards
- [ ] Point out 3 KPI cards at top
  - Total Listings: ~20,000
  - Total Cities: 12
  - Average Price: ~$400,000
- [ ] Mention gradient cards for visual appeal

✅ **Talking Point:**
> "The dashboard immediately shows key metrics at a glance."

---

### Step 2: City Filter - Multi-City View (1 min)
> "Let's start exploring the data. The default view shows all cities."

✅ **Actions:**
- [ ] City dropdown shows "All" (selected)
- [ ] Show "Property Listings by City" chart
  - 12 bars visible (one per city)
  - Color scale shows intensity
- [ ] Hover over bars to show counts

✅ **Talking Point:**
> "With 'All Cities' selected, we get a comparative view across all markets. Chicago leads with ~3,000 listings."

---

### Step 3: City Filter - Single City View (1 min)
> "Now let's focus on a specific market - Denver."

✅ **Actions:**
- [ ] Select "Denver" from City dropdown
- [ ] Charts update instantly (single bar)
- [ ] KPIs update:
  - Total Listings: ~1,375 (Denver only)
  - Total Cities: 1
  - Avg Price: ~$450,000 (Denver prices)

✅ **Talking Point:**
> "Filtering to Denver shows market-specific data. Notice how the average price changes - Denver is a premium market."

---

### Step 4: Property Type Filter (1 min)
> "Let's also filter by property type."

✅ **Actions:**
- [ ] Select "Condo" from Property Type dropdown
- [ ] Charts update to show only condos
- [ ] Context caption updates:
  - "Showing results for: Denver | Condo | [Date Range]"

✅ **Talking Point:**
> "The filters are interconnected and update all charts in real-time. This is useful for drilling down into specific segments."

---

### Step 5: Navigate to Property & Pricing (1 min)
> "Let's check the Property & Pricing insights page."

✅ **Actions:**
- [ ] Click "Property & Pricing" in sidebar
- [ ] Show bar charts instead of just tables
- [ ] Point out:
  - Price per Sqft chart
  - Furnishing status impact
  - Box plot for price distribution

✅ **Talking Point:**
> "This page shows pricing analysis. Notice the bar charts and box plots - much better than raw tables."

---

### Step 6: Navigate to Sales & Market (1 min)
> "Now let's look at market dynamics."

✅ **Actions:**
- [ ] Click "Sales & Market"
- [ ] Show:
  - Days on Market by City
  - Monthly Sales Trend
  - Sale-to-List Ratio

✅ **Talking Point:**
> "This helps agents understand market velocity. Properties in some cities sell faster than others."

---

### Step 7: Agent Performance (1 min)
> "Let's see how agents are performing."

✅ **Actions:**
- [ ] Click "Agent Performance"
- [ ] Show:
  - Top agents by deals closed
  - Top agents by revenue
  - Fastest closing agents

✅ **Talking Point:**
> "Managers can use this to identify top performers and recognize or reward them."

---

### Step 8: Buyer Insights (CRITICAL FIX) (1 min)
> "Finally, let's look at buyer insights - now with proper filtering!"

✅ **Actions:**
- [ ] Select City = "All"
- [ ] Show buyer type distribution
- [ ] Select City = "Miami"
- [ ] Show how buyer insights update

✅ **Talking Point:**
> "This was a critical fix - buyer insights now properly filter by city and property type, so you can see if Miami buyers are different from Chicago buyers."

---

## Edge Case Demonstrations

### Empty State Test (30 sec)
> "What happens if we select a rare combination?"

✅ **Actions:**
- [ ] Set Date Range to narrow window
- [ ] Set City to "Denver"
- [ ] Set Property Type to "Studio"
- [ ] Show friendly empty state message

✅ **Talking Point:**
> "Instead of a blank screen, users get a helpful message guiding them to widen filters."

---

### Reset to Default (30 sec)
> "It's easy to reset."

✅ **Actions:**
- [ ] Select "All" for City, Property Type
- [ ] Reset Date Range
- [ ] Show data returns

✅ **Talking Point:**
> "Users can always reset to see the full picture."

---

## Technical Highlights for Mentor

### "What makes this mentor-ready?"

1. **Real-time filtering** - No page reloads needed
2. **Consistent UX** - Same filter logic across all pages
3. **Visual feedback** - Context caption always shows current filtersGrace
4. **ful degradation** - Empty states are helpful, not confusing
5. **Performance** - Cached data loading for smooth navigation
6. **Production-ready** - Error handling, proper database connections

### Technical Stack
- **Frontend**: Streamlit
- **Visualizations**: Plotly Express & Graph Objects
- **Database**: SQLite
- **Data**: 20,000 realistic listings
- **Performance**: Caching with @st.cache_data

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No data showing | Run `python src/db_setup.py` to rebuild database |
| Missing cities | Check `python src/data_generation.py` ran successfully |
| Slow loading | First load is slow (data caching), subsequent navigation is fast |
| Connection errors | Restart Streamlit server |

---

## Post-Demo Notes

### Files Modified
- `src/app.py` - Complete rewrite with all enhancements
- `FIX_SUMMARY.md` - Documentation of improvements
- `DEMO_CHECKLIST.md` - This file

### Key Improvements Summary
1. ✅ Context captions for filter visibility
2. ✅ KPI cards for immediate insights
3. ✅ Standardized empty states
4. ✅ Fixed Buyer Insights filter application
5. ✅ Enhanced visualizations
6. ✅ Performance optimizations

---

**Demo Time Estimate: 5-7 minutes**

Happy demoing! 🎉

