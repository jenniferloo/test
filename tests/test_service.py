import unittest

from src.news_alarm.config import Settings
from src.news_alarm.service import Article, NewsAlarmService


class NewsAlarmServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = Settings(slack_webhook_url="https://example.com")
        self.service = NewsAlarmService(self.settings)

    def test_summarize_fallback_contains_count(self) -> None:
        articles = [
            Article(title="A", link="https://a", published_at="2026-01-01 08:00"),
            Article(title="B", link="https://b", published_at="2026-01-01 08:10"),
        ]

        summary = self.service.summarize(articles)

        self.assertIn("총 2건", summary)

    def test_build_message_includes_title_and_link(self) -> None:
        articles = [
            Article(
                title="AI 반도체 뉴스",
                link="https://example.com/news",
                published_at="2026-01-01 08:00",
            )
        ]

        message = self.service.build_message("요약", articles)

        self.assertIn("AI 반도체 뉴스", message)
        self.assertIn("https://example.com/news", message)


if __name__ == "__main__":
    unittest.main()
