import os
import asyncio
import torch
from typing import List, Optional
from transformers import AutoModelForCausalLM, AutoTokenizer
from optimum.quanto import quantize, qint8
from api.application.services.llm_service import LLMServiceInterface

# Desabilita warnings do transformers
os.environ["TRANSFORMERS_NO_ADVISORY_WARNINGS"] = "1"
os.environ["HF_HUB_DISABLE_EXPERIMENTAL_WARNING"] = "1"


class MistralService(LLMServiceInterface):

    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or "Qwen/Qwen2.5-0.5B-Instruct"
        self._model = None
        self._tokenizer = None
        self._initialized = False

    async def initialize(self):
        if self._initialized:
            return

        loop = asyncio.get_event_loop()

        def load_model():
            print(f"Carregando modelo {self.model_name}...")
            print("Usando quantização em CPU com optimum-quanto...")
            
            # Carrega modelo em CPU
            self._model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                dtype=torch.float32,
                device_map="cpu",
                trust_remote_code=True,
            )
            
            # Aplica quantização 8-bit em CPU usando optimum-quanto
            print("Aplicando quantização 8-bit...")
            quantize(self._model, weights=qint8)
            print("✓ Modelo quantizado com sucesso!")

            self._tokenizer = AutoTokenizer.from_pretrained(
                self.model_name, trust_remote_code=True
            )

            if self._tokenizer.pad_token is None:
                self._tokenizer.pad_token = self._tokenizer.eos_token

            return self._model

        await loop.run_in_executor(None, load_model)
        self._initialized = True

        print(f"✓ Modelo Qwen 2.5 0.5B carregado e quantizado em CPU")

    def _get_model(self):
        """Retorna o modelo inicializado"""
        if self._model is None:
            raise RuntimeError(
                "Modelo não foi inicializado. Chame initialize() primeiro."
            )
        return self._model

    def _get_tokenizer(self):
        """Retorna o tokenizador inicializado"""
        if self._tokenizer is None:
            raise RuntimeError(
                "Tokenizador não foi inicializado. Chame initialize() primeiro."
            )
        return self._tokenizer

    def _create_summarization_prompt(
        self, text: str, query: Optional[str] = None
    ) -> str:
        """Cria prompt para sumarização de currículo no formato Qwen 2.5"""
        system_message = "Você é um assistente especializado em análise de currículos."

        base_instruction = """Resuma o seguinte currículo destacando:
- Experiência profissional relevante
- Habilidades técnicas e competências
- Formação acadêmica
- Principais realizações"""

        if query:
            base_instruction += (
                f"\n\nFoque especialmente em aspectos relacionados a: {query}"
            )

        user_message = f"""{base_instruction}

Currículo:
{text}

Forneça um resumo conciso e objetivo."""

        # Formato de prompt do Qwen 2.5 Instruct
        prompt = f"""<|im_start|>system
{system_message}<|im_end|>
<|im_start|>user
{user_message}<|im_end|>
<|im_start|>assistant
"""

        return prompt

    def _create_comparison_prompt(self, summaries: List[str], query: str) -> str:
        """Cria prompt para comparação de resumos no formato Qwen 2.5"""
        summaries_text = "\n\n---\n\n".join(
            [f"Resumo {i+1}:\n{s}" for i, s in enumerate(summaries)]
        )

        system_message = "Você é um assistente especializado em análise de currículos."

        base_instruction = f"""Baseado na seguinte necessidade: "{query}"

Analise os seguintes resumos de currículos e defina qual é o melhor candidato para esta vaga.

Destaque:
- Qual é o melhor currículo e por quê
- Pontos principais que justificam a escolha
- Conclusão objetiva com os principais pontos da análise"""

        user_message = f"""{base_instruction}

{summaries_text}

Forneça uma análise objetiva identificando o melhor candidato e destacando os pontos principais da análise/conclusão."""

        # Formato de prompt do Qwen 2.5 Instruct
        prompt = f"""<|im_start|>system
{system_message}<|im_end|>
<|im_start|>user
{user_message}<|im_end|>
<|im_start|>assistant
"""

        return prompt

    async def summarize(self, text: str, query: Optional[str] = None) -> str:
        """Sumariza um texto usando o modelo Qwen 2.5 1.5B"""
        if not text or not text.strip():
            return ""

        if not self._initialized:
            raise RuntimeError(
                "Modelo não foi inicializado. Chame initialize() primeiro."
            )

        model = self._get_model()
        tokenizer = self._get_tokenizer()
        prompt = self._create_summarization_prompt(text, query)

        loop = asyncio.get_event_loop()

        def generate():
            inputs = tokenizer(
                prompt, return_tensors="pt", truncation=True, max_length=2048
            )

            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=256,
                    temperature=0.7,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=tokenizer.pad_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                )

            response = tokenizer.decode(outputs[0], skip_special_tokens=False)

            # Extrai apenas a resposta do assistant
            if "<|im_start|>assistant" in response:
                response = response.split("<|im_start|>assistant")[-1]
            if "<|im_end|>" in response:
                response = response.split("<|im_end|>")[0]

            return response.strip()

        return await loop.run_in_executor(None, generate)

    async def compare_multiple_summaries(
        self, summaries: List[str], query: Optional[str] = None
    ) -> str:
        """Compara múltiplos resumos"""
        if len(summaries) < 2:
            return "É necessário pelo menos 2 resumos para comparação."

        if not query:
            raise ValueError("Query é obrigatória para comparação de resumos.")

        if not self._initialized:
            raise RuntimeError(
                "Modelo não foi inicializado. Chame initialize() primeiro."
            )

        model = self._get_model()
        tokenizer = self._get_tokenizer()
        prompt = self._create_comparison_prompt(summaries, query)

        loop = asyncio.get_event_loop()

        def generate():
            inputs = tokenizer(
                prompt, return_tensors="pt", truncation=True, max_length=2048
            )

            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=256,
                    temperature=0.7,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=tokenizer.pad_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                )

            response = tokenizer.decode(outputs[0], skip_special_tokens=False)

            # Extrai apenas a resposta do assistant
            if "<|im_start|>assistant" in response:
                response = response.split("<|im_start|>assistant")[-1]
            if "<|im_end|>" in response:
                response = response.split("<|im_end|>")[0]

            return response.strip()

        return await loop.run_in_executor(None, generate)
