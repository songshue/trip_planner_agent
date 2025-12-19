from fastapi import APIRouter, HTTPException
from ...models.schemas import (
    TripRequest,
    TripPlanResponse,
    ErrorResponse
)
from ...agents.trip_planner_agent import get_trip_planner_agent

router = APIRouter(prefix="/trip", tags=["旅行规划"])

@router.post(
    "/plan",
    response_model=TripPlanResponse,
    summary="规划旅行路线",
    description="根据用户需求规划旅行路线"
)
async def plan_trip(request: TripRequest):
    """
    规划旅行路线
    
    Args:
        request: 旅行规划请求
        
    Returns:
        旅行规划响应
    """
    try:
        # 获取旅行规划智能体
        trip_agent = get_trip_planner_agent()
        print(request)
        
        # 调用智能体规划路线
        result = trip_agent.plan_trip(request)
        
        return TripPlanResponse(
            success=True,
            message="旅行路线规划成功",
            data=result
        )
    except Exception as e:
        print(f"❌ 旅行路线规划失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"旅行路线规划失败: {str(e)}"
        )

@router.get(
    "/health",
    summary="健康检查",
    description="检查旅行规划服务是否正常"
)
async def health_check():
    """健康检查"""
    try:
        # 检查Agent是否可用
        agent = get_trip_planner_agent()
        
        return {
            "status": "healthy",
            "service": "trip-planner",
            "agent_name": agent.agent.name,
            "tools_count": len(agent.agent.list_tools())
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"服务不可用: {str(e)}"
        )