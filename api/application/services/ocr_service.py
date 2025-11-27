from abc import ABC, abstractmethod
from typing import Dict, List


class OCRServiceInterface(ABC):

    @abstractmethod
    async def initialize(self):
        """Inicializa o modelo OCR"""
        pass

    @abstractmethod
    async def extract_text_from_image(self, image_path: str) -> str:
        """Extrai texto de uma imagem (JPEG/PNG)"""
        pass

    @abstractmethod
    async def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extrai texto de um PDF convertendo para imagens"""
        pass

    @abstractmethod
    async def extract_text_from_file(self, file_path: str, file_type: str) -> str:
        """Extrai texto de um arquivo baseado no tipo"""
        pass

    @abstractmethod
    async def extract_text_from_bytes(self, file_bytes: bytes, filename: str) -> str:
        """Extrai texto diretamente de bytes do arquivo"""
        pass
