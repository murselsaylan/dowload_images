# Async Image Downloader

`download_images.py` is a lightweight, fully asynchronous image downloader that consumes a curated list of direct image URLs and saves the files locally with safe filenames.

## Key Features
- Async pipeline built with `asyncio`, `aiohttp`, and `aiofiles` for maximum throughput.
- Semaphore-based concurrency control (default 16) to protect your network and the remote host.
- Automatic retries with exponential backoff for resilient transfers.
- Smart filename sanitization plus MIME-aware extension fixes.
- Skips files that already exist, so interrupted runs can be resumed safely.

## Requirements
- Python 3.9+
- Packages listed in `requirements.txt` (install with `pip install -r requirements.txt`).

## Quick Setup
```powershell
# (Optional) create a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

## Usage
Prepare a `urls.txt` file that contains one permitted image URL per line. Comment lines that start with `#` are ignored.

```powershell
python download_images.py \
  --urls urls.txt \
  --out downloads \
  --concurrency 16
```

### Command Arguments
- `--urls`: Path to the text file that stores the URL list (default `urls.txt`).
- `--out`: Output directory for downloaded files (default `downloads`).
- `--concurrency`: Maximum concurrent downloads. Tune this based on your bandwidth and the target server's limits.

## Using the Pexels Search Helper
If you do not already have a URL list, you can generate one on the fly via `search_download.py`, which consumes the official Pexels API.

1. Sign up at https://www.pexels.com/api/ and grab your API key.
2. Run the helper with your keyword, desired count, output folder, and API key:

```powershell
python search_download.py "middle east woman" --count 2000 --out middle_east_women --key "YOUR_PEXELS_API_KEY"
```

The command downloads images directly into the specified folder without needing `urls.txt`. Respect Pexels' rate limits and licensing terms when choosing your query and count.

### Recommended Workflow
1. Build a whitelist of URLs that you are legally allowed to download.
2. Run a small test (3-5 URLs) to verify connectivity and output structure.
3. Increase concurrency gradually for large batches (common range: 8-16 on consumer connections).
4. Monitor the console output; each line indicates success (`OK`) or failure (`ERR`) along with the saved filename or error message.

## File Reference
- `download_images.py`: Async CLI downloader.
- `urls.txt`: Sample placeholder for your URL list (not committed by default).

## Troubleshooting
- **`URL file not found`**: Check the `--urls` path.
- **`failed after 3 retries`**: The remote server refused the request or timed out. Verify the URL, ensure you have permission, and consider lowering concurrency.
- **Windows event loop warnings**: The script automatically switches to `WindowsSelectorEventLoopPolicy`; no manual action is required.

## Legal & Ethical Use
Only download images that you have explicit rights or licenses to access. Respect each platform's Terms of Service and avoid scraping endpoints that forbid automation.
