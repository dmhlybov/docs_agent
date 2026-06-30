from typing import Literal


MODELS = [
    "openai|gpt-5.4",
    "openai|gpt-5-mini",
    "openai|gpt-5.4-mini",
    "openai|gpt-5.4-nano",
    "openai|gpt-4o",
    "openai|gpt-4o-mini",
]


LiteralModels = Literal[*MODELS]
