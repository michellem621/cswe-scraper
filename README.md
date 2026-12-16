# CSWE Practicum Directors Scraper

A Python web scraper I built for my research internship at Northeastern's
Institute for Health Equity and Social Justice Research. It compiles a
recruitment list of field/practicum directors from the CSWE accredited
social work program directory for a survey on practicum placements.

## What it does
- Scrapes 1,200+ accredited social work program listings
- Extracts practicum director contact information, producing a list of 793 directors
- Cleans and deduplicates the results and exports a structured CSV

## Design choices
- **Caching:** saves fetched pages locally so reruns don't re-request the site
- **Rate limiting:** spaces out requests to avoid overloading the server
- **robots.txt compliance:** only requests pages the site allows

## Tech
Python, Requests, BeautifulSoup

## Running it
```
pip install requests beautifulsoup4
python scraper.py
```

## Note
The scraped data and cached pages are not included in this repo because they
contain personal contact information.
