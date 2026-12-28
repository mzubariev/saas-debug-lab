from pydantic import BaseModel


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105  # OAuth token type, not a password


class UserInfo(BaseModel):
    username: str
    role: str
