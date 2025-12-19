from typing import List, Optional, Union
from pydantic import BaseModel, Field, field_validator
from datetime import date

class TripRequest(BaseModel):
    """旅游规划请求模型"""
    city: str = Field(..., description="旅游城市")
    start_date: str = Field(..., description="计划开始日期,格式YYYY-MM-DD")
    end_date: str = Field(..., description="计划结束日期,格式YYYY-MM-DD")
    travel_days: int = Field(..., description="计划旅行天数", gt=1, lt=30)
    transportation: str = Field(..., description="交通方式")
    accommodation: str = Field(..., description="住宿方式")
    preferences:List[str] = Field(default = [], description="用户偏好")
    free_text_input: Optional[str] = Field("", description="额外输入,用于定制化规划")

    class Config:
        json_schema_extra = {
            "example": {
                "city": "北京",
                "start_date": "2024-01-01",
                "end_date": "2024-01-05",
                "travel_days": 4,
                "transportation": "driving",
                "accommodation": "hotel",
                "preferences": ["历史", "美食"],
                "free_text_input": "我喜欢在城市中心游玩"
            }
        }

class POISearchRequest(BaseModel):
    """POI搜索请求模型"""
    city: str = Field(..., description="城市名称")
    keyword: str = Field(..., description="搜索关键词")
    citylimit: bool = Field(default = True, description="是否限制在城市内搜索")

class RouteRequest(BaseModel):
    """路线规划请求模型"""
    origin_address: str = Field(..., description="出发地")
    destination_address: str = Field(..., description="目的地")
    origin_city: str = Field(default = None, description="出发地城市")
    destination_city: str = Field(default = None, description="目的地城市")
    route_type: str = Field(default = "walking", description="路线类型: walking/driving/transit")

 #-----------响应模型-------------
class Location(BaseModel):
    """位置模型"""
    lng: float = Field(..., description="经度")
    lat: float = Field(..., description="纬度")


class Attraction(BaseModel):
    """景点模型"""
    name: str = Field(..., description="景点名称")
    address: str = Field(..., description="景点地址")
    location: Location = Field(..., description="景点位置")
    description: str = Field(..., description="景点描述")
    visit_duration: int = Field(..., description="访问时长(分钟)")
    category: Optional[str] = Field(default = "景点", description="景点分类")
    rating: Optional[float] = Field(default = None, description="景点评分")
    photos: Optional[List[str]] = Field(default_factory=list, description="景点照片URL列表")
    poi_id: Optional[str] = Field(default = "", description="景点ID")
    image_url: Optional[str] = Field(default = None, description="景点图片URL")
    ticket_price: int = Field(default = 0, description="门票价格")

class Meal(BaseModel):
    """美食模型"""
    type: str = Field(..., description="餐饮类型: breakfast/lunch/dinner/snack")
    name: str = Field(..., description="美食名称")
    address: str = Field(..., description="美食地址")
    location: Location = Field(..., description="美食位置")
    description: str = Field(..., description="美食描述")
    estimated_cost: int = Field(default = 0, description="估计成本(元)")


class Hotel(BaseModel):
    """酒店模型"""
    name: str = Field(..., description="酒店名称")
    address: str = Field(..., description="酒店地址")
    location: Location = Field(..., description="酒店位置")
    price_range: str = Field(..., description="酒店价格范围")
    rating: Optional[float] = Field(default = None, description="酒店评分")
    distance: str = Field(..., description="酒店离景区距离")
    type: str = Field(..., description="酒店类型")
    estimated_cost: int = Field(default = 0, description="估计成本(元)")

class DayPlan(BaseModel):
    """每天的计划模型"""
    date: str = Field(..., description="计划日期,格式YYYY-MM-DD")
    day_index: int = Field(..., description="计划日期的第几天,从0开始")
    description: str = Field(..., description="计划描述")
    transportation: str = Field(..., description="交通方式")
    accommodation: str = Field(..., description="住宿方式")
    hotel: Optional[Hotel] = Field(default = None, description="酒店信息")
    attractions: List[Attraction] = Field(default_factory=list, description="景点信息列表")
    meals: List[Meal] = Field(default_factory=list, description="美食信息列表")


class WeatherInfo(BaseModel):
    """天气信息模型"""
    date: str = Field(..., description="天气日期,格式YYYY-MM-DD")
    day_weather: str = Field(..., description="白天天气描述")
    night_weather: str = Field(..., description="晚上天气描述")
    day_temp: Union[int, None] = Field(default = 0, description="白天温度(摄氏度)")
    night_temp: Union[int, None] = Field(default = 0, description="晚上温度(摄氏度)")
    wind_direction: str = Field(default = "", description="风向")
    wind_power: str = Field(default = "", description="风速(公里/小时)")

    @field_validator('day_temp', 'night_temp', mode='before')
    @classmethod
    def parse_temperature(cls, v):
        """解析温度,移除°C等单位"""
        if isinstance(v, str):
            # 移除°C, ℃等单位符号
            v = v.replace('°C', '').replace('℃', '').replace('°', '').strip()
            try:
                return int(v)
            except ValueError:
                return 0
        return v


class Budget(BaseModel):
    """预算模型"""
    total_attractions: int = Field(default=0, description="景点门票总费用")
    total_hotels: int = Field(default=0, description="酒店总费用")
    total_meals: int = Field(default=0, description="餐饮总费用")
    total_transportation: int = Field(default=0, description="交通总费用")
    total: int = Field(default=0, description="总费用")


class TripPlan(BaseModel):
    """旅游计划模型"""
    city: str = Field(..., description="旅游城市")
    start_date: str = Field(..., description="计划开始日期,格式YYYY-MM-DD")
    end_date: str = Field(..., description="计划结束日期,格式YYYY-MM-DD")
    days: List[DayPlan] = Field(..., description="每天的计划列表")
    weather_info: List[WeatherInfo] = Field(default=[] , description="每天的天气信息列表")
    overall_suggestions: str = Field(default = "", description="整体建议")
    budget: Optional[Budget] = Field(default=None, description="预算信息")


class TripPlanResponse(BaseModel):
    """旅行计划响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(default="", description="消息")
    data: Optional[TripPlan] = Field(default=None, description="旅行计划数据")


class POIInfo(BaseModel):
    """POI信息"""
    id: str = Field(..., description="POI ID")
    name: str = Field(..., description="名称")
    type: str = Field(..., description="类型")
    address: str = Field(..., description="地址")
    location: Location = Field(..., description="经纬度坐标")
    tel: Optional[str] = Field(default=None, description="电话")


class POISearchResponse(BaseModel):
    """POI搜索响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(default="", description="消息")
    data: List[POIInfo] = Field(default=[], description="POI列表")


class RouteInfo(BaseModel):
    """路线信息"""
    distance: float = Field(..., description="距离(米)")
    duration: int = Field(..., description="时间(秒)")
    route_type: str = Field(..., description="路线类型")
    description: str = Field(..., description="路线描述")


class RouteResponse(BaseModel):
    """路线规划响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(default="", description="消息")
    data: Optional[List[RouteInfo]] = Field(default=None, description="路线信息")


class WeatherResponse(BaseModel):
    """天气查询响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(default="", description="消息")
    data: List[WeatherInfo] = Field(default=[], description="天气信息")


# ============ 错误响应 ============

class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = Field(default=False, description="是否成功")
    message: str = Field(..., description="错误消息")
    error_code: Optional[str] = Field(default=None, description="错误代码")