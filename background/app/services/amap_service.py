from typing import List, Dict, Any, Optional
from hello_agents.tools import MCPTool
from ..config import get_settings
from ..models.schemas import Location, POIInfo, WeatherInfo
import re
import json
# 全局AMAP MCP工具实例
_amap_mcp_tool = None


def get_amap_mcp_tool() -> MCPTool:
    """
    获取AMAP MCP工具实例(单例模式)
    
    Returns:
        MCPTool实例
    """
    global _amap_mcp_tool
    
    if _amap_mcp_tool is None:
        settings = get_settings()
        
        if not settings.amap_api_key:
            raise ValueError("AMAP_API_KEY未配置")
        
        # 初始化AMAP MCP工具
        _amap_mcp_tool = MCPTool(
            name="amap",
            description="高德地图MCP工具，支持POI搜索、路线规划、天气查询等",
            server_command = ["uvx","amap-mcp-server"],
            env = {"AMAP_MAPS_API_KEY": settings.amap_api_key},
            auto_expand=True,
        )
        print(f"✅ 高德 MCP工具初始化成功")
        print(f"   工具数量: {len(_amap_mcp_tool._available_tools)}")
    
    return _amap_mcp_tool

class AmapService:
    """
    高德地图服务类
    """
    def __init__(self):
        """
        初始化高德地图服务
        """
        self.mcp_tool = get_amap_mcp_tool()

    def search_poi(self,keywords:str,city:str,citylimit:bool=True) -> List[POIInfo]:
        """
        搜索POI
        
        Args:
            keyword: 搜索关键词
            city: 城市名称
            citylimit: 是否限制在城市内搜索
            
        Returns:
            符合条件的POI列表
        """
        try:
            result = self.mcp_tool.run({
                "action": "call_tool",
                "tool_name": "maps_text_search",
                "arguments": {
                    "keywords": keywords,
                    "city": city,
                    "citylimit": str(citylimit).lower(),
                    "extensions": "all"
                }        
                }, 
            )
        
            # 解析结果
            raw_text = result
            # TODO: 解析实际的POI数据
            data = self.get_json(raw_text)
            
            pois_base = data.get("pois", [])
            
            pois_full = []
            for item in pois_base[:10]:  # 限制数量避免超限
                detail_str = self.mcp_tool.run({
                    "action": "call_tool",
                    "tool_name": "maps_search_detail",
                    "arguments": {"id": item["id"]}
                })
                try:
                    detail = self.get_json(detail_str)
                    pois_full.append(detail)
                except Exception as e:
                    print(f"获取POI详情失败 {item['id']}: {e}")
                    # 回退到基础信息（无坐标）
                    pois_full.append(item)

            # 第三步：解析完整 POI 列表
            pois: List[POIInfo] = []
            for item in pois_full:
                location_str = item.get("location", "")
                lng, lat = 0.0, 0.0
                if location_str and "," in location_str:
                    try:
                        lng, lat = map(float, location_str.split(","))
                    except:
                        pass

                poi = POIInfo(
                    id=item["id"],
                    name=item["name"],
                    type=item.get("type", ""),
                    address=item.get("address", ""),
                    location=Location(lng=lng, lat=lat),
                    tel=item.get("meal_ordering")
                )
                pois.append(poi)
            print(f"✅ 成功解析 {len(pois)} 个POI")
            return pois


        except Exception as e:
            print(f"❌ POI搜索失败: {str(e)}")
            return []

    def get_weather(self,city:str) -> List[WeatherInfo]:
        """
        获取天气信息
        
        Args:
            city: 城市名称
            
        Returns:
            天气信息列表,如果获取失败则返回空列表
        """
        try:
            result = self.mcp_tool.run({
                "action": "call_tool",
                "tool_name": "maps_weather",
                "arguments": {
                    "city": city
                }
            })
            
            print(f"天气搜索结果: {result}...")  # 打印前200字符
            
            # TODO: 解析实际的天气数据
            # 确保 result 是 dict 且包含 forecasts
            raw_text = result

            data = self.get_json(raw_text)

            # === 继续正常处理 ===
            forecasts = data.get("forecasts", [])
            if not isinstance(forecasts, list):
                raise ValueError("'forecasts' 不是列表")

            weather_list: List[WeatherInfo] = []
            for item in forecasts:
                weather_info = WeatherInfo(
                    date=item.get("date", ""),
                    day_weather=item.get("dayweather", ""),
                    night_weather=item.get("nightweather", ""),
                    day_temp=item.get("daytemp"),
                    night_temp=item.get("nighttemp"),
                    wind_direction=item.get("daywind", ""),
                    wind_power=item.get("daypower", "")
                )
                weather_list.append(weather_info)
            
            return weather_list
            
        except Exception as e:
            print(f"❌ 天气搜索失败: {str(e)}")
            return []
    
    def plan_route(
        self,
        origin_address:str,
        destination_address:str,
        origin_city:Optional[str]=None,
        destination_city:Optional[str]=None,
        route_type:str="walking",
    ) -> Optional[Dict[str,Any]]:
        """
        规划路线
        
        Args:
            origin_address: 出发地地址
            destination_address: 目的地地址
            origin_city: 出发地城市(可选)
            destination_city: 目的地城市(可选)
           route_type: 路线类型 (walking/driving/transit)
            
        Returns:
            路线规划结果,如果失败则返回None
        """
        try:
            too_map = {
                "walking": "maps_direction_walking_by_address",
                "driving": "maps_direction_driving_by_address",
                "transit": "maps_direction_transit_integrated_by_address"
            }
            tool_name = too_map.get(route_type,"maps_direction_walking_by_address")
            if not tool_name:
                raise ValueError(f"不支持的路线类型: {route_type}")
            # 构建参数
            arguments = {
                "origin_address": origin_address,
                "destination_address": destination_address
            }

            # 公共交通需要城市参数
            if route_type == "transit":
                if origin_city:
                    arguments["origin_city"] = origin_city
                if destination_city:
                    arguments["destination_city"] = destination_city
            else:
                # 其他路线类型也可以提供城市参数提高准确性
                if origin_city:
                    arguments["origin_city"] = origin_city
                if destination_city:
                    arguments["destination_city"] = destination_city
            
            # 调用MCP工具
            result = self.mcp_tool.run({
                "action": "call_tool",
                "tool_name": tool_name,
                "arguments": arguments
            })
            
            
            # TODO: 解析实际的路线数据
            raw = self.get_json(result)

            # 提取第一条路径
            paths = raw.get("route", {}).get("paths", [])[0].get("steps", [])
            if not paths:
                raise ValueError("未找到可行路线")
            route_data_list = []
            for path in paths:
                distance = path.get("distance", 0)
                duration = int(path.get("duration", 0))
                description = path.get("instruction", "")
                route_data = {
                    "distance":distance,
                    "duration":duration,
                    "route_type":route_type,
                    "description":description
                }
                route_data_list.append(route_data)
            
            return route_data_list
            
        except Exception as e:
            print(f"❌ 路线规划失败: {str(e)}")
            return None
    
    def geocode(self,address:str,city:Optional[str]=None) -> Optional[Location]:
        """
        地址编码
        
        Args:
            address: 地址字符串
            city: 城市名称
            
        Returns:
            包含经纬度等信息的字典,如果失败则返回None
        """
        try:
            # 构建参数
            arguments = {
                "address": address
            }
            arguments = {"address": address}
            if city:
                arguments["city"] = city
            result = self.mcp_tool.run({
                "action": "call_tool",
                "tool_name": "maps_geo",
                "arguments": arguments
            })
            
            print(f"地址编码结果: {result[:200]}...")  # 打印前200字符
            
            # TODO: 解析实际的编码数据
            return None
            
        except Exception as e:
            print(f"❌ 地址编码失败: {str(e)}")
            return None

    def get_poi_detail(self,poi_id:str) -> Dict[str,Any]:
        """
        获取POI详情
        
        Args:
            poi_id: POI ID
            
        Returns:
            POI详情字典,如果失败则返回None
        """
        try:
            result = self.mcp_tool.run({
                "action": "call_tool",
                "tool_name": "maps_search_detail",
                "arguments": {
                    "id": poi_id
                }
            })
            
            print(f"POI详情结果: {result[:200]}...")  # 打印前200字符
            
            # 解析结果并提取图片
            import json
            import re

            # 尝试从结果中提取JSON
            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return data

            return {"raw": result}
            
        except Exception as e:
            print(f"❌ POI详情获取失败: {str(e)}")
            return None

    def get_json(self,raw_text:str) -> Dict[str,Any]:
        """
        从文本中提取JSON对象
        
        Args:
            text: 包含JSON的文本
            
        Returns:
            解析后的JSON字典,如果失败则返回None
        """
        import json
        import re
        print(f"原始文本: {raw_text}...")  # 打印前200字符
        if isinstance(raw_text, dict):
                data = raw_text
        elif isinstance(raw_text, str):
            # 使用正则提取最外层的 {...} 或 [...]（这里我们需要 {...}）
            match = re.search(r'\{.*\}', raw_text, re.DOTALL)
            if not match:
                raise ValueError("无法从返回结果中提取JSON对象")
            
            json_str = match.group()
            try:
                print(f"原始JSON字符串: {json_str}...")  # 打印前200字符
                data = json.loads(json_str)
                return data
            except json.JSONDecodeError as e:
                raise ValueError(f"JSON解析失败: {e}")
        else:
            raise ValueError(f"不支持的返回类型: {type(raw_text)}")

_amap_service = None

def get_amap_service() -> AmapService:
    """获取高德地图服务单例"""
    global _amap_service
    if _amap_service is None:
        _amap_service = AmapService()
        
    return _amap_service
