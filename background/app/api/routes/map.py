from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ...models.schemas import (
    POISearchRequest,
    POISearchResponse,
    RouteRequest,
    RouteResponse,
    WeatherResponse
)
from ...services.amap_service import get_amap_service


router = APIRouter(prefix="/map",tags=["地图服务"])
@router.get(
    "/poi",
    response_model=POISearchResponse,
    summary="搜索POI",
    description="根据关键词搜索地图上的POI(兴趣点)"
)
async def search_poi(
    keywords: str = Query(..., description="搜索关键词"),
    city: Optional[str] = Query(None, description="所在城市"),
    citylimit: Optional[bool] = Query(False, description="是否限制在城市内搜索")
):
    """
    搜索POI
    
    :param keyword: 搜索关键词
    :param city: 所在城市
    :param citylimit: 是否限制在城市内搜索
    :return: POI搜索响应
    """
    try:
        amap_service = get_amap_service()
        response =  amap_service.search_poi(
            keywords=keywords,
            city=city,
            citylimit=citylimit

        )
        return POISearchResponse(
            success=True,
            message="POI搜索成功",
            data=response
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get(
    "/weather",
    response_model=WeatherResponse,
    summary="获取天气",
    description="根据城市获取天气信息"
)
async def get_weather(
    city: str = Query(..., description="所在城市")
):
    """
    获取天气
    
    :param city: 所在城市
    :return: 天气响应
    """
    try:
        amap_service = get_amap_service()
        response = amap_service.get_weather(
            city=city
        )
        return WeatherResponse(
            success=True,
            message="天气获取成功",
            data=response
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post(
    "/route",
    response_model=RouteResponse,
    summary="规划路线",
    description="根据起点、终点和途经点规划路线"
)
async def plan_route(
    request: RouteRequest = Query(..., description="路线规划请求")
):
    """
    规划路线
    
    :param request: 路线规划请求
    :return: 路线响应
    """
    try:
        amap_service = get_amap_service()
        response =  amap_service.plan_route(
            origin_address=request.origin_address,
            destination_address=request.destination_address,
            origin_city=request.origin_city,
            destination_city=request.destination_city,
            route_type=request.route_type,
            
        )
        return RouteResponse(
            success=True,
            message=f"从{request.origin_address}到{request.destination_address}的{request.route_type}路线规划成功",
            data=response
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get(
    "/health",
    summary="健康检查",
    description="检查地图服务是否正常运行"
)
async def health_check():
    """
    健康检查
    
    :return: 健康检查响应
    """
    try:
        service = get_amap_service()
        return {
            "status": "healthy",
            "service": "map-service",
            "mcp_tools_count": len(service.mcp_tool._available_tools)
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"服务不可用: {str(e)}"
        )