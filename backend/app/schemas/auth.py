from pydantic import BaseModel, EmailStr


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class TenantLoginRequest(BaseModel):
    tenant_slug: str
    email: EmailStr
    password: str


class CandidateLoginRequest(BaseModel):
    tenant_slug: str
    email: EmailStr
    password: str


class CandidateSignupRequest(BaseModel):
    tenant_slug: str
    email: EmailStr
    full_name: str
    password: str
    phone: str | None = None
