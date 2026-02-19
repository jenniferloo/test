# AI 뉴스 아침 알람 서비스

매일 아침 지정된 시각에 AI 관련 뉴스를 수집하고 요약해서 Slack 웹훅으로 알람을 보내는 파이썬 서비스입니다.

## 기능
- Google News RSS에서 `AI` 키워드 기사 수집
- 최근 기사 제목/링크를 기반으로 간단 요약 생성
- OpenAI API 키가 있으면 LLM 요약, 없으면 규칙 기반 요약으로 자동 폴백
- 매일 지정 시각(기본: 오전 08:00, Asia/Seoul) 자동 실행
- Slack Incoming Webhook으로 알림 전송

## 빠른 시작
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m src.news_alarm.main
```

## 환경 변수
- `TIMEZONE`: 타임존 (기본값: `Asia/Seoul`)
- `ALARM_HOUR`: 실행 시각(시, 0~23, 기본값: `8`)
- `ALARM_MINUTE`: 실행 분(0~59, 기본값: `0`)
- `NEWS_QUERY`: 검색 키워드 (기본값: `AI`)
- `NEWS_LIMIT`: 수집 기사 수 (기본값: `10`)
- `SLACK_WEBHOOK_URL`: Slack Incoming Webhook URL (**필수**)
- `OPENAI_API_KEY`: OpenAI API Key (선택)
- `OPENAI_MODEL`: 요약 모델명 (기본값: `gpt-4o-mini`)

## 동작 방식
1. RSS에서 AI 관련 기사 수집
2. LLM 요약(가능 시) 또는 규칙 기반 요약 생성
3. Slack 메시지 전송

## 테스트
```bash
python -m unittest discover -s tests
```
