from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Iterable
from urllib.parse import quote
from urllib.request import Request, urlopen

from .config import Settings


@dataclass(frozen=True)
class Article:
    title: str
    link: str
    published_at: str


class NewsAlarmService:
    def __init__(self, settings: Settings):
        self.settings = settings

    def fetch_ai_news(self) -> list[Article]:
        query = quote(self.settings.news_query)
        rss_url = (
            "https://news.google.com/rss/search"
            f"?q={query}&hl=ko&gl=KR&ceid=KR:ko"
        )
        response_text = self._http_get_text(rss_url)

        items = response_text.split("<item>")[1 : self.settings.news_limit + 1]
        articles: list[Article] = []

        for item in items:
            title = self._extract_tag(item, "title")
            link = self._extract_tag(item, "link")
            pub_date = self._extract_tag(item, "pubDate")
            published_at = self._to_local_time(pub_date)
            articles.append(Article(title=title, link=link, published_at=published_at))

        return articles

    def summarize(self, articles: Iterable[Article]) -> str:
        article_list = list(articles)
        if not article_list:
            return "오늘은 수집된 AI 뉴스가 없습니다."

        if self.settings.openai_api_key:
            ai_summary = self._summarize_with_openai(article_list)
            if ai_summary:
                return ai_summary

        lines = [
            "오늘의 AI 뉴스 핵심 요약:",
            f"- 총 {len(article_list)}건의 주요 기사가 수집되었습니다.",
            "- 생성형 AI, 반도체, 정책/규제, 서비스 출시 동향을 우선 확인하세요.",
            "- 아래 링크에서 주요 기사를 빠르게 확인할 수 있습니다.",
        ]
        return "\n".join(lines)

    def build_message(self, summary: str, articles: Iterable[Article]) -> str:
        now_text = datetime.now().strftime("%Y-%m-%d %H:%M")
        article_lines = [
            f"• {article.title} ({article.published_at})\n{article.link}"
            for article in articles
        ]

        return "\n\n".join(
            [
                f":robot_face: AI 뉴스 아침 브리핑 ({now_text})",
                summary,
                "\n".join(article_lines) if article_lines else "기사 없음",
            ]
        )

    def send_slack_alarm(self, message: str) -> None:
        if not self.settings.slack_webhook_url:
            raise ValueError("SLACK_WEBHOOK_URL이 설정되지 않았습니다.")

        payload = json.dumps({"text": message}).encode("utf-8")
        request = Request(
            self.settings.slack_webhook_url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=20) as response:
            status = response.getcode()
        if status >= 400:
            raise RuntimeError(f"Slack webhook 요청 실패: HTTP {status}")

    def run_once(self) -> None:
        articles = self.fetch_ai_news()
        summary = self.summarize(articles)
        message = self.build_message(summary, articles)
        self.send_slack_alarm(message)

    def _extract_tag(self, xml_item: str, tag_name: str) -> str:
        start = f"<{tag_name}>"
        end = f"</{tag_name}>"
        if start not in xml_item or end not in xml_item:
            return ""
        return xml_item.split(start, maxsplit=1)[1].split(end, maxsplit=1)[0].strip()

    def _to_local_time(self, raw: str) -> str:
        if not raw:
            return "시간 미상"
        try:
            dt = parsedate_to_datetime(raw)
            return dt.strftime("%Y-%m-%d %H:%M")
        except Exception:
            return raw

    def _http_get_text(self, url: str) -> str:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"}, method="GET")
        with urlopen(request, timeout=20) as response:
            return response.read().decode("utf-8", errors="ignore")

    def _summarize_with_openai(self, articles: list[Article]) -> str:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.settings.openai_api_key)
            prompt_lines = [
                "다음 AI 뉴스 목록을 4줄 이내 한국어 브리핑으로 요약해줘.",
                "각 줄은 핵심 트렌드 중심으로 작성해줘.",
                "",
            ]
            prompt_lines.extend(
                [f"- {article.title} | {article.link}" for article in articles]
            )

            completion = client.chat.completions.create(
                model=self.settings.openai_model,
                messages=[{"role": "user", "content": "\n".join(prompt_lines)}],
                temperature=0.3,
            )
            return completion.choices[0].message.content or ""
        except Exception:
            return ""
