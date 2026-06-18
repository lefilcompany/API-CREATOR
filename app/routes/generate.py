from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas, database
from ..gemini_service import gemini_service

router = APIRouter(prefix="/generate", tags=["generation"])

@router.post("/{agent_id}", response_model=schemas.GenerationResponse)
def generate_content(
    agent_id: int, 
    request: schemas.GenerationRequest, 
    db: Session = Depends(database.get_db)
):
    # 1. Recuperar o agente no banco de dados
    db_agent = db.query(models.Agent).filter(models.Agent.id == agent_id).first()
    if not db_agent:
        raise HTTPException(status_code=404, detail="Agente não encontrado")

    # 2. Executar a chamada de geração usando a instrução de sistema e dados do agente
    try:
        text_response, image_base64 = gemini_service.generate_content_and_image(
            prompt=request.prompt,
            system_instruction=db_agent.system_instruction,
            model=db_agent.model,
            temperature=db_agent.temperature
        )
        return schemas.GenerationResponse(
            text=text_response,
            image_base64=image_base64
        )
    except ValueError as val_err:
        raise HTTPException(status_code=400, detail=str(val_err))
    except Exception as err:
        raise HTTPException(
            status_code=500, 
            detail=f"Falha ao gerar conteúdo com o Gemini: {str(err)}"
        )
