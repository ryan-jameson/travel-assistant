import json
from datetime import datetime
from langchain.schema import AIMessage, HumanMessage, SystemMessage
from typing_extensions import Annotated, TypedDict, List
from langgraph.graph.message import add_messages
from sqlalchemy.orm import Session
from src.models import Itinerary, SessionLocal, UserContext, User


class State(TypedDict):
    user_name: str
    user_id: int
    itinerary_name: str
    messages: Annotated[List[SystemMessage | HumanMessage | AIMessage], add_messages]
    destination: str # 目的地
    departure: str # 出发地
    start_date: str # 游玩开始日期
    end_date: str # 游玩结束日期
    time: str # 游玩天数
    preferences: str # 游玩喜好（如：博物馆、咖啡馆，摄影，人文）
    partner: str # 同行人
    details: str # 行程攻略
    flag: str


def create_state(
    user_name: str,
    user_id: int,
    itinerary_name: str,
    destination: str,
    departure: str,
    start_date: str,
    end_date: str,
    time: str,
    preferences: str,
    partner: str,
    details: str,
) -> State:
    return State(
        user_name=user_name,
        user_id=user_id,
        itinerary_name=itinerary_name,
        destination=destination,
        departure=departure,
        start_date=start_date,
        end_date=end_date,
        time=time,
        preferences=preferences,
        partner=partner,
        details=details,
        messages=[SystemMessage(content=""), HumanMessage(content=""), AIMessage(content="")],
        flag="stay"
    )

def init_state(user: User, itinerary: Itinerary) -> State:
    return State(
        user_name=user.username,
        user_id=user.id,
        itinerary_name=getattr(itinerary, "itinerary_name", "Unknown") or "Unknown",
        destination=getattr(itinerary, "destination", "Unknown") or "Unknown",
        departure=getattr(itinerary, "departure", "Unknown") or "Unknown",
        start_date=getattr(itinerary, "start_date", "Unknown") or "Unknown",
        end_date=getattr(itinerary, "end_date", "Unknown") or "Unknown",
        time="12:00 PM",  # 默认值
        preferences=getattr(itinerary, "preferences", "No preferences") or "No preferences",
        partner=getattr(itinerary, "partner", "No partner") or "No partner",
        details=getattr(itinerary, "details", "No details") or "No details",
        messages=[SystemMessage(content=""), HumanMessage(content=""), AIMessage(content="")],
        flag="stay"
    )

def init_itinerary(db: Session, user_id: int, state: State):
    itinerary = Itinerary(
        user_id=user_id,
        itinerary_name=state["itinerary_name"],
        destination=state["destination"],
        departure=state["departure"],
        start_date=state["start_date"],
        end_date=state["end_date"],
        time=state["time"],
        preferences=state["preferences"],
        partner=state["partner"],
        details=state["details"],
    )
    db.add(itinerary)
    db.commit()
    db.refresh(itinerary)

    # 存储 messages 在 UserContext
    # save_user_messages(db, user_id, state["messages"])

    return itinerary


# 获取 Itinerary
def get_itinerary_by_user(db: Session, user_id: int, itinerary_id: int):
    return db.query(Itinerary).filter(Itinerary.user_id == user_id, Itinerary.id == itinerary_id).first()


# 更新 Itinerary
def update_itinerary(db: Session, user_id: int, itinerary_id: int, updated_state: State):
    itinerary = db.query(Itinerary).filter(Itinerary.user_id == user_id, Itinerary.id == itinerary_id).first()
    if not itinerary:
        return init_itinerary(db, user_id, updated_state)

    itinerary.destination = updated_state["destination"]
    itinerary.itinerary_name = updated_state["itinerary_name"]
    itinerary.departure = updated_state["departure"]
    itinerary.start_date = updated_state["start_date"]
    itinerary.end_date = updated_state["end_date"]
    itinerary.time = updated_state["time"]
    itinerary.preferences = updated_state["preferences"]
    itinerary.partner = updated_state["partner"]
    itinerary.details = updated_state["details"]

    db.commit()
    db.refresh(itinerary)

    # 更新 messages
    save_user_messages(db, user_id, updated_state["messages"])

    return itinerary


# 删除 Itinerary
def delete_state_from_db(db: Session, user_id: int, itinerary_id: int):
    itinerary = db.query(Itinerary).filter(Itinerary.user_id == user_id, Itinerary.id == itinerary_id).first()
    if not itinerary:
        return False

    db.delete(itinerary)
    db.commit()
    return True


# 存储 messages 在 UserContext
# def save_user_messages(db: Session, user_id: int, messages: List[SystemMessage | HumanMessage | AIMessage]):
#     context = db.query(UserContext).filter(UserContext.user_id == user_id).first()
#     messages_json = json.dumps([{'role': msg.role, 'content': msg.content, 'response_metadata': msg.response_metadata} for msg in messages])
#
#     if context:
#         context.context_data = messages_json  # 更新消息
#     else:
#         context = UserContext(user_id=user_id, context_data=messages_json)
#         db.add(context)
#
#     db.commit()
#     db.refresh(context)
#     return context


# 获取 messages
# def get_user_messages(db: Session, user_id: int):
#     context = db.query(UserContext).filter(UserContext.user_id == user_id).first()
#     return json.loads(context.context_data) if context and context.context_data else []

def get_id(db: Session, user_id: int, itinerary_name: str):
    itinerary = db.query(Itinerary).filter(Itinerary.user_id == user_id, Itinerary.itinerary_name == itinerary_name).first()
    return itinerary.id

def get_State(db: Session, user_id: int, itinerary_id: int):
    itinerary = db.query(Itinerary).filter(Itinerary.user_id == user_id, Itinerary.id == itinerary_id).first()
    user = db.query(User).filter(User.id == user_id).first()
    return create_state(
        user_name=user.username,
        user_id=user_id,
        itinerary_name=itinerary.itinerary_name,
        destination=itinerary.destination,
        departure=itinerary.departure,
        start_date=itinerary.start_date,
        end_date=itinerary.end_date,
        time=itinerary.time,
        preferences=itinerary.preferences,
        partner=itinerary.partner,
        details=itinerary.details
    )
def test_state_functions():
    db: Session = SessionLocal()

    # # Create a state
    # state = create_state(
    #     user_name="alice",
    #     user_id=1,
    #     itinerary_name="Spring Trip",
    #     destination="Paris",
    #     departure="New York",
    #     start_date=datetime(2023, 4, 1),
    #     end_date=datetime(2023, 4, 10),
    #     time="10:00 AM",
    #     preferences="Museum, Cafe",
    #     partner="Bob",
    #     details="A romantic trip to Paris"
    # )
    #
    # # Initialize itinerary
    # # itinerary = init_itinerary(db, user_id=1, state=state)
    # # print(f"Initialized Itinerary: {itinerary.itinerary_name}, Destination: {itinerary.destination}")
    ID = get_id(db, user_id=1, itinerary_name="Spring Trip Updated")
    # # Get itinerary by user
    # itinerary = get_itinerary_by_user(db, user_id=1, itinerary_id=ID)
    # print(f"Retrieved Itinerary: {itinerary.itinerary_name}, Destination: {itinerary.destination}")
    #
    # # Update itinerary
    # updated_state = create_state(
    #     user_name="alice",
    #     user_id=1,
    #     itinerary_name="Spring Trip Updated",
    #     destination="London",
    #     departure="New York",
    #     start_date=datetime(2023, 4, 1),
    #     end_date=datetime(2023, 4, 10),
    #     time="10:00 AM",
    #     preferences="Museum, Cafe",
    #     partner="Bob",
    #     details="A romantic trip to London"
    # )
    # updated_itinerary = update_itinerary(db, user_id=1, itinerary_id=ID, updated_state=updated_state)
    # print(f"Updated Itinerary: {updated_itinerary.itinerary_name}, Destination: {updated_itinerary.destination}")

    # Delete itinerary
    delete_success = delete_state_from_db(db, user_id=1, itinerary_id=ID)
    print(f"Deleted Itinerary: {delete_success}")

    db.close()

if __name__ == "__main__":
    test_state_functions()