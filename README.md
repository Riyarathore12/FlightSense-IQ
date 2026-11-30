# FlightSense IQ | Day 15/30
Historical US aviation intelligence using ASA Data Expo 2009, 2008 US DOT flight records. Source: https://stat-computing.org/dataexpo/2009/the-data.html . Download 2008.csv.bz2 from the source or its archive; no synthetic data included. Large file (~100 MB compressed); processing requires several GB RAM. Historical, not live. Airline codes are historical.

## Run
`pip install -r requirements.txt` then `python ingest.py /path/to/2008.csv.bz2` then `streamlit run app.py`.

Prediction uses logistic regression, scheduled features only, chronological holdout, capped training/test samples. Predicts arrival delay >=15 minutes conditional on completed, non-diverted flights. No real-time weather or causal claims. SQL lab includes 25 predefined questions on filtered data. SQLite is in-memory and large selections may take time. Route rankings are tables, not geographic maps. No API or generative AI dependency.

## Screenshots
Run capture.py while server is running, review images, then add them to README and commit.

<!-- SCREENSHOTS START -->
## 📸 Dashboard Screenshots

### 01 Overview

![01 Overview](screenshots/01_Overview.png)

<!-- SCREENSHOTS END -->
