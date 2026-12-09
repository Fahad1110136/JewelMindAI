# JewelMind AI

**FYP-I Implementation: Data Pipeline, Machine Learning, and Full-Stack Integration**

**Team:** M. Fahad Idrees (23L-0533), Areeb Ahmed (23L-0783), Faizan Ashfaq (23L-3091)  
**Supervisor:** Ms. Rubab Anam Janjua  
**Domain:** Artificial (Imitation) Jewelry Retail in Pakistan

## Project Overview
Small artificial jewelry businesses run on handwritten registers and guesswork, tying up capital in slow-moving stock and missing sales during seasonal peaks (Eid, wedding season). JewelMind AI is a web-based business management and decision-support system designed to replace manual record-keeping with data-driven inventory and purchasing decisions.

## FYP-I Architecture (Implemented)
For FYP-I, we successfully implemented a complete, end-to-end decoupled architecture:

1. **Data Pipeline (Python / Pandas):** 
   - Loads and validates 104-week primary data collection templates.
   - Cleans data and outputs aggregated JSON summaries.
2. **Machine Learning (Scikit-Learn):** 
   - Forecasts next-week category demand using a Random Forest Regressor.
   - Benchmarked against a Moving-Average Baseline using Mean Absolute Error (MAE).
3. **Backend Microservice (FastAPI):**
   - Provides REST API endpoints for summary, forecast, and inventory.
   - Implements JWT Authentication and Role-Based Access Control (Owner vs. Staff).
4. **Frontend (Vanilla JS / HTML / CSS):**
   - Dynamic dashboard reading from the API.
   - Role-based UI (Staff cannot add inventory).
   - Live "Sell" transactions with dynamic Low-Stock alerts.
5. **Testing (Pytest):**
   - 15 automated test cases ensuring data integrity, schema validation, and pipeline reproducibility.

## Honest Limitations (FYP-I Status)
The current dataset consists of **11 weeks** of owner-recollection data (110 filled rows). 
- **No synthetic data** was used for the final results.
- Because 11 weeks provides only 4 training weeks per category, the Random Forest overfits. 
- The Moving-Average Baseline beats the Random Forest in 6 out of 10 categories. 
- We explicitly flag this limitation in our UI and API as "Preliminary." Seasonal features (Eid, Weddings) are planned for FYP-II when more data is collected.

## Tech Stack
- **Data/ML:** Python 3, Pandas, Scikit-Learn
- **Backend:** FastAPI, Uvicorn, Pydantic, python-jose (JWT), Passlib
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (Fetch API, SVG Charts)
- **Testing:** Pytest

## Setup & Installation

### 1. Clone & Install
```bash
git clone https://github.com/Fahad1110136/JewelMindAI.git
cd JewelMindAI
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt