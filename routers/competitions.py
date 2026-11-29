from fastapi import HTTPException, APIRouter

from database import get_competitions, search_competitions, get_competition_by_id, add_competition, update_competition, \
    delete_competition, competition_exists_by_details, competition_exists, competition_has_teams
from models import Competition, CompetitionPost



router = APIRouter()

@router.get("/competitions", response_model = list[Competition])
async def competition():
    return get_competitions()

@router.get("/competitions/search", response_model=list[Competition])
async def search(country: str | None = None):
    if country is None:
        return get_competitions()
    else:
        return search_competitions(country)


@router.get("/competitions/{competition_id}", response_model=Competition)
async def competition_id(competition_id: int):

    result = get_competition_by_id(competition_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return result


@router.post("/competitions", response_model =  Competition, status_code=201)
async def competition_post(competition: CompetitionPost):
    if competition_exists_by_details(competition.name, competition.country, competition.type):
        raise HTTPException(status_code=409, detail="Competition already exists")
    comp_id = add_competition(competition.name, competition.country, competition.type)
    new_competition = {
        "id": comp_id,
        "name": competition.name,
        "country": competition.country,
        "type" : competition.type
    }
    return new_competition

@router.put("/competitions/{competition_id}", response_model= Competition)
async def competition_put(competition_id :int, competition: CompetitionPost):
    if not competition_exists(competition_id):
        raise HTTPException(status_code=404, detail="Competition doesn't exist")
    if competition_exists_by_details(competition.name, competition.country, competition.type, exclude_competition_id=competition_id):
        raise HTTPException(status_code= 409, detail="Competition already exists")

    result = update_competition(competition_id, competition.name, competition.country, competition.type)

    if result is False:
        raise HTTPException(status_code=404, detail="Item not found")
    else:
        return get_competition_by_id(competition_id)

@router.delete("/competitions/{competition_id}", status_code= 204)
async def competition_delete(competition_id:int):

    if not competition_exists(competition_id):
        raise HTTPException(status_code=404, detail="Competition doesn't exist")
    competiton_teams = competition_has_teams(competition_id)

    if competiton_teams is True:
        raise HTTPException(status_code=409, detail="Competition has teams and cannot be deleted")

    delete_competition(competition_id)

