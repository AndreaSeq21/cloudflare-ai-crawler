# Testing Guide

## Quick Start

### 1. **Test the Mock Crawler** (No setup required)
```bash
source venv/bin/activate
python3 -m crawler.cloudflare_crawl_mock
```
This simulates the Cloudflare API and is perfect for POC/development.

### 2. **Diagnose Your API Setup**
```bash
source venv/bin/activate
python3 tests/diagnose_api.py
```
This checks your Cloudflare credentials and Browser Rendering access.

### 3. **Quick Test of Real API** (After setup)
```bash
source venv/bin/activate
python3 tests/quick_test.py
```
Tests actual Browser Rendering crawl once your token is properly configured.

### 4. **Full API Test** (After setup)
```bash
source venv/bin/activate
python3 tests/test_real_api.py
```
Comprehensive test of the real API with multiple URLs.

## Setting Up Browser Rendering

If you haven't enabled Browser Rendering yet:

1. See **BROWSER_RENDERING_SETUP.md** for detailed instructions
2. Create an API token with "Browser Rendering - Edit" permission
3. Update `CLOUDFLARE_API_TOKEN` in `.env`
4. Run `python3 tests/diagnose_api.py` to verify

## Running the Full Pipeline

Once everything is set up:

```bash
# Using real API
source venv/bin/activate
python3 -m backend.pipeline

# Or using mock (no setup needed)
python3 << 'EOF'
from backend.pipeline import CrawlPipeline
pipeline = CrawlPipeline(use_mock=True)
result = pipeline.run("https://docs.python.org", limit=3)
EOF
```

## Troubleshooting

### Getting 401 errors on Browser Rendering?
- Your token doesn't have "Browser Rendering" permission
- See BROWSER_RENDERING_SETUP.md
- Run diagnostic: `python3 tests/diagnose_api.py`

### Want to use mock for development?
- Run `python3 -m crawler.cloudflare_crawl_mock`
- Or set `use_mock=True` in pipeline
- No credentials needed!

### Need to test embeddings/vector DB?
- Set `OPENAI_API_KEY` in `.env` for embeddings
- Set `PINECONE_API_KEY` in `.env` for vector storage
- Otherwise they gracefully degrade to mock/disabled
