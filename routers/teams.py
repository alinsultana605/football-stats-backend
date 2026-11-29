from fastapi import HTTPException

from database import get_teams, get_teams_with_competitions, search_teams_by_competition, search_teams, get_team_by_id, \
    competition_exists, team_exists, add_team, delete_team, update_team, team_has_players, team_exists_by_id
from fastapi import APIRouter
from models import Teams, TeamWithCompetition, TeamsPost

router = APIRouter()
@router.get("/teams", response_model=list[Teams])
async def teams():
    return get_teams()


@router.get("/teams/with-competitions", response_model= list[TeamWithCompetition])
async def get_team_with_competition(competition_name:str | None = None):
    if competition_name is None:
        return get_teams_with_competitions()
    return search_teams_by_competition(competition_name)


@router.get("/teams/search", response_model=list[Teams])
async def search_team(country: str | None = None):
    if country is None:
        return get_teams()
    return search_teams(country)

@router.get("/teams/{team_id}", response_model=Teams)
async def get_teams_by_id(team_id: int):
    result = get_team_by_id(team_id)
    if result is None:
            raise HTTPException(status_code=404, detail="Item not found!")

    return  result


@router.post("/teams", response_model=Teams, status_code= 201)
async def add_teams(teams:TeamsPost):

    compete = competition_exists(teams.competition_id)
    if compete is False:
        raise HTTPException(status_code=404, detail= "Competition not found")

    team_exist = team_exists(teams.name, teams.competition_id)
    if team_exist is True:
        raise HTTPException(status_code=409, detail= "Team already exists")

    team_id = add_team(teams.name, teams.country, teams.competition_id)

    new_results = {
        "id": team_id,
        "name": teams.name,
        "country": teams.country,
        "competition_id": teams.competition_id
    }
    return new_results

@router.put("/teams/{team_id}", response_model=Teams)
async def update_teams(teams:TeamsPost, team_id: int):

    if competition_exists(teams.competition_id) is False:
        raise HTTPException(status_code=404, detail="Competition not found")

    if team_exists(teams.name, teams.competition_id, team_id):
        raise HTTPException(status_code=409, detail="Team already exists")

    result = update_team(team_id, teams.name, teams.country, teams.competition_id)

    if result is False:
        raise HTTPException(status_code=404, detail="Item not found")
    return get_team_by_id(team_id)

@router.delete("/teams/{team_id}", status_code=204)
async def delete_teams(team_id: int):

    if team_exists_by_id(team_id) is False:
        raise HTTPException(status_code=404, detail="Item not found")

    team_players = team_has_players(team_id)

    if team_players is True:
        raise HTTPException(status_code=409, detail="Team has players and cannot be deleted")

    delete_team(team_id)








