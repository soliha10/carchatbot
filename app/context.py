from dataclasses import dataclass


@dataclass
class CarContext:
    make: str | None = None
    model: str | None = None
    language: str = "uz"
    engine_cc: int | None = None
    from_country: str | None = None
