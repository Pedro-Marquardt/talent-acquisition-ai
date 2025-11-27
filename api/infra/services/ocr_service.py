import os
import tempfile
from PIL import Image
import pytesseract
import pdf2image
from io import BytesIO
from api.application.services.ocr_service import OCRServiceInterface


class TesseractOCRService(OCRServiceInterface):

    def __init__(self, languages: list = ["por", "eng"]):
        self.languages = languages
        self._initialized = False

    async def initialize(self):
        if not self._initialized:
            import asyncio

            loop = asyncio.get_event_loop()

            def check_tesseract():
                try:
                    pytesseract.get_tesseract_version()
                    return True
                except Exception as e:
                    raise RuntimeError(
                        f"Tesseract OCR não está instalado ou não está no PATH: {e}"
                    )

            print("Verificando instalação do Tesseract OCR...")
            await loop.run_in_executor(None, check_tesseract)
            self._initialized = True
            print(
                f"✓ Tesseract OCR inicializado com sucesso! Idiomas: {', '.join(self.languages)}"
            )

    def _get_lang_string(self) -> str:
        return "+".join(self.languages)

    async def extract_text_from_image(self, image_path: str) -> str:
        if not self._initialized:
            raise RuntimeError(
                "TesseractOCR não foi inicializado. Chame initialize() primeiro."
            )

        import asyncio

        loop = asyncio.get_event_loop()

        def extract_text(path: str) -> str:
            lang = self._get_lang_string()
            config = "--psm 6"

            try:
                text = pytesseract.image_to_string(
                    Image.open(path), lang=lang, config=config
                )
                return text.strip()
            except Exception as e:
                raise RuntimeError(f"Erro ao extrair texto com Tesseract: {e}")

        return await loop.run_in_executor(None, extract_text, image_path)

    async def extract_text_from_pdf(self, pdf_path: str) -> str:
        import asyncio

        loop = asyncio.get_event_loop()

        def convert_pdf(path: str):
            return pdf2image.convert_from_path(path, dpi=200)

        images = await loop.run_in_executor(None, convert_pdf, pdf_path)

        all_texts = []
        tmp_files = []

        try:
            for i, image in enumerate(images):
                tmp_file = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
                tmp_path = tmp_file.name
                tmp_files.append(tmp_path)
                tmp_file.close()

                image.save(tmp_path, "PNG")

                try:
                    page_text = await self.extract_text_from_image(tmp_path)
                    if page_text.strip():
                        all_texts.append(f"--- Página {i + 1} ---\n{page_text}")
                except Exception as e:
                    print(f"Erro ao processar página {i + 1}: {e}")

        finally:
            for tmp_path in tmp_files:
                try:
                    if os.path.exists(tmp_path):
                        os.unlink(tmp_path)
                except Exception as e:
                    print(f"Erro ao deletar arquivo temporário {tmp_path}: {e}")

        return "\n\n".join(all_texts)

    async def extract_text_from_file(self, file_path: str, file_type: str) -> str:
        file_type_lower = file_type.lower()

        if file_type_lower == "pdf":
            return await self.extract_text_from_pdf(file_path)
        elif file_type_lower in ["jpg", "jpeg", "png"]:
            return await self.extract_text_from_image(file_path)
        else:
            raise ValueError(f"Tipo de arquivo não suportado: {file_type}")

    async def extract_text_from_bytes(self, file_bytes: bytes, filename: str) -> str:
        file_ext = filename.lower().split(".")[-1] if "." in filename else ""

        tmp_path = None
        img_path = None

        try:
            tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_ext}")
            tmp_path = tmp_file.name
            tmp_file.write(file_bytes)
            tmp_file.close()

            if file_ext == "pdf":
                return await self.extract_text_from_pdf(tmp_path)
            else:
                image = Image.open(BytesIO(file_bytes))

                img_tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
                img_path = img_tmp.name
                img_tmp.close()

                image.save(img_path, "PNG")

                return await self.extract_text_from_image(img_path)

        finally:
            for path in [tmp_path, img_path]:
                if path:
                    try:
                        if os.path.exists(path):
                            os.unlink(path)
                    except Exception as e:
                        print(f"Erro ao deletar arquivo temporário {path}: {e}")
