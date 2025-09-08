import requests
import os
import hashlib
import mimetypes
from urllib.parse import urlparse
from pathlib import Path
import time

class UbuntuImageFetcher:
    """
    Ubuntu-inspired image fetcher that embodies the principles of:
    - Community: Connecting to the global web
    - Respect: Graceful error handling and safe practices
    - Sharing: Organizing images for later use
    - Practicality: Serving real needs with robust functionality
    """
    
    def __init__(self, directory="Fetched_Images"):
        self.directory = directory
        self.downloaded_hashes = set()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Ubuntu-Image-Fetcher/1.0 (Educational Purpose)'
        })
        self._load_existing_hashes()
    
    def _load_existing_hashes(self):
        """Load hashes of existing files to prevent duplicates"""
        if os.path.exists(self.directory):
            for filename in os.listdir(self.directory):
                filepath = os.path.join(self.directory, filename)
                if os.path.isfile(filepath):
                    try:
                        with open(filepath, 'rb') as f:
                            content = f.read()
                            file_hash = hashlib.md5(content).hexdigest()
                            self.downloaded_hashes.add(file_hash)
                    except Exception:
                        continue
    
    def _is_safe_content_type(self, content_type):
        """Check if the content type is a safe image format"""
        safe_types = [
            'image/jpeg', 'image/jpg', 'image/png', 'image/gif', 
            'image/webp', 'image/bmp', 'image/svg+xml'
        ]
        return any(safe_type in content_type.lower() for safe_type in safe_types)
    
    def _get_file_extension(self, content_type, url):
        """Get appropriate file extension based on content type or URL"""
        if content_type:
            extension = mimetypes.guess_extension(content_type.split(';')[0])
            if extension:
                return extension
        
        # Fallback to URL extension
        parsed_url = urlparse(url)
        path_ext = os.path.splitext(parsed_url.path)[1]
        if path_ext:
            return path_ext
        
        return '.jpg'  # Default fallback
    
    def _generate_filename(self, url, content_type=None):
        """Generate an appropriate filename from URL or content type"""
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        
        if not filename or '.' not in filename:
            # Generate filename from domain and timestamp
            domain = parsed_url.netloc.replace('.', '_')
            timestamp = int(time.time())
            extension = self._get_file_extension(content_type, url)
            filename = f"{domain}_{timestamp}{extension}"
        
        return filename
    
    def _check_content_safety(self, response):
        """Implement safety checks for downloaded content"""
        # Check content type
        content_type = response.headers.get('content-type', '')
        if not self._is_safe_content_type(content_type):
            raise ValueError(f"Unsafe content type: {content_type}")
        
        # Check file size (limit to 50MB)
        content_length = response.headers.get('content-length')
        if content_length and int(content_length) > 50 * 1024 * 1024:
            raise ValueError("File too large (>50MB)")
        
        # Check actual content size
        if len(response.content) > 50 * 1024 * 1024:
            raise ValueError("Downloaded content too large (>50MB)")
        
        return content_type
    
    def _is_duplicate(self, content):
        """Check if the content is a duplicate based on MD5 hash"""
        content_hash = hashlib.md5(content).hexdigest()
        return content_hash in self.downloaded_hashes
    
    def fetch_image(self, url):
        """
        Fetch a single image from the provided URL with safety checks
        """
        try:
            print(f"🌐 Connecting to: {url}")
            
            # Create directory if it doesn't exist
            os.makedirs(self.directory, exist_ok=True)
            
            # Fetch the image with timeout and stream for large files
            response = self.session.get(url, timeout=10, stream=True)
            response.raise_for_status()
            
            # Safety checks
            content_type = self._check_content_safety(response)
            
            # Download content
            content = response.content
            
            # Check for duplicates
            if self._is_duplicate(content):
                print(f"⚠️  Duplicate detected, skipping: {url}")
                return False
            
            # Generate appropriate filename
            filename = self._generate_filename(url, content_type)
            filepath = os.path.join(self.directory, filename)
            
            # Handle filename conflicts
            counter = 1
            original_name, ext = os.path.splitext(filename)
            while os.path.exists(filepath):
                filename = f"{original_name}_{counter}{ext}"
                filepath = os.path.join(self.directory, filename)
                counter += 1
            
            # Save the image
            with open(filepath, 'wb') as f:
                f.write(content)
            
            # Add hash to prevent future duplicates
            content_hash = hashlib.md5(content).hexdigest()
            self.downloaded_hashes.add(content_hash)
            
            # Success output
            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")
            print(f"📊 File size: {len(content):,} bytes")
            print(f"🎨 Content type: {content_type}")
            
            return True
            
        except requests.exceptions.Timeout:
            print(f"✗ Connection timeout: {url}")
            return False
        except requests.exceptions.ConnectionError:
            print(f"✗ Connection error: Unable to reach {url}")
            return False
        except requests.exceptions.HTTPError as e:
            print(f"✗ HTTP error {response.status_code}: {e}")
            return False
        except ValueError as e:
            print(f"✗ Safety check failed: {e}")
            return False
        except PermissionError:
            print(f"✗ Permission denied: Cannot write to {self.directory}")
            return False
        except Exception as e:
            print(f"✗ Unexpected error: {e}")
            return False
    
    def fetch_multiple_images(self, urls):
        """
        Fetch multiple images from a list of URLs
        """
        successful = 0
        total = len(urls)
        
        print(f"🚀 Starting batch download of {total} images...\n")
        
        for i, url in enumerate(urls, 1):
            print(f"[{i}/{total}] ", end="")
            if self.fetch_image(url.strip()):
                successful += 1
            print()  # Add spacing between downloads
        
        print(f"📈 Batch complete: {successful}/{total} images successfully downloaded")
        return successful

def display_ubuntu_banner():
    """Display the Ubuntu philosophy banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                   Ubuntu Image Fetcher                       ║
║              "I am because we are"                           ║
║                                                              ║
║  A tool for mindfully collecting images from the web        ║
║  Embodying Ubuntu principles of community and respect       ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)

def get_urls_from_user():
    """Get URLs from user input"""
    print("Enter image URLs (one per line, or comma-separated):")
    print("Press Enter twice when finished, or type 'quit' to exit\n")
    
    urls = []
    while True:
        url_input = input("URL: ").strip()
        
        if url_input.lower() == 'quit':
            return None
        
        if not url_input:
            if urls:
                break
            else:
                continue
        
        # Handle comma-separated URLs
        if ',' in url_input:
            new_urls = [url.strip() for url in url_input.split(',') if url.strip()]
            urls.extend(new_urls)
        else:
            urls.append(url_input)
    
    return urls

def main():
    """Main function implementing the Ubuntu Image Fetcher"""
    display_ubuntu_banner()
    
    # Initialize the fetcher
    fetcher = UbuntuImageFetcher()
    
    while True:
        # Get URLs from user
        urls = get_urls_from_user()
        
        if urls is None:
            print("\n🙏 Thank you for using Ubuntu Image Fetcher")
            print("Connection strengthened. Community enriched.")
            break
        
        if not urls:
            print("No URLs provided. Please try again.\n")
            continue
        
        # Fetch images
        if len(urls) == 1:
            success = fetcher.fetch_image(urls[0])
        else:
            success = fetcher.fetch_multiple_images(urls)
        
        if success:
            print(f"\n🌍 Images organized in '{fetcher.directory}' directory")
            print("Connection strengthened. Community enriched.\n")
        
        # Ask if user wants to continue
        continue_choice = input("\nWould you like to fetch more images? (y/n): ").strip().lower()
        if continue_choice not in ['y', 'yes']:
            print("\n🙏 Thank you for using Ubuntu Image Fetcher")
            print("Connection strengthened. Community enriched.")
            break
        print()

if __name__ == "__main__":
    main()