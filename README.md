# Coastal bloom event summaries

A Python command-line tool for summarizing satellite chlorophyll-a events at **300 m** and **4 km** resolution. It keeps the two products separate so observations of the same coastal feature are never pooled across resolutions.

This public example adapts the annual analysis from my research stay at Xiamen University. It starts from an event catalogue. It does not download satellite images, detect events or identify harmful species. All example records are synthetic.

## Quick start

Use Python 3.9 or newer. No third-party packages are required.

```sh
python3 bloom_events.py --demo
python3 -m unittest -v
python3 bloom_events.py events.csv > annual.csv
```

The demo has two 300 m events in one tile in 2022. Their durations are 2 and 6 days, so the mean is 4 days. Their combined area over time is 10 km²·days. A separate 4 km record for the same year illustrates the effect of grouping by product.

## Input

Provide a UTF-8 CSV file with one row per event. For example:

```csv
resolution,start_year,tile_id,event_id,duration_days,area_days_km2,peak_chl
300m,2022,A,1,2,3,7
300m,2022,A,2,6,7,11
4km,2022,A,1,4,64,5
```

- Use `300m` or `4km`. Event IDs must be unique within each resolution, start year and tile.
- Duration is a positive integer in days. Area over time is the sum of daily areas in km²·days. Peak chlorophyll-a is in mg/m³.
- Choose complete observation years before comparing trends. Events are assigned to their start year, including those crossing a year boundary.

## Interpretation

The output reports event counts, distinct tiles with events, duration, area over time and peak chlorophyll-a. Per-tile values use only tiles with at least one event. They do not measure rates over the full survey area. Years without records are omitted. Differences in coverage, cloud masking and pixel size can affect comparisons.

The original research data and collaborators' processing scripts are excluded from this example.
