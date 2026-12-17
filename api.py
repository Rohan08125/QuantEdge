from typing import Annotated
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, model_validator

from edge.model import Policy, optimize, risk, stress, moments, contributions

app = FastAPI(title="QuantEdge", version="1.0")
Vector = Annotated[list[FiniteFloat], Field(min_length=2, max_length=30)]


class Panel(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    assets: list[str] = Field(min_length=2, max_length=30)
    returns: list[Vector] = Field(min_length=3, max_length=30000,
                                  description="Daily simple returns, oldest first, in asset order.")
    shrink: float = Field(.25, ge=0, le=1)

    @model_validator(mode="after")
    def validate_panel(self):
        n = len(self.assets)
        if len(set(self.assets)) != n or any(not a.strip() for a in self.assets):
            raise ValueError("Unique asset labels required.")
        if any(len(row) != n or min(row) <= -1 or max(row) > 100 for row in self.returns):
            raise ValueError("Check row length and decimal return units.")
        for field in ("previous", "weights", "shocks"):
            vector = getattr(self, field, None)
            if vector is not None and (len(vector) != n or max(map(abs, vector)) > 100 or
                    (field != "shocks" and abs(sum(vector)-1) > 1e-6)):
                raise ValueError(f"Invalid {field} vector.")
        return self

    def frame(self):
        return pd.DataFrame(self.returns, columns=self.assets)


class Allocation(Panel):
    method: str = "Minimum variance"
    floor: float = Field(0, ge=-5)
    cap: float = Field(1, le=5)
    leverage: float = Field(1, ge=1, le=5)
    previous: Vector | None = None
    turnover: float | None = Field(None, ge=0, le=10)
    rf: float = Field(0, ge=-1, le=1)
    penalty: float = Field(4, gt=0, le=10000)


class Exposure(Panel):
    weights: Vector
    shocks: Vector | None = None
    alpha: float = Field(.95, ge=.9, le=.99)
    horizon: int = Field(63, ge=1, le=252)
    seed: int = Field(42, ge=0)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/optimize")
def allocate(q: Allocation):
    if q.turnover is not None and q.previous is None:
        raise HTTPException(422, "Turnover needs previous weights.")
    x = q.frame()
    try:
        p = Policy(**q.model_dump(exclude={"assets","returns","previous"}))
        w = optimize(x, p, q.previous)
        mu, s = moments(x, p.shrink)
        return dict(weights=dict(zip(q.assets, w.tolist())), annual_mean=float(mu@w),
                    annual_volatility=float(np.sqrt(w@s@w)),
                    volatility_contribution=(dict(zip(q.assets, contributions(s,w).tolist()))
                                             if w@s@w > 1e-20 else None))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/risk")
def exposure(q: Exposure):
    x, w = q.frame(), np.array(q.weights)
    try:
        table, ci, fan = risk(x,w,q.alpha,q.seed,horizon=q.horizon,shrink=q.shrink)
        return dict(daily_losses=table.to_dict("index"), mc_var_ci95=ci,
                    wealth=fan.to_dict("records"),
                    stress_returns=stress(x,w,q.shocks or [-.05]*len(w)))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
