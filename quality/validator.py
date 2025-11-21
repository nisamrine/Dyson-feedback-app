from typing import Dict, Any, Optional
from pydantic import ValidationError
from quality.contracts import ReviewContract
from utils.logger import logger

def validate_review(data: Dict[str, Any]) -> Optional[ReviewContract]:
    """Validates a raw review dictionary against the data contract.
    
    Returns:
        ReviewContract object if valid, None otherwise.
    """
    try:
        return ReviewContract(**data)
    except ValidationError as e:
        logger.warning(f"Validation failed for record {data.get('id', 'unknown')}: {e}")
        return None
