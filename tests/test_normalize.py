from ingest.normalize import build_alias_index, normalize_model

MODELS = [
    {"id": 1, "make": "Chevrolet", "model": "Gentra", "aliases": ["jentra", "джентра", "lacetti"]},
    {"id": 2, "make": "Chevrolet", "model": "Nexia 3", "aliases": ["nexia3", "нексия 3"]},
    {"id": 3, "make": "Chevrolet", "model": "Nexia 2", "aliases": ["нексия 2"]},
]
IDX = build_alias_index(MODELS)


def test_exact_model_field():
    assert normalize_model("Gentra", "", IDX) == 1


def test_alias_in_title():
    assert normalize_model(None, "Срочно продаю ДЖЕНТРА 2019", IDX) == 1


def test_longest_alias_wins():
    assert normalize_model(None, "Nexia 3 avtomat", IDX) == 2


def test_unknown():
    assert normalize_model("Zhiguli", "eski mashina", IDX) is None
