import os
import base64
import logging
from pydantic import BaseModel
from google import genai
from google.genai import types
from google.genai.errors import APIError
from fastapi import HTTPException

logger = logging.getLogger(__name__)

# Schema estruturado para o retorno do Gemini
class StructuredAgentOutput(BaseModel):
    text_response: str
    image_prompt: str

class GeminiService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            logger.warning("GEMINI_API_KEY não configurada no ambiente. As chamadas ao Gemini falharão.")
            self.client = None
        else:
            # O SDK lê a variável de ambiente GEMINI_API_KEY por padrão
            self.client = genai.Client(api_key=self.api_key)

    def generate_content_and_image(
        self, 
        prompt: str, 
        system_instruction: str, 
        model: str = "gemini-2.5-flash", 
        temperature: float = 1.0
    ):
        if not self.client:
            raise ValueError("Cliente Gemini não inicializado. Verifique a GEMINI_API_KEY.")

        try:
            # 1. Gerar texto estruturado (resposta final + prompt da imagem)
            logger.info(f"Chamando Gemini ({model}) com o prompt do usuário.")
            
            # Garante que o modelo usado seja válido para texto estruturado
            text_model = model if model else "gemini-2.5-flash"
            
            response = self.client.models.generate_content(
                model=text_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                    response_mime_type="application/json",
                    response_schema=StructuredAgentOutput,
                ),
            )
            
            # Parsear o retorno estruturado
            try:
                # O SDK retorna a resposta parsed se fornecido o response_schema
                output: StructuredAgentOutput = response.parsed
                if not output:
                    import json
                    data = json.loads(response.text)
                    output = StructuredAgentOutput(**data)
            except Exception as e:
                logger.error(f"Erro ao parsear retorno estruturado do Gemini: {e}. Texto bruto: {response.text}")
                # Fallback simples caso dê erro no parsing estruturado
                output = StructuredAgentOutput(
                    text_response=response.text or "Desculpe, não consegui processar a resposta.",
                    image_prompt=prompt
                )

            # 2. Gerar imagem a partir do prompt sugerido pelo Gemini
            image_base64 = None
            if output.image_prompt:
                try:
                    logger.info(f"Gerando imagem via Imagen com o prompt: {output.image_prompt}")
                    image_result = self.client.models.generate_images(
                        model='imagen-3.0-generate-002',
                        prompt=output.image_prompt,
                        config=types.GenerateImagesConfig(
                            number_of_images=1,
                            output_mime_type="image/jpeg",
                            aspect_ratio="1:1"
                        )
                    )
                    
                    if image_result.generated_images:
                        img_bytes = image_result.generated_images[0].image.image_bytes
                        image_base64 = base64.b64encode(img_bytes).decode('utf-8')
                except Exception as img_err:
                    logger.error(f"Falha ao gerar imagem com Imagen: {img_err}. Retornando apenas o texto.")
            
            return output.text_response, image_base64

        except APIError as api_err:
            logger.error(f"Erro da API do Gemini: {api_err}")
            raise HTTPException(status_code=502, detail=f"Erro na API do Gemini: {str(api_err)}")
        except Exception as e:
            logger.error(f"Erro inesperado no serviço do Gemini: {e}")
            raise

gemini_service = GeminiService()
