from dataclasses import dataclass


@dataclass
class CarContext:
    make: str | None = None
    model: str | None = None
    language: str = "uz"
