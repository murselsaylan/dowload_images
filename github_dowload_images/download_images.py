import asyncio  # Library for asynchronous programming
import aiohttp  # Asynchronous library for fast HTTP requests
import aiofiles  # Handles asynchronous file I/O operations
import os
import sys
import hashlib  # Used for hashing to generate unique filenames
from pathlib import Path  # For handling file system paths
from urllib.parse import urlparse, unquote  # For parsing and cleaning URLs

# === CONSTANTS ===
# DEFAULT_OUTPUT_DIR: Default directory to save downloaded images.
# DEFAULT_CONCURRENCY: Maximum number of concurrent downloads (16 is ideal).
# DEFAULT_RETRIES: Number of times to retry if a download fails.
DEFAULT_OUTPUT_DIR = "downloads"
DEFAULT_URLS_FILE = "urls.txt"
DEFAULT_CONCURRENCY = 16
DEFAULT_TIMEOUT = 30
DEFAULT_RETRIES = 3


def safe_filename_from_url(url: str) -> str:
    # === SAFE FILENAME GENERATION ===
    # This function generates a clean filename from complex URLs.
    # Example: 'site.com/image.jpg?user=1' -> 'image.jpg'
    # If no name is found, it hashes the URL to create a unique name.
    parsed = urlparse(url)
    path = unquote(parsed.path)
    name = os.path.basename(path)

    # Strip query parameters from name if present
    # Removes query parameters (after ?) from the filename.
    if "?" in name:
        name = name.split("?")[0]

    # If no usable name, hash the URL
    # If no usable name, hash the URL.
    if not name or name in {"", "/"}:
        digest = hashlib.sha1(url.encode("utf-8")).hexdigest()
        return f"img_{digest}.jpg"

    # Ensure name is safe
    # Ensure filenames are safe (remove invalid characters).
    safe = "".join(c for c in name if c.isalnum() or c in (".", "-", "_"))
    if not safe:
        digest = hashlib.sha1(url.encode("utf-8")).hexdigest()
        return f"img_{digest}.jpg"

    # If no extension, default to .jpg
    # Default to .jpg if no extension is found.
    if "." not in safe:
        safe += ".jpg"
    return safe


async def fetch_and_save(session: aiohttp.ClientSession, url: str, out_dir: Path, semaphore: asyncio.Semaphore, retries: int = DEFAULT_RETRIES) -> tuple[str, bool, str]:
    # === DOWNLOAD WORKER ===
    # This function downloads a single image.
    # Uses a semaphore to limit concurrent downloads to 16.
    # Checks if the file already exists; skips if it does.
    filename = safe_filename_from_url(url)
    dest = out_dir / filename

    if dest.exists():
        return (url, True, "skipped (exists)")

    attempt = 0
    # Semaphore block: Acts like a traffic controller to prevent overloading.
    async with semaphore:
        while attempt <= retries:
            try:
                async with session.get(url) as resp:
                    if resp.status != 200:
                        raise aiohttp.ClientResponseError(
                            status=resp.status, request_info=resp.request_info, history=resp.history
                        )
                    content = await resp.read()
                    # Adjust extension by content-type if needed
                    # Corrects the file extension based on the Content-Type header.
                    ctype = resp.headers.get("Content-Type", "").lower()
                    if ctype.startswith("image/") and "." not in filename:
                        ext = ctype.split("/")[-1]
                        dest = out_dir / (filename + f".{ext}")
                    # Write file
                    # Writes the file to disk asynchronously without blocking.
                    async with aiofiles.open(dest, "wb") as f:
                        await f.write(content)
                return (url, True, f"saved -> {dest.name}")
            except Exception as e:
                attempt += 1
                if attempt > retries:
                    return (url, False, f"failed after {retries} retries: {e}")
                # Wait a bit before retrying (exponential backoff).
                await asyncio.sleep(1.5 * attempt)


async def download_all(urls: list[str], out_dir: Path, concurrency: int) -> None:
    # === MANAGER FUNCTION ===
    # Starts the entire download process.
    # Opens a single 'Session' to download all images efficiently.
    out_dir.mkdir(parents=True, exist_ok=True)
    timeout = aiohttp.ClientTimeout(total=DEFAULT_TIMEOUT)
    connector = aiohttp.TCPConnector(limit_per_host=concurrency)
    semaphore = asyncio.Semaphore(concurrency)

    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
        # Creates a Task for each URL.
        tasks = [fetch_and_save(session, url.strip(), out_dir, semaphore) for url in urls if url.strip()]
        total = len(tasks)
        done = 0
        # Prints status as tasks complete (as_completed).
        for coro in asyncio.as_completed(tasks):
            url, ok, msg = await coro
            done += 1
            status = "OK" if ok else "ERR"
            print(f"[{done}/{total}] {status} {url} - {msg}")


def read_urls_file(path: Path) -> list[str]:
    # === FILE READER ===
    # Reads the URL list file and returns a clean list.
    if not path.exists():
        print(f"URL file not found: {path}")
        return []
    with path.open("r", encoding="utf-8") as f:
        # Ignores comment lines (starting with #).
        return [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]


def main():
    # === MAIN ENTRY POINT ===
    # Program execution starts here.
    # Parses command-line arguments.
    import argparse

    parser = argparse.ArgumentParser(description="Batch image download (allowed URLs only!)")
    parser.add_argument("--urls", default=DEFAULT_URLS_FILE, help="URL list file (default: urls.txt)")
    parser.add_argument("--out", default=DEFAULT_OUTPUT_DIR, help="Output directory (default: downloads)")
    parser.add_argument("--concurrency", type=int, default=DEFAULT_CONCURRENCY, help="Number of concurrent downloads")

    args = parser.parse_args()

    urls_path = Path(args.urls)
    out_dir = Path(args.out)

    urls = read_urls_file(urls_path)
    if not urls:
        print("URL list is empty. Please add allowed image URLs to 'urls.txt'.")
        sys.exit(1)

    # Windows event loop policy fix for asyncio
    # Fix to prevent asyncio crashes on Windows.
    if sys.platform.startswith("win"):
        try:
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        except Exception:
            pass

    asyncio.run(download_all(urls, out_dir, args.concurrency))


if __name__ == "__main__":
    main()
