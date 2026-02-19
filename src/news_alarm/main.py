from __future__ import annotations

import time

from .config import load_settings
from .service import NewsAlarmService


def main() -> None:
    settings = load_settings()
    service = NewsAlarmService(settings)

    print(
        f"AI 뉴스 알람 서비스 시작: 매일 {settings.alarm_hour:02d}:{settings.alarm_minute:02d} "
        f"({settings.timezone})"
    )

    while True:
        now = time.localtime()
        if now.tm_hour == settings.alarm_hour and now.tm_min == settings.alarm_minute:
            try:
                service.run_once()
                print("알람 전송 완료")
            except Exception as exc:
                print(f"알람 전송 실패: {exc}")
            time.sleep(60)
        time.sleep(1)


if __name__ == "__main__":
    main()
