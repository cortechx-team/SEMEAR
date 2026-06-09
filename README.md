Como Rodar: 
* clone o repositório
* baixe as dependencias usando: pip install -r requirements.txt
* crie um token de acesso no hugging face
* crie um .env e adicione o token exemplo: export HF_TOKEN="xxxxxxxxxxxxxxxxxxxxxxxxxx"
* use o comando: uvicorn main:app --reload para iniciar o servidor local
* abra no seu navegador http://127.0.0.1:8000/docs
