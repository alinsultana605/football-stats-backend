from datetime import date
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

class PlayerPosition(Enum):
    GK = "Goalkeeper"
    DF = "Defender"
    MF = "Midfielder"
    FW = "Forward"


class Competition(BaseModel):
    id: int
    name: str
    country:str
    type: str


class CompetitionPost(BaseModel):
    name: str = Field(min_length=3)
    country:str = Field(min_length=3)
    type: Literal["national", "international"]

    @field_validator("name", "country", mode="before")
    @classmethod
    def clean_text(cls, value):
        return value.strip()

    @field_validator("name", mode="after")
    @classmethod
    def clean_name(cls, value):
        if " " in value:
            return value
        else:
            raise ValueError("Competition name must contain a space")


class Teams(BaseModel):
    id: int
    name: str
    country: str
    competition_id : int


class TeamsPost(BaseModel):
    name: str = Field(min_length=3)
    country: str = Field(min_length=3)
    competition_id: int = Field(gt=0)
    founded_year: int | None = Field(default=None, ge = 1850, le = 2026)



class TeamWithCompetition(BaseModel):
    id: int
    name: str
    country: str
    competition_name: str
    competition_id: int

class MatchPost(BaseModel):
    competition_id: int = Field(gt=0)
    match_date: str = Field(min_length=10)
    home_team_id: int = Field(gt =0)
    away_team_id: int = Field(gt= 0)
    home_score: int = Field(ge= 0, le = 20, default=0)
    away_score: int = Field(ge= 0, le = 20, default=0)
    @model_validator(mode = 'after')
    def compare_team(self):
        if self.home_team_id != self.away_team_id:
            return self
        else:
            raise ValueError("Team Id mut be different")


class PlayerPost(BaseModel):
    name: str = Field(min_length=3)
    age: int = Field(ge = 15, le = 45)
    position: PlayerPosition
    shirt_number: int = Field(gt=0, le = 99)
    team_id: int = Field(gt=0)


    @field_validator("name", mode = 'before')
    @classmethod
    def check_name(cls, value):
        return value.strip()

    @model_validator(mode = 'after')
    def check_shirt_number(self):
        if self.shirt_number > 30 and self.position == PlayerPosition.GK:
            raise ValueError("Goalkeepers cannot wear numbers above 30")
        else:
            return self

class PlayerTransferPost(BaseModel):
    player_id: int = Field(gt=0)
    old_team_id: int = Field(gt=0)
    new_team_id: int = Field(gt=0)
    transfer_fee: float = Field(ge=0)
    transfer_type: Literal["permanent", "loan"]
    transfer_date: date

    @model_validator(mode='after')
    def check_teams(self):
        if self.old_team_id == self.new_team_id:
            raise ValueError("Old team id and new team id must be different")
        else:
            return self

class PlayerMatchStats(BaseModel):
    player_id: int = Field(gt = 0)
    match_id: int = Field(gt = 0)
    minutes_played: int  = Field(ge = 0, le = 120)
    goals: int = Field(ge = 0)
    assists: int = Field (ge = 0)
    yellow_cards: int = Field(ge = 0, le = 2)
    red_cards: int = Field(ge = 0, le = 1)

    @model_validator(mode="after")
    def check_red_cards(self):
        if self.red_cards == 1 and self.minutes_played > 90:
            raise ValueError("A player with a red card cannot play more than 90 minutes")
        return self



