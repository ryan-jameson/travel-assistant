from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# 行程请求数据模型
class ItineraryRequest(BaseModel):
    user_id: int  # ✅ 必填
    departure: Optional[str] = None  # ✅ 可选
    destination: Optional[str] = None  # ✅ 可选
    start_date: Optional[datetime] = None  # ✅ 可选
    end_date: Optional[datetime] = None  # ✅ 可选
    preferences: Optional[list[str]] = []  # ✅ 可选，默认为空列表
    time: Optional[str] = None  # ✅ 可选
    partner: Optional[str] = None  # ✅ 可选

# 行程响应数据模型
class ItineraryResponse(BaseModel):
    user_id: int
    destination: str
    itinerary_details: str  # 行程详细信息
    created_at: datetime