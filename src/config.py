"""Paths,Provider and Model settings"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT=Path(__file__).resolve().parent.parent

DEFAULT_MODELS ={
    "openai":"gpt-4o-mini",
    "gemini":"gemini-3.5-flash-lite"
}


@dataclass(frozen=True)
class Settings:
    provider:str
    model:str
    data_dir:Path
    output_dir:Path
    log_dir:Path


def _resolve_path(raw:str|None,default:Path)->Path:
    if not raw:
        return default
    path=Path(raw)
    if not  path.is_absolute():
        path=ROOT/path
    return path


def load_settings(
        data_dir:str|None=None,
        output_dir:str|None=None,
        provider:str|None=None,
)->Settings:
    load_dotenv(ROOT/".env")

    selected=(provider or os.getenv("LLM_PROVIDER") or "gemini").strip().lower()
    if selected not in DEFAULT_MODELS:
        allowed=",".join(DEFAULT_MODELS)  
        raise ValueError(f"LLM_PROVIDER must be one of : {allowed}")
    model=(os.getenv("LLM_MODEL") or DEFAULT_MODELS[selected]).strip()
    if not model:
        raise ValueError("LLM_MODEL is empty")

    return Settings(
        provider=selected,
        model=model,
        data_dir=_resolve_path(data_dir or os.getenv("DATA_DIR"),ROOT/"data"),
        output_dir=_resolve_path(output_dir or os.getenv("OUTPUT_DIR"),ROOT/"output"),
        log_dir=ROOT/"logs"
    )
