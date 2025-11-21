import random
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any
from ingestion.base import DataSource
from config import settings

class MockReviewSource(DataSource):
    """Generates synthetic reviews for Dyson products."""
    
    PRODUCTS = [
        "Dyson Airwrap Multi-styler",
        "Dyson Supersonic Hair Dryer",
        "Dyson Corrale Straightener",
        "Dyson Airstrait Straightener"
    ]
    
    SENTIMENT_TEMPLATES = {
        "positive": [
            "Absolutely love my {product}! It changed my hair routine.",
            "Worth every penny. The {product} is a game changer.",
            "Best investment for my hair. {product} is amazing.",
            "Fast drying and leaves my hair shiny. Love the {product}.",
            "Incredible technology. The {product} is so easy to use."
        ],
        "negative": [
            "Disappointed with the {product}. It stopped working after a month.",
            "Way too expensive for what it does. The {product} is overrated.",
            "Customer service was unhelpful when my {product} broke.",
            "The {product} is too heavy and loud.",
            "Not suitable for my hair type. The {product} didn't work as advertised."
        ],
        "neutral": [
            "The {product} is okay, but I expected more for the price.",
            "It's good, but takes some getting used to. {product} is decent.",
            "Mixed feelings about the {product}. Pros and cons.",
            "The {product} is fine, but the battery life could be better.",
            "Average performance. The {product} is just a hair tool."
        ]
    }
    
    SOURCES = ["Amazon", "Dyson.com", "Sephora", "BestBuy", "Reddit"]

    def __init__(self):
        self._source_name = "MockGenerator"

    @property
    def source_name(self) -> str:
        return self._source_name

    def _generate_review(self, date: datetime) -> Dict[str, Any]:
        product = random.choice(self.PRODUCTS)
        sentiment = random.choices(["positive", "negative", "neutral"], weights=[0.6, 0.2, 0.2])[0]
        template = random.choice(self.SENTIMENT_TEMPLATES[sentiment])
        review_text = template.format(product=product)
        
        # Add some random noise/variation
        if random.random() > 0.8:
            review_text += " Highly recommend!" if sentiment == "positive" else " Do not buy."
            
        rating_map = {"positive": [4, 5], "neutral": [3], "negative": [1, 2]}
        rating = random.choice(rating_map[sentiment])

        return {
            "id": str(uuid.uuid4()),
            "product": product,
            "text": review_text,
            "rating": rating,
            "date": date.strftime("%Y-%m-%d"),
            "source": random.choice(self.SOURCES),
            "verified_purchase": random.choice([True, False])
        }

    def fetch_reviews(self) -> List[Dict[str, Any]]:
        """Generates a batch of historical reviews."""
        reviews = []
        end_date = datetime.now()
        start_date = end_date - timedelta(days=settings.MOCK_DATA_MONTHS * 30)
        
        # Generate a distribution of reviews over time
        current_date = start_date
        while current_date <= end_date:
            # Random number of reviews per day
            daily_count = random.randint(5, 20)
            for _ in range(daily_count):
                reviews.append(self._generate_review(current_date))
            current_date += timedelta(days=1)
            
        return reviews

if __name__ == "__main__":
    # Test the generator
    source = MockReviewSource()
    data = source.fetch_reviews()
    print(f"Generated {len(data)} reviews.")
    print(data[:2])
