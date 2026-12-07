from fastapi import APIRouter, HTTPException

from database import transfer_player, get_transfers
from models import PlayerTransferPost

router = APIRouter()

@router.post("/transfers", status_code=201)
def create_transfer(transfer: PlayerTransferPost):
    result = transfer_player(transfer.player_id, transfer.old_team_id, transfer.new_team_id,
                             transfer.transfer_fee, transfer.transfer_type,transfer.transfer_date.isoformat())

    if result is False:
        raise HTTPException(status_code = 404, detail="Player not found in the specified old team")
    else:
        return {"message": "Player transferred successfully"}


@router.get("/transfers")
def transfers():
    return get_transfers()

