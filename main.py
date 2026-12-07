from fastapi import FastAPI
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request

from routers.teams import router as teams_router
from routers.competitions import router as competition_router
from routers.players import router as players_router
from routers.matches import router as match_router
from routers.transfers import router as transfer_router

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
app.include_router(teams_router)
app.include_router(competition_router)
app.include_router(players_router)
app.include_router(match_router)
app.include_router(transfer_router)
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/app", include_in_schema=False)
async def frontend(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )

@app.get("/")
async def root():
    return {"message": "Football Stats Tracker API",
            "status": "running"
            }


