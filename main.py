from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Resposta_modelo(BaseModel):
    texto:str

@app.post("/endpoint")
async def teste(Resposta_modelo: Resposta_modelo):
    return Resposta_modelo


