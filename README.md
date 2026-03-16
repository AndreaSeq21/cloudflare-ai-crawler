# cloudflare-ai-crawler

A proof-of-concept (POC) system that crawls websites using Cloudflare's Browser Rendering API and processes content to extract structured text and metadata.

## 📋 Overview

This project demonstrates a streamlined pipeline for:
1. **Web Crawling** - Using Cloudflare's Browser Rendering API to fetch websites with JavaScript rendering
2. **Content Processing** - Extracting text, cleaning, and splitting into sections with metadata extraction

## 🏗️ Project Structure

```
cloudflare-ai-crawler/
├── crawler/                      # Web crawling modules
│   ├── cloudflare_crawl.py      # Real Cloudflare Browser Rendering API
│   └── cloudflare_crawl_mock.py # Mock crawler for testing (no API key needed)
├── backend/                      # Core processing pipeline
│   ├── processor.py             # Content processing & text extraction
│   └── pipeline.py              # Orchestrates crawl and process
├── tests/                        # Testing & diagnostic scripts
│   ├── test_real_api.py         # Real API testing
│   ├── diagnose_api.py          # API authentication diagnostics
│   └── quick_test.py            # Quick functionality tests
├── .env.example                 # Template for environment variables
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🚀 What It Does

### Step 1: Crawling (Real or Mock)
The crawler fetches a website and extracts markdown content:
- **Real API**: Uses Cloudflare Browser Rendering API with JavaScript execution
- **Mock Mode**: Returns sample data from Python docs and MDN docs (for testing)
- Output: Structured pages with URLs and markdown content

**Example Output:**
```python
{
    "url": "https://docs.python.org/3/",
    "markdown": "# Python 3 Documentation\n\n## Getting Started\n...",
    "status": "completed"
}
```

### Step 2: Processing
Content processor cleans and structures the extracted text:
- Removes extra whitespace and formatting artifacts
- Extracts metadata (title, word count, section count)
- Splits content into logical sections by headers
- Output: Processed pages with metadata

**Example Output:**
```python
{
    "url": "https://docs.python.org/3/",
    "markdown": "# Python 3 Documentation\n\n## Getting Started\n...",
    "metadata": {
        "title": "Python 3 Documentation",
        "word_count": 1523,
        "sections_count": 5
    }
}
```

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.9+
- Cloudflare account with Browser Rendering API access

### 1. Clone and Setup Environment

```bash
# Clone the repository
git clone <repo-url>
cd cloudflare-ai-crawler

# Create Python virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Credentials

Copy the example environment file and add your credentials:

```bash
cp .env.example .env
```

Edit `.env` and add:

```env
# Required: Cloudflare Browser Rendering API
CLOUDFLARE_ACCOUNT_ID=your_account_id
CLOUDFLARE_API_TOKEN=your_api_token
```

**How to get credentials:**

- **Cloudflare API Token**: [Create in Cloudflare Dashboard](https://dash.cloudflare.com/?to=/:account/api-tokens) (requires "Browser Rendering - Edit" scope)

### 3. Verify Setup (Optional)

Test Cloudflare API connectivity:

```bash
source venv/bin/activate
python3 tests/diagnose_api.py
```

## 📖 Usage

### Run Full Pipeline

Execute the complete crawl→process workflow:

```bash
source venv/bin/activate
python3 -m backend.pipeline
```

This will:
1. Crawl `https://docs.python.org` with Cloudflare API
2. Process the extracted content and extract metadata

**Expected Output:**
```
======================================================================
CRAWL PIPELINE
======================================================================

[Step 1] CRAWLING
Crawling https://docs.python.org (limit=3)
✓ Crawled 3 pages

[Step 2] PROCESSING
Processing 3 pages
✓ Processed 3 pages

======================================================================
PIPELINE SUMMARY
======================================================================

[1] Python 3 Documentation
    URL: https://docs.python.org/3/
    Words: 1523
    Sections: 5

[2] What's New In Python 3.12
    URL: https://docs.python.org/3.12/whatsnew/3.12.html
    Words: 2847
    Sections: 8

[3] Installing Python Modules
    URL: https://docs.python.org/3/installing/index.html
    Words: 1205
    Sections: 4

Pipeline Results:
  Crawled: 3 pages
  Processed: 3 pages
```

### Use Individual Modules

You can also use individual components:

#### Crawl a Website
```python
from crawler.cloudflare_crawl import crawl_and_process

pages = crawl_and_process("https://example.com", limit=5)
for page in pages:
    print(f"URL: {page['url']}")
    print(f"Content: {page['markdown'][:100]}...")
```

#### Process Content
```python
from backend.processor import ContentProcessor

processor = ContentProcessor()
processed = processor.process_pages(pages)
for page in processed:
    print(f"Title: {page['metadata']['title']}")
    print(f"Word count: {page['metadata']['word_count']}")
    print(f"Sections: {page['metadata']['sections_count']}")
```

### Use Mock Crawler (No API Key Required)
```python
from crawler.cloudflare_crawl_mock import crawl_and_process_mock

pages = crawl_and_process_mock("https://example.com")
# Returns realistic sample data for development
```

## 🧪 Testing

### Run Tests
```bash
# Test real API
python3 tests/test_real_api.py

# Quick functionality test
python3 tests/quick_test.py

# Diagnose API connectivity
python3 tests/diagnose_api.py
```

## 🔧 Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `CLOUDFLARE_ACCOUNT_ID` | ✅ Yes | Your Cloudflare account ID |
| `CLOUDFLARE_API_TOKEN` | ✅ Yes | Cloudflare API token with "Browser Rendering - Edit" scope |

## 📊 Key Features

- **Real Browser Rendering**: JavaScript execution support via Cloudflare API
- **Structured Output**: Metadata extraction (title, word count, section count)
- **Text Cleaning**: Removes artifacts and normalizes whitespace
- **Section Splitting**: Organizes content by headers and structure
- **Development-Friendly**: Mock API included for testing without credentials
- **Lightweight**: No external dependencies for embeddings or vector storage

## 🐛 Troubleshooting

### Cloudflare 401 Unauthorized Error
**Cause**: API token lacks required permissions
**Solution**: 
1. Go to Cloudflare Dashboard → API Tokens
2. Create new token with "Browser Rendering - Edit" scope
3. Add token to `.env` as `CLOUDFLARE_API_TOKEN`
4. Run `python3 tests/diagnose_api.py` to verify

### Cloudflare 429 Too Many Requests
**Cause**: Rate limit exceeded on Cloudflare API
**Solution**:
1. Wait a few minutes before retrying
2. Use mock crawler for development: `from crawler.cloudflare_crawl_mock import crawl_and_process_mock`
3. Check Cloudflare dashboard for rate limit status

### Import Errors
**Cause**: Dependencies not installed
**Solution**:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## 📦 Dependencies

Key packages installed:
- `requests` 2.32.5 - HTTP client for API calls
- `python-dotenv` 1.2.1 - Environment variable management

See `requirements.txt` for full list.

## 🚀 Future Enhancements

- Add support for custom CSS selectors and extraction rules
- Implement caching to avoid re-crawling
- Add scheduling for periodic crawls
- Support for multiple output formats (JSON, Markdown, etc.)
- Batch crawling with multiple URLs
- Add content filtering and deduplication

## 📝 License

[Add your license here]

## 📧 Contact

For questions or feedback, contact the project maintainers.
