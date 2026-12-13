"""Local nutrition service: deterministic calculations, no meal history storage."""
import json
import sqlite3
import subprocess
from contextlib import closing
from pathlib import Path
from typing import Annotated

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parent.parent
KEYS = ("kcal", "protein", "carbs", "fat", "fibre")
Energy = Annotated[float, Field(ge=0, le=1000, allow_inf_nan=False)]
Macro = Annotated[float, Field(ge=0, le=100, allow_inf_nan=False)]


class Label(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kcal: Energy
    protein: Macro
    carbs: Macro
    fat: Macro
    fibre: Macro


class Ingredient(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(max_length=60)
    grams: float = Field(gt=0, le=5000, allow_inf_nan=False)
    custom: Label | None = None


class Meal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rows: list[Ingredient] = Field(min_length=1, max_length=31)


def seed_database(db_path):
    # Keep the offline browser and SQL service on the same food catalogue.
    raw = subprocess.run(
        ["node", "-e", "process.stdout.write(JSON.stringify(require('./engine.js').foods))"],
        cwd=ROOT, capture_output=True, text=True, check=True, timeout=10,
    ).stdout
    foods = json.loads(raw)
    with closing(sqlite3.connect(db_path)) as db, db:
        db.executescript((ROOT / "backend/schema.sql").read_text(encoding="utf-8"))
        db.execute("DELETE FROM foods")
        db.executemany(
            "INSERT INTO foods VALUES (?, ?, ?, ?, ?, ?, ?)",
            [(f["id"], f["name"], *(f[k] for k in KEYS)) for f in foods],
        )


def create_app(db_path):
    seed_database(db_path)
    app = FastAPI(title="Platewise Nutrition API", version="1.0")

    @app.get("/health")
    def health():
        return {"status": "ok", "engine": "python-sqlite"}

    @app.get("/api/foods")
    def foods():
        with closing(sqlite3.connect(db_path)) as db:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute("SELECT * FROM foods ORDER BY id")]

    @app.post("/api/nutrition")
    def nutrition(meal: Meal):
        result = dict.fromkeys(KEYS, 0.0)
        with closing(sqlite3.connect(db_path)) as db:
            db.row_factory = sqlite3.Row
            for item in meal.rows:
                row = db.execute("SELECT * FROM foods WHERE id = ?", (item.id,)).fetchone()
                if row is not None:
                    values = dict(row)
                elif item.id == "" and item.custom is not None:
                    values = item.custom.model_dump()
                else:
                    raise HTTPException(422, "Unknown food: choose a reference or enter a nutrition label.")
                for key in KEYS:
                    result[key] += values[key] * item.grams / 100
        return {"nutrients": result, "engine": "python-sqlite", "estimated": True}

    return app


if __name__ == "__main__":
    data = ROOT / "data"
    data.mkdir(exist_ok=True, mode=0o700)
    uvicorn.run(create_app(data / "foods.sqlite3"), host="127.0.0.1", port=8081,
                access_log=False)
