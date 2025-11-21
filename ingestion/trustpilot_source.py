import requests
from bs4 import BeautifulSoup
from datetime import datetime
import uuid
from typing import List, Dict, Any
from ingestion.base import DataSource
from utils.logger import logger

class TrustpilotSource(DataSource):
    """Scrapes reviews from Trustpilot for Dyson."""
    
    BASE_URL = "https://www.trustpilot.com/review/www.dyson.com"
    
    def __init__(self, max_pages: int = 5):
        self._source_name = "Trustpilot"
        self.max_pages = max_pages

    @property
    def source_name(self) -> str:
        return self._source_name

    def _parse_date(self, date_str: str) -> str:
        # Trustpilot dates can be "2 days ago", "Sep 25, 2023", etc.
        # This is a simplified parser. In a robust scraper, we'd handle relative dates better.
        # For now, we'll try to parse standard formats or default to today if relative.
        try:
            # Example: "Date of experience: September 04, 2023"
            if "Date of experience:" in date_str:
                date_str = date_str.replace("Date of experience:", "").strip()
            
            # Try parsing "Month DD, YYYY"
            dt = datetime.strptime(date_str, "%B %d, %Y")
            return dt.strftime("%Y-%m-%d")
        except:
            # Fallback for relative dates or parsing errors
            return datetime.now().strftime("%Y-%m-%d")

    def fetch_reviews(self) -> List[Dict[str, Any]]:
        """Scrapes reviews from Trustpilot."""
        reviews = []
        
        for page in range(1, self.max_pages + 1):
            url = f"{self.BASE_URL}?page={page}"
            logger.info(f"Scraping {url}...")
            
            try:
                response = requests.get(url, timeout=10)
                if response.status_code != 200:
                    logger.warning(f"Failed to fetch page {page}: {response.status_code}")
                    continue
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Trustpilot CSS classes change often. We'll try to find review cards generically.
                # Looking for 'article' tags usually works for review cards.
                review_cards = soup.find_all('article')
                
                if not review_cards:
                    logger.warning(f"No review cards found on page {page}. Structure might have changed.")
                    break
                
                for card in review_cards:
                    try:
                        # Extract Text
                        # Usually in a p tag with specific classes or data-service-review-text-typography
                        text_elem = card.find('p', {'data-service-review-text-typography': 'true'})
                        text = text_elem.get_text(strip=True) if text_elem else ""
                        
                        # Extract Rating
                        # Usually an img alt text or data-service-review-rating attribute
                        rating_elem = card.find('div', {'data-service-review-rating': True})
                        rating = int(rating_elem['data-service-review-rating']) if rating_elem else 0
                        
                        # Extract Date
                        # Usually "Date of experience: ..."
                        date_elem = card.find('p', {'data-service-review-date-of-experience-typography': 'true'})
                        date_str = date_elem.get_text(strip=True) if date_elem else ""
                        formatted_date = self._parse_date(date_str)
                        
                        # Extract Title (often contains product info or summary)
                        title_elem = card.find('h2', {'data-service-review-title-typography': 'true'})
                        title = title_elem.get_text(strip=True) if title_elem else ""
                        
                        # Combine title and text for better context
                        full_text = f"{title}. {text}"
                        
                        # Infer Product (Trustpilot is general Dyson, so we might not know specific product)
                        # We'll try to guess from text or default to "Dyson Product"
                        product = "Dyson Product"
                        lower_text = full_text.lower()
                        if "airwrap" in lower_text:
                            product = "Dyson Airwrap"
                        elif "supersonic" in lower_text or "hair dryer" in lower_text:
                            product = "Dyson Supersonic"
                        elif "corrale" in lower_text or "straightener" in lower_text:
                            product = "Dyson Corrale"
                        elif "vacuum" in lower_text:
                            product = "Dyson Vacuum"

                        reviews.append({
                            "id": str(uuid.uuid4()),
                            "product": product,
                            "text": full_text,
                            "rating": rating,
                            "date": formatted_date,
                            "source": "Trustpilot",
                            "verified_purchase": False # Trustpilot doesn't always show this easily
                        })
                        
                    except Exception as e:
                        logger.warning(f"Error parsing a review card: {e}")
                        continue
                        
            except Exception as e:
                logger.error(f"Error scraping page {page}: {e}")
        
        logger.info(f"Scraped {len(reviews)} reviews from Trustpilot.")
        return reviews

if __name__ == "__main__":
    source = TrustpilotSource(max_pages=1)
    print(source.fetch_reviews())
