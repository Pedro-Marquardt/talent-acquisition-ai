from abc import ABC, abstractmethod
from typing import List, Optional


class LLMServiceInterface(ABC):

    @abstractmethod
    async def initialize(self):
        """Inicializa o modelo LLM"""
        pass

    @abstractmethod
    async def summarize(self, text: str, query: Optional[str] = None) -> str:
        """Sumariza um texto"""
        pass

    @abstractmethod
    async def compare_multiple_summaries(
        self, summaries: List[str], query: Optional[str] = None
    ) -> str:
        """Compara múltiplos resumos"""
        pass
