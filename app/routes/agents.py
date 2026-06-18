from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import models, schemas, database

router = APIRouter(prefix="/agents", tags=["agents"])

@router.post("/", response_model=schemas.Agent, status_code=status.HTTP_201_CREATED)
def create_agent(agent: schemas.AgentCreate, db: Session = Depends(database.get_db)):
    db_agent = db.query(models.Agent).filter(models.Agent.name == agent.name).first()
    if db_agent:
        raise HTTPException(
            status_code=400, 
            detail=f"Já existe um agente cadastrado com o nome: {agent.name}"
        )
    new_agent = models.Agent(
        name=agent.name,
        system_instruction=agent.system_instruction,
        model=agent.model,
        temperature=agent.temperature
    )
    db.add(new_agent)
    db.commit()
    db.refresh(new_agent)
    return new_agent

@router.get("/", response_model=list[schemas.Agent])
def read_agents(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    return db.query(models.Agent).offset(skip).limit(limit).all()

@router.get("/{agent_id}", response_model=schemas.Agent)
def read_agent(agent_id: int, db: Session = Depends(database.get_db)):
    db_agent = db.query(models.Agent).filter(models.Agent.id == agent_id).first()
    if not db_agent:
        raise HTTPException(status_code=404, detail="Agente não encontrado")
    return db_agent

@router.put("/{agent_id}", response_model=schemas.Agent)
def update_agent(agent_id: int, agent: schemas.AgentCreate, db: Session = Depends(database.get_db)):
    db_agent = db.query(models.Agent).filter(models.Agent.id == agent_id).first()
    if not db_agent:
        raise HTTPException(status_code=404, detail="Agente não encontrado")
    
    # Valida se o novo nome já existe em outro agente
    existing_agent = db.query(models.Agent).filter(models.Agent.name == agent.name, models.Agent.id != agent_id).first()
    if existing_agent:
        raise HTTPException(
            status_code=400, 
            detail=f"Já existe outro agente cadastrado com o nome: {agent.name}"
        )
    
    db_agent.name = agent.name
    db_agent.system_instruction = agent.system_instruction
    db_agent.model = agent.model
    db_agent.temperature = agent.temperature
    
    db.commit()
    db.refresh(db_agent)
    return db_agent

@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_agent(agent_id: int, db: Session = Depends(database.get_db)):
    db_agent = db.query(models.Agent).filter(models.Agent.id == agent_id).first()
    if not db_agent:
        raise HTTPException(status_code=404, detail="Agente não encontrado")
    db.delete(db_agent)
    db.commit()
    return None
