# TrafficIQ — Website Traffic Sources

A modern multi-page website traffic analytics dashboard built with Python, Streamlit, Pandas and Plotly.

## Features

- Executive overview with visits, conversions, conversion rate and weighted bounce rate
- Date and traffic-source filters
- Daily traffic trend and source contribution charts
- Channel analysis by source and medium
- Campaign performance scorecard
- Reach-versus-conversion efficiency scatter plot
- Audience analysis by device and landing page
- Landing-page conversion and bounce-rate scorecard
- Source/device heatmap
- CSV upload with required-column and data validation
- Downloadable acquisition report and complete dataset
- Included fictional sample dataset

## Project structure

```text
Website_Traffic_Sources/
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── traffic.csv
```

## Run on Windows

1. Install Python 3.10 or newer from https://www.python.org/downloads/.
2. Extract the ZIP file.
3. Open PowerShell in the extracted project folder.
4. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

5. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks script execution:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

6. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

7. Run the app:

   ```powershell
   python -m streamlit run app.py
   ```

8. Open the local URL shown in the terminal, usually `http://localhost:8501`.

## CSV format

The uploaded CSV must contain:

| Column | Description |
|---|---|
| Date | Date of the traffic record |
| Source | Acquisition source, e.g. Search, Social |
| Medium | Channel medium, e.g. Organic, Paid |
| Campaign | Campaign name |
| Device | Desktop, Mobile or Tablet |
| Landing Page | Page first visited |
| Visits | Number of visits |
| Conversions | Number of attributed conversions |
| Bounce Rate | Percentage from 0 to 100 |

Dates must be parseable by Pandas. Visits, Conversions and Bounce Rate must be numeric. Visits and Conversions cannot be negative, and Bounce Rate must be between 0 and 100.

## Notes

- The included data is fictional and intended for demonstration, not live website tracking.
- The dashboard analyzes uploaded or sample CSV data; it does not connect to Google Analytics or collect live visitor data.
- Uploaded data is held in the current Streamlit session. Download the CSV to preserve it.

## Resume description

Developed **TrafficIQ**, an interactive website traffic analytics dashboard using Python, Pandas, Streamlit and Plotly. Implemented acquisition-channel analysis, conversion tracking, campaign performance reporting, device and landing-page insights, interactive visualizations, CSV validation and downloadable reports.
