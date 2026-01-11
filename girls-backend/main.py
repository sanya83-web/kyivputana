from fastapi import FastAPI
from fastapi.responses import FileResponse
from starlette.staticfiles import StaticFiles
import os

from application.config import settings
from application.database import engine, Base
from application.initializer import Initializer
from application.routers import girl_router, service_router, metro_router, district_router, categories_router

app = FastAPI(title="Escort Service API", version="1.0.0")

@app.get("/sitemap.xml")
async def sitemap():
    sitemap_path = os.path.join("resources", "sitemap.xml")
    return FileResponse(sitemap_path)

@app.get("/sitemap_{lang}.xml")
async def sitemap_lang(lang: str):
    sitemap_path = os.path.join("resources", f"sitemap_{lang}.xml")
    return FileResponse(sitemap_path)

app.mount("/photos", StaticFiles(directory="resources/photos"), name="photos")
app.include_router(girl_router)
app.include_router(service_router)
app.include_router(metro_router)
app.include_router(district_router)
app.include_router(categories_router)

Base.metadata.create_all(bind=engine)

initializer = Initializer()
initializer.init_all()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.SERVER_HOST, port=settings.SERVER_PORT, reload=True)
