"""The member facts collected in chat. The model fills them and every request carries them."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

HmoName = Literal["מכבי", "מאוחדת", "כללית"]
MembershipTier = Literal["זהב", "כסף", "ארד"]
Gender = Literal["זכר", "נקבה"]


class MemberProfile(BaseModel):
    model_config = ConfigDict(frozen=True)

    first_name: str | None = None
    last_name: str | None = None
    id_number: str | None = None
    gender: Gender | None = None
    age: int | None = None
    hmo_name: HmoName | None = None
    hmo_card_number: str | None = None
    membership_tier: MembershipTier | None = None
