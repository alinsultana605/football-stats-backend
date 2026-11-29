from fastapi import APIRouter, HTTPException

from database import get_players, get_player_by_id, search_players_by_position, add_player, \
    team_exists_by_id, update_players, delete_player, check_player_exists
from models import PlayerPost

router = APIRouter()


@router.get("/players")
async def players():
    return get_players()

@router.get("/players/search")
async def search_players(position: str | None = None):
    if position is None:
        return get_players()
    else:
        return search_players_by_position(position)

@router.get("/players/{player_id}")
async def players_by_id(player_id: int):
    result = get_player_by_id(player_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Item not found!")

    return result

@router.post("/players", status_code=201)
async def add_players(player: PlayerPost):
    team_exist = team_exists_by_id(player.team_id)

    if team_exist is False:
        raise HTTPException(status_code=404, detail="Team not found")

    player_exist = check_player_exists(player.shirt_number, player.team_id)

    if player_exist is True:
        raise HTTPException(status_code=409, detail="Players already exist")

    player_id = add_player(
        player.name,
        player.age,
        player.position.value,
        player.shirt_number,
        player.team_id
    )

    return get_player_by_id(player_id)

@router.put("/players/{player_id}", status_code = 200)
async def update_player(player: PlayerPost, player_id: int):
    team_exist = team_exists_by_id(player.team_id)

    if team_exist is False:
        raise HTTPException(status_code=404, detail="Team not found")

    player_exist = check_player_exists(player.shirt_number, player.team_id, exclude_player_id=player_id)
    if player_exist is True:
        raise HTTPException(status_code=409, detail="Shirt number already exists in this team")

    result = update_players(player_id, player.name, player.age, player.position.value, player.shirt_number,
                            player.team_id)
    if result is False:
        raise HTTPException(status_code=404, detail= "Player not exist")
    else:
        return get_player_by_id(player_id)

@router.delete("/players/{player_id}", status_code=204)
async def delete_player_endpoint(player_id: int):
    result = delete_player(player_id)

    if result is False:
        raise HTTPException(status_code=404, detail="Item not found")

