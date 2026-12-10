from database import SessionLocal, init_db, Inquiry, KnowledgeBase, ProcessHistory
from datetime import datetime, timedelta
import random

CHANNELS = ["전화", "이메일", "카카오톡", "문자(SMS)", "메신저"]
CATEGORIES = ["제품불량", "배송문의", "환불요청", "사용방법", "결제오류", "서비스불만", "기타문의"]
DEPTS = {"제품불량": "품질지원팀", "배송문의": "고객경험팀", "환불요청": "고객경험팀",
         "사용방법": "현장지원팀", "결제오류": "업무혁신팀", "서비스불만": "매니저지원실", "기타문의": "현장지원팀"}
URGENCY = ["높음", "보통", "낮음"]
STATUSES = ["접수", "처리중", "이관", "완료"]

SAMPLE_INQUIRIES = [
    ("김민준", "minjun@email.com", "주문한 제품이 작동이 안됩니다. 전원이 아예 켜지지 않아요."),
    ("이서연", "seoyeon@email.com", "3일 전에 주문했는데 아직 배송이 안 왔어요. 어디 있나요?"),
    ("박지호", "jiho@email.com", "환불 신청했는데 2주가 지나도 처리가 안 됩니다."),
    ("최수아", "sua@email.com", "앱 사용 방법을 모르겠어요. 메뉴가 너무 복잡해요."),
    ("정도윤", "doyun@email.com", "결제했는데 금액이 두 번 빠져나갔어요. 확인 부탁드립니다."),
    ("강하은", "haeun@email.com", "서비스 품질이 너무 떨어집니다. 담당자 연결해주세요."),
    ("윤시우", "siwoo@email.com", "제품 색상이 주문한 것과 다르게 왔어요."),
    ("임나은", "naeun@email.com", "배송 주소 변경이 가능한가요?"),
    ("오준서", "junseo@email.com", "멤버십 포인트가 갑자기 사라졌어요."),
    ("한지아", "jia@email.com", "제품 보증기간이 얼마나 되나요?"),
    ("노현우", "hyunwoo@email.com", "앱 로그인이 안 됩니다. 비밀번호 초기화도 안 돼요."),
    ("신예은", "yeeun@email.com", "주문 취소하고 싶은데 버튼이 안 눌립니다."),
    ("권태양", "taeyang@email.com", "제품 설명서를 분실했어요. 다시 받을 수 있나요?"),
    ("백채원", "chaewon@email.com", "해외 배송도 되나요? 미국으로 보내고 싶어요."),
    ("남지훈", "jihoon@email.com", "이벤트 쿠폰이 적용이 안 됩니다."),
]

FAQ_DATA = [
    ("배송문의", "배송 기간은 얼마나 걸리나요?", "일반 배송은 2~3 영업일, 빠른 배송은 익일 도착입니다."),
    ("배송문의", "배송 주소 변경이 가능한가요?", "출고 전에는 변경 가능합니다. 고객센터로 연락주시면 도와드립니다."),
    ("환불요청", "환불은 얼마나 걸리나요?", "환불 신청 후 3~5 영업일 내 처리됩니다."),
    ("환불요청", "환불 조건이 어떻게 되나요?", "수령 후 7일 이내, 미사용 제품에 한해 환불 가능합니다."),
    ("제품불량", "제품 보증기간은 얼마인가요?", "구매일로부터 1년간 무상 보증 서비스를 제공합니다."),
    ("제품불량", "제품이 고장났을 때 어떻게 하나요?", "고객센터로 연락주시면 무상 수리 또는 교환 처리해드립니다."),
    ("결제오류", "중복 결제가 발생했어요.", "고객센터로 연락주시면 즉시 확인 후 환불 처리해드립니다."),
    ("사용방법", "앱 비밀번호를 잊어버렸어요.", "로그인 화면에서 '비밀번호 찾기'를 클릭하시면 이메일로 재설정 링크를 보내드립니다."),
    ("기타문의", "멤버십 포인트는 어떻게 사용하나요?", "결제 시 포인트 사용 옵션을 선택하시면 1포인트=1원으로 사용 가능합니다."),
    ("기타문의", "해외 배송이 가능한가요?", "현재 미국, 일본, 중국 등 20개국으로 해외 배송 서비스를 제공합니다."),
]

def seed():
    init_db()
    db = SessionLocal()

    if db.query(Inquiry).count() > 0:
        print("이미 데이터가 있습니다.")
        db.close()
        return

    for i, (name, email, content) in enumerate(SAMPLE_INQUIRIES):
        category = CATEGORIES[i % len(CATEGORIES)]
        inquiry = Inquiry(
            channel=CHANNELS[i % len(CHANNELS)],
            customer_name=name,
            customer_email=email,
            content=content,
            category=category,
            summary=content[:50] + "...",
            urgency=URGENCY[i % len(URGENCY)],
            assigned_dept=DEPTS.get(category, "현장지원팀"),
            status=STATUSES[i % len(STATUSES)],
            created_at=datetime.now() - timedelta(hours=random.randint(1, 72))
        )
        db.add(inquiry)

    for category, question, answer in FAQ_DATA:
        kb = KnowledgeBase(category=category, question=question, answer=answer, source="FAQ")
        db.add(kb)

    db.commit()
    db.close()
    print(f"✅ 가상 데이터 생성 완료: 문의 {len(SAMPLE_INQUIRIES)}건, FAQ {len(FAQ_DATA)}건")

if __name__ == "__main__":
    seed()
