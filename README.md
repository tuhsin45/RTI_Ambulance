# RTI Studies Dashboard

Interactive dashboard showing results from two road traffic injury case-control studies.

## Setup

```powershell
python -m pip install -r requirements.txt
python extract_results.py
streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Studies

1. **Ambulance Transport Effect** — Does ambulance transport improve survival?
2. **Night vs Day EMS** — Do night arrivals have higher mortality?

## Features

- Interactive charts and metrics
- Odds ratios with confidence intervals
- Statistical significance indicators
- Simple, concise language
