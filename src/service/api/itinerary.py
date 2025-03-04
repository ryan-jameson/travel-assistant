from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database import get_db
from datetime import datetime, timezone
from src.service.schemas.itinerary import ItineraryRequest, ItineraryResponse
from src.auth import get_current_user
from src.models import Itinerary
import json
from src.service.workflow.graph_test import update_itinerary_state  # 之后会开发

router = APIRouter()


# 生成行程 API
# @router.post("/", response_model=ItineraryResponse)
# def create_itinerary(
#         request: ItineraryRequest,
#         db: Session = Depends(get_db),
#         current_user=Depends(get_current_user)
# ):
#     if request.user_id != current_user.id:
#         raise HTTPException(status_code=403, detail="You can only create itineraries for yourself.")
#
#     itinerary = generate_itinerary(request, db)
#
#     return {
#         "user_id": current_user.id,
#         "destination": request.destination,
#         "itinerary_details": itinerary,
#         "created_at": datetime.now(timezone.utc)
#     }

# 生成行程 API
@router.post("/", response_model=ItineraryResponse)
def create_itinerary(
        request: ItineraryRequest,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):
    """创建旅行计划"""
    if request.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only create itineraries for yourself.")

    # ✅ 生成行程 (多轮对话逻辑)
    final_state, itinerary_details = update_itinerary_state("请帮我规划行程", request, db)

    # ✅ 存储行程到数据库
    new_itinerary = Itinerary(
        user_id=current_user.id,
        destination=request.destination,
        # departure=request.departure or "",
        # start_date=request.start_date or None,
        # end_date=request.end_date or None,
        # preferences=json.dumps(request.preferences or []),
        # itinerary_details=itinerary_details,
        created_at=datetime.now(timezone.utc)
    )
    db.add(new_itinerary)
    db.commit()

    # ✅ 返回行程详情
    return {
        "user_id": current_user.id,
        "destination": request.destination,
        "itinerary_details": itinerary_details,
        "created_at": datetime.now(timezone.utc)
    }