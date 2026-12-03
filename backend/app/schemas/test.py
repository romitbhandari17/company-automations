from pydantic import BaseModel, ConfigDict, Field, field_validator

ALLOWED_QUESTION_TYPES = {"mcq_single", "text"}


class QuestionOptionCreate(BaseModel):
    text: str
    is_correct: bool = False


class QuestionOptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
    is_correct: bool
    order_index: int


class QuestionCreate(BaseModel):
    prompt: str
    type: str
    options: list[QuestionOptionCreate] = Field(default_factory=list)

    @field_validator("type")
    @classmethod
    def validate_type(cls, v: str) -> str:
        if v not in ALLOWED_QUESTION_TYPES:
            raise ValueError(f"type must be one of {ALLOWED_QUESTION_TYPES}")
        return v

    @field_validator("options")
    @classmethod
    def validate_options(cls, options: list[QuestionOptionCreate], info):
        question_type = info.data.get("type")
        if question_type == "mcq_single":
            if len(options) < 2:
                raise ValueError("mcq_single questions require at least 2 options")
            correct_count = sum(1 for o in options if o.is_correct)
            if correct_count != 1:
                raise ValueError("mcq_single questions require exactly 1 correct option")
        return options


class QuestionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    prompt: str
    type: str
    order_index: int
    options: list[QuestionOptionRead] = Field(default_factory=list)


class TestCreate(BaseModel):
    title: str
    description: str | None = None


class TestUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None


class TestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: str
    questions: list[QuestionRead] = Field(default_factory=list)


class TestSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    status: str
