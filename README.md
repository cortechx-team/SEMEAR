Como Rodar

## Pre-requisitos

* Python 3.11
* Token do Hugging Face com acesso ao dataset `Cortechx/projeto-semear-pb`

## Ambiente virtual

Crie e ative o ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## Variaveis de ambiente

Crie um arquivo `.env` na raiz do projeto seguindo o exemplo do `.env.example`:

```env
HF_TOKEN=seu_token_do_hugging_face
```

## Dependencias

Instale as dependencias:

```powershell
python -m pip install -r requirements.txt
```

## Executar servidor

Inicie o backend local:

```powershell
python -m uvicorn app.main:app --reload
```

Se a porta 8000 estiver bloqueada no Windows, use outra porta:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

## Testar endpoints

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Health check:

```powershell
curl http://127.0.0.1:8000/health
```

Inferencia:

```powershell
curl -X POST "http://127.0.0.1:8000/predict" `
  -H "Content-Type: application/json" `
  -d "{\"input\":{\"robust__capital_social\":10000,\"robust__pib_medio\":50000,\"ordinal__porte_empresa\":1,\"target_robust__ramo_atividade\":0.1,\"target_robust__nome_municipio\":0.2,\"rare_target__tipo_logradouro_grouped\":0.3}}"
```

Resposta esperada:

```json
{
  "prediction": 1,
  "confidence": 0.85
}
```
