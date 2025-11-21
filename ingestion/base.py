from abc import ABC, abstractmethod
from typing import List, Dict, Any

class DataSource(ABC):
    """Abstract base class for data sources."""
    
    @abstractmethod
    def fetch_reviews(self) -> List[Dict[str, Any]]:
        """Fetches reviews from the source.
        
        Returns:
            List[Dict[str, Any]]: A list of raw review dictionaries.
        """
        pass
    
    @property
    @abstractmethod
    def source_name(self) -> str:
        """Returns the name of the data source."""
        pass
