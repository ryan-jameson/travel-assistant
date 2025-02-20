from fastapi import FastAPI

from config.settings import settings

app = FastAPI(title=settings.app_name)


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}
