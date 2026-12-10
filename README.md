# 🤖 AI 고객문의 관리 시스템

> Claude AI 기반 고객 문의 자동 분류·답변 생성 시스템

## 📌 프로젝트 개요

다채널(전화·이메일·카카오톡·SMS·메신저)로 접수되는 고객 문의를 AI가 자동으로 분석하여
유형 분류, 긴급도 판단, 담당 부서 배정, 답변 초안을 생성하는 통합 관리 시스템입니다.

## 🎯 주요 기능

- **AI 자동 분석**: 문의 접수 시 Claude AI가 즉시 유형·요약·긴급도·답변 생성
- **대시보드**: 문의 유형별·상태별·채널별·긴급도별 현황 차트
- **문의 목록**: 필터링, 상세 보기, 담당자 배정, 상태 변경
- **지식베이스**: 처리 완료 문의를 FAQ로 자동 등록하여 RAG 기반 답변 품질 향상

## 🛠 기술 스택

| 구분 | 기술 |
|------|------|
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| AI | Anthropic Claude API (claude-haiku-5-5) |
| Frontend | HTML, CSS, JavaScript (SPA) |
| Server | Uvicorn (ASGI) |

## 📂 프로젝트 구조

```
ai-customer-service/
├── main.py          # FastAPI 앱, API 라우터
├── ai_service.py    # Claude AI 분석 모듈
├── database.py      # SQLAlchemy 모델 (Inquiry, KnowledgeBase, ProcessHistory)
├── seed_data.py     # 가상 데이터 생성
├── templates/
│   └── index.html   # 단일 페이지 애플리케이션 (대시보드·문의목록·지식베이스)
├── requirements.txt
└── .env.example     # 환경변수 템플릿
```

## 🚀 실행 방법

```bash
# 1. 패키지 설치
python -m pip install -r requirements.txt

# 2. 환경변수 설정
cp .env.example .env
# .env 파일에 ANTHROPIC_API_KEY 입력

# 3. 서버 실행
python -m uvicorn main:app --reload --port 8000
```

접속: http://localhost:8000

## 💡 시스템 흐름

```
고객 문의 접수 (다채널)
        ↓
Claude AI 자동 분석
  · 유형 분류 (7개 카테고리)
  · 긴급도 판단 (높음/보통/낮음)
  · 담당 부서 자동 배정 (5개 부서)
  · 맞춤 답변 초안 생성
        ↓
담당자 검토 → 상태 업데이트
        ↓
완료 처리 → 지식베이스(FAQ) 자동 등록
```

## 📸 화면 구성

- **대시보드**: 전체 현황 통계 + 4개 현황 차트
- **문의 목록**: 필터·정렬·상세보기·상태변경
- **지식베이스**: AI 답변 기반 FAQ 자동 축적
