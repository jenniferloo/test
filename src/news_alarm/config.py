from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    timezone: str = "Asia/Seoul"
    alarm_hour: int = 8
    alarm_minute: int = 0
    news_query: str = "AI"
    news_limit: int = 10
    slack_webhook_url: str = ""
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"



def load_settings() -> Settings:
    return Settings(
        timezone=os.getenv("TIMEZONE", "Asia/Seoul"),
        alarm_hour=int(os.getenv("ALARM_HOUR", "8")),
        alarm_minute=int(os.getenv("ALARM_MINUTE", "0")),
        news_query=os.getenv("NEWS_QUERY", "AI"),
        news_limit=int(os.getenv("NEWS_LIMIT", "10")),
        slack_webhook_url=os.getenv("SLACK_WEBHOOK_URL", ""),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    )
