"""LLM Calls .Structed extraction is validated with pydantic"""

from __future__ import annotations

import json
import logging
import os
import re
import warnings
from typing import TypeVar

os.environ.setdefault("GRPC_VERBOSITY", "NONE")
os.environ.setdefault("GLOG_minloglevel", "3")

from openai import OpenAI
from pydantic import BaseModel, ValidationError

with warnings.catch_warnings():
    warnings.simplefilter("ignore", FutureWarning)
    import google.generativeai as genai

try:
    from src.prompts import email_messages, extraction_messages, summary_messages
    from src.schemas import ComplaintExtraction
except ModuleNotFoundError:
    from prompts import email_messages, extraction_messages, summary_messages
    from schemas import ComplaintExtraction


logger=logging.getLogger("complaint_workflow.llm")

T=TypeVar("T",bound=BaseModel)

class LLMClient:
    def __init__(self,provider:str,model:str)->None:
        self.provider=provider
        self.model=model
        if provider=="openai":
            self._openai=OpenAI(api_key=_require_key("OPENAI_API_KEY","OpenAI"),timeout=90)
        elif provider=="gemini":
            genai.configure(api_key=_require_key("GEMINI_API_KEY","Gemini"))
            self._openai=None
        else:
            raise ValueError(f"Unsupported provider ;{provider}")

    def extract_case(self,document_text:str)->ComplaintExtraction:
        system,user=extraction_messages(document_text)
        return self.generate_structured(system,user,ComplaintExtraction,temperature=0.3)

    def write_email(self,document_text:str,case:ComplaintExtraction)->str:
        system,user=email_messages(document_text,case)
        return self.complete(system,user,temperature=0.2,json_mode=False)
    
    def write_summary(self,document_text:str,case:ComplaintExtraction)->str:
        system,user=summary_messages(document_text,case)
        return self.complete(system,user,temperature=0.2,json_mode=False)
        
    def generate_structured(
            self,
            system:str,
            user:str,
            model:type[T],
            temperature:float,
    )->T:
        last_error:Exception|None=None
        prompt=user
        for attempt in range(1,3):
            raw=self.complete(system,prompt,temperature=temperature,json_mode=True)
            try:
                return model.model_validate(extract_json(raw))
            except (json.JSONDecodeError,ValidationError,ValueError) as exc:
                last_error=exc
                logger.warning("structured output failed validation on attempt %s:%s",attempt,exc)
                prompt=(f"{user}\n\nThe Previous JSON failed validation:\n{exc}\n"
                "Return a corrected JSON object only"
                )
        raise ValueError(f"Structured extraction failed after retry:{last_error}")

    def complete(self,system:str,user:str,*,temperature:float,json_mode:bool=False)->str:
        if self.provider=="openai":
            return self._complete_openai(system,user,temperature,json_mode)
        return self._complete_gemini(system,user,temperature,json_mode)

    def _complete_openai(self,system:str,user:str,temperature:float,json_mode:bool)->str:
        request={
            "model":self.model,
            "temperature":temperature,
            "messages":[
                {"role":"system","content":system},
                {"role":"user","content":user},

            ],
        }

        if json_mode:
            request["response_format"]={"type":"json_object"}
        try:
            response=self._openai.chat.completions.create(**request)
        except Exception:
            if not json_mode:
                raise
            logger.warning("OPENAI JSON mode was rejected.Retyring without response_format.")
            request.pop("response_format",None)
            response=self._openai.chat.completions.create(**request)

        content=response.choices[0].message.content
        if not content or not content.strip():
            raise RuntimeError(f"The model returned an Empty response")
        return content.strip()
    
    def _complete_gemini(self, system: str, user: str, temperature: float, json_mode: bool) -> str:
            model = genai.GenerativeModel(self.model, system_instruction=system)
            config = {"temperature": temperature}
            if json_mode:
                config["response_mime_type"] = "application/json"
            try:
                response = model.generate_content(
                    user,
                    generation_config=config,
                    request_options={"timeout": 90},
                )
            except Exception:
                if not json_mode:
                    raise
                logger.warning("Gemini JSON mode was rejected. Retrying without response_mime_type.")
                config.pop("response_mime_type", None)
                response = model.generate_content(
                    user,
                    generation_config=config,
                    request_options={"timeout": 90},
                )
            text = getattr(response, "text", "") or ""
            if not text.strip():
                raise RuntimeError("The model returned an empty response.")
            return text.strip()


def extract_json(raw: str) -> dict:
    text = raw.strip()
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    if fenced:
        text = fenced.group(1).strip()
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end <= start:
            raise
        value = json.loads(text[start : end + 1])
    if not isinstance(value, dict):
        raise ValueError("The model response was not a JSON object.")
    return value


def _require_key(env_name: str, provider: str) -> str:
    key = os.getenv(env_name, "").strip()
    if not key:
        raise RuntimeError(
            f"{env_name} is missing. Copy .env.example to .env and add your {provider} API key."
        )
    return key





    


