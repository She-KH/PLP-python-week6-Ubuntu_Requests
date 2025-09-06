import requests
import os
import hashlib
from urllib.parse import urlparse
from datetime import datetime

# Ubuntu sharing
LOG_FILE = os.path.join("Fetched_Images", "log.txt")

def log_message(message):
    """Append messages to the log file with a timestamp."""
    with open(LOG_FILE, "a") as log:
        timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
        log.write(f"{timestamp} {message}\n")


def fetch_image(url):
    try:
        # Fetch the image with respectful timeout
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()

        # Check important headers before saving
        content_type = response.headers.get("Content-Type", "")
        if "image" not in content_type:
            msg = f"✗ Skipping: {url} (not an image, got {content_type})"
            print(msg)
            log_message(msg)
            return

        # Extract filename from URL or generate one
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename:
            filename = "downloaded_image.jpg"

        # Prevent duplicates using hash of content
        file_hash = hashlib.md5(response.content).hexdigest()
        filename = f"{file_hash[:8]}_{filename}"

        filepath = os.path.join("Fetched_Images", filename)

        if os.path.exists(filepath):
            msg = f"⚠ Skipped duplicate: {filename}"
            print(msg)
            log_message(msg)
            return

        # Save image
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(1024):
                f.write(chunk)

        msg = f"✓ Successfully fetched: {filename} → {filepath}"
        print(msg)
        log_message(msg)

    except requests.exceptions.RequestException as e:
        msg = f"✗ Connection error for {url}: {e}"
        print(msg)
        log_message(msg)
    except Exception as e:
        msg = f"✗ An error occurred with {url}: {e}"
        print(msg)
        log_message(msg)


def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Ensure directory and log file exist
    os.makedirs("Fetched_Images", exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w") as log:
            log.write("Ubuntu Image Fetcher Log\n")
            log.write("A mindful record of shared connections\n\n")

    # Accept multiple URLs
    urls = input("Please enter one or more image URLs (separated by spaces): ").split()

    for url in urls:
        fetch_image(url)

    print("\nConnection strengthened. Community enriched.")
    print(f"📜 Log saved to {LOG_FILE}")


if __name__ == "__main__":
    main()
