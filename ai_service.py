import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def analyze_inquiry(content: str, faq_context: str = "") -> dict:
    prompt = f"""고객 문의를 분석해주세요.

고객 문의 내용:
{content}

참고 FAQ:
{faq_context}

다음 JSON 형식으로만 응답하세요:
{{
  "category": "제품불량/배송문의/환불요청/사용방법/결제오류/서비스불만/기타문의 중 하나",
  "summary": "문의 내용 한 줄 요약",
  "urgency": "높음/보통/낮음 중 하나",
  "assigned_dept": "현장지원팀/매니저지원실/품질지원팀/고객경험팀/업무혁신팀 중 하나",
  "ai_answer": "고객에게 보낼 친절한 답변 (FAQ 참고하여 작성)"
}}"""

    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )

    import json
    text = next(block.text for block in message.content if hasattr(block, "text"))
    start = text.find("{")
    end = text.rfind("}") + 1
    return json.loads(text[start:end])
