from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional

class ReviewContract(BaseModel):
    """Data contract for a review record."""
    id: str
    product: str
    text: str
    rating: int = Field(..., ge=1, le=5)
    date: str
    source: str
    verified_purchase: bool

    @validator('date')
    def validate_date_format(cls, v):
        try:
            datetime.strptime(v, '%Y-%m-%d')
            return v
        except ValueError:
            raise ValueError("Incorrect date format, should be YYYY-MM-DD")

class EnrichedReviewContract(ReviewContract):
    """Data contract for an enriched review (Silver layer)."""
    sentiment_score: float = Field(..., ge=-1.0, le=1.0)
    subjectivity_score: float = Field(..., ge=0.0, le=1.0)
