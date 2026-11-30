from fastapi import APIRouter, HTTPException

from database import competition_exists, teams_belong_to_competition, add_match, team_exists_by_id, get_matches, \
    get_match_by_id, update_match, delete_match, get_matches_with_details
from models import MatchPost

router = APIRouter()

@router.post("/matches", status_code=201)
def add_matches(match: MatchPost):
    check_competition = competition_exists(match.competition_id)
    if check_competition is False:
        raise HTTPException(status_code = 404, detail= "Competition not exist")

    if team_exists_by_id(match.home_team_id) is False or team_exists_by_id(match.away_team_id) is False:
        raise HTTPException(status_code=404, detail="One or both teams do not exist")

    both_team = teams_belong_to_competition(match.competition_id, match.home_team_id, match.away_team_id)
    if both_team is False:
        raise HTTPException(status_code=400, detail= f"Teams belong to competition: {match.competition_id}")

    result = add_match(match.competition_id, match.home_team_id, match.away_team_id, match.match_date, match.home_score, match.away_score)

    return {"id": result}


@router.get("/matches")
def get_all_matches():
    return get_matches()


@router.get("/matches/with-details")
def get_all_matches_with_details():
    return get_matches_with_details()


@router.get("/matches/{match_id}")
def match_by_id(match_id: int):
    match = get_match_by_id(match_id)

    if match is None:
        raise HTTPException(status_code=404, detail= "Match not found")

    else:
        return match


@router.put("/matches/{match_id}")
def match_update(match_id: int, match: MatchPost):
    match_exists = get_match_by_id(match_id)

    if match_exists is None:
        raise HTTPException(status_code=404, detail="Match not found")

    competition_exist = competition_exists(match.competition_id)

    if competition_exist is False:
        raise HTTPException(status_code=404, detail="Competition not found")

    if team_exists_by_id(match.home_team_id) is False or team_exists_by_id(match.away_team_id) is False:
        raise HTTPException(status_code=404, detail= "Team not exist")
    team_belong_competition = teams_belong_to_competition(match.competition_id, match.home_team_id, match.away_team_id)

    if team_belong_competition is False:
        raise HTTPException(status_code=400, detail=f"Teams do not belong to competition: {match.competition_id}")

    result = update_match(match_id,
                                match.competition_id,
                                match.home_team_id,
                                match.away_team_id,
                                match.match_date,
                                match.home_score,
                                match.away_score)

    if result is False:
        raise HTTPException(status_code=404, detail= "Match not exist")

    return get_match_by_id(match_id)

@router.delete("/matches/{match_id}", status_code=204)
def match_delete(match_id: int):
    result = delete_match(match_id)

    if result is False:
        raise HTTPException(status_code=404, detail="Match not found")

