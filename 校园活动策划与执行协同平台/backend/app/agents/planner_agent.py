from typing import Dict, Any, Optional
from .base_agent import BaseAgent

class PlannerAgent(BaseAgent):
    def __init__(self):
        super().__init__("策划Agent", "planner")

    def get_required_fields(self) -> list:
        return ["activity_type", "start_time", "end_time"]

    async def preprocess_input(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        processed = input_data.copy()
        if "scale" not in processed:
            processed["scale"] = 50
        if "budget" not in processed:
            processed["budget"] = 0
        return processed

    async def execute(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not await self.validate_input(input_data):
            raise ValueError("Missing required fields for planner agent")

        processed_input = await self.preprocess_input(input_data)
        context = context or {}

        plan = await self._generate_plan(processed_input, context)

        result = {
            "plan": plan,
            "activity_type": processed_input["activity_type"],
            "estimated_duration": self._calculate_duration(processed_input),
            "key_phases": self._identify_phases(processed_input["activity_type"]),
            "resource_requirements": self._estimate_resources(processed_input),
            "tokens_used": len(str(plan)) // 4
        }

        return await self.postprocess_output(result)

    async def _generate_plan(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        activity_type = input_data["activity_type"]
        scale = input_data.get("scale", 50)
        budget = input_data.get("budget", 0)

        plan = {
            "theme": input_data.get("title", f"{activity_type}活动"),
            "format": self._determine_format(activity_type),
            "structure": self._create_structure(activity_type, scale),
            "timeline": self._generate_timeline(input_data),
            "resources": self._plan_resources(activity_type, scale, budget),
            "contingency": self._generate_contingency()
        }

        return plan

    def _determine_format(self, activity_type: str) -> str:
        formats = {
            "lecture": "讲座/分享形式",
            "competition": "竞赛/评比形式",
            "meeting": "会议/讨论形式",
            "gala": "演出/联欢形式",
            "exhibition": "展览/展示形式",
            "other": "综合活动形式"
        }
        return formats.get(activity_type, "综合活动形式")

    def _create_structure(self, activity_type: str, scale: int) -> list:
        base_structure = [
            {"phase": "前期准备", "duration": "1-2周", "key_tasks": ["方案设计", "资源筹备", "人员邀请"]},
            {"phase": "宣传推广", "duration": "1周", "key_tasks": ["预热宣传", "报名招募", "信息确认"]},
            {"phase": "现场执行", "duration": "当天", "key_tasks": ["场地布置", "签到入场", "活动进行", "收尾整理"]},
            {"phase": "后期收尾", "duration": "1-3天", "key_tasks": ["总结复盘", "资料归档", "效果评估"]}
        ]

        if activity_type == "competition":
            base_structure.insert(2, {
                "phase": "比赛进行",
                "duration": "当天",
                "key_tasks": ["初赛/复赛", "评审环节", "颁奖典礼"]
            })
        elif activity_type == "lecture":
            base_structure[2]["key_tasks"].extend(["嘉宾介绍", "主题演讲", "互动问答"])

        return base_structure

    def _generate_timeline(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        start_time = input_data["start_time"]
        end_time = input_data["end_time"]

        return {
            "preparation_start": "T-14天",
            "promotion_start": "T-7天",
            "registration_deadline": "T-3天",
            "final_confirmation": "T-1天",
            "event_day": "T",
            "post_event": "T+1至T+3"
        }

    def _plan_resources(self, activity_type: str, scale: int, budget: float) -> Dict[str, Any]:
        resources = {
            "venue": self._estimate_venue_requirements(activity_type, scale),
            "equipment": self._estimate_equipment(activity_type, scale),
            "personnel": self._estimate_personnel(activity_type, scale),
            "materials": self._estimate_materials(activity_type, scale),
            "estimated_cost": budget if budget > 0 else self._estimate_cost(activity_type, scale)
        }
        return resources

    def _estimate_venue_requirements(self, activity_type: str, scale: int) -> Dict[str, Any]:
        venue_types = {
            "lecture": "报告厅/会议室",
            "competition": "多功能厅/比赛场地",
            "meeting": "会议室/教室",
            "gala": "礼堂/活动中心",
            "exhibition": "展厅/走廊"
        }
        return {
            "type": venue_types.get(activity_type, "多功能厅"),
            "capacity": int(scale * 1.2),
            "facilities": ["投影", "音响", "麦克风", "桌椅"]
        }

    def _estimate_equipment(self, activity_type: str, scale: int) -> list:
        equipment = ["投影仪", "音响系统", "麦克风"]
        if activity_type == "competition":
            equipment.extend(["计分系统", "计时器", "评委席"])
        elif activity_type == "gala":
            equipment.extend(["舞台灯光", "LED屏幕", "特效设备"])
        return equipment

    def _estimate_personnel(self, activity_type: str, scale: int) -> Dict[str, int]:
        personnel = {
            " organizers": max(3, int(scale / 20)),
            " volunteers": max(2, int(scale / 30)),
            " technicians": 2,
            " hosts": 1 if activity_type in ["lecture", "competition", "gala"] else 0
        }
        return personnel

    def _estimate_materials(self, activity_type: str, scale: int) -> list:
        materials = ["签到表", "活动流程单", "矿泉水", "签字笔", "投影屏幕"]
        if activity_type == "competition":
            materials.extend(["评分表", "奖状", "奖品", "证书"])
        elif activity_type == "lecture":
            materials.extend(["嘉宾铭牌", "感谢卡", "宣传册"])
        return materials

    def _estimate_cost(self, activity_type: str, scale: int) -> float:
        base_cost_per_person = 20
        activity_multiplier = {
            "lecture": 1.0,
            "competition": 1.5,
            "meeting": 0.8,
            "gala": 2.0,
            "exhibition": 1.2
        }
        multiplier = activity_multiplier.get(activity_type, 1.0)
        return scale * base_cost_per_person * multiplier

    def _generate_contingency(self) -> Dict[str, Any]:
        return {
            "backup_venue": "备用场地联系方案",
            "equipment_backup": "设备故障应急方案",
            "personnel_backup": "人员缺席替代方案",
            "weather_contingency": "天气变化应对方案（室内活动）",
            "emergency_contact": "紧急联络机制"
        }

    def _calculate_duration(self, input_data: Dict[str, Any]) -> str:
        start = input_data["start_time"]
        end = input_data["end_time"]
        duration_hours = (end - start).total_seconds() / 3600
        return f"{duration_hours}小时"

    def _identify_phases(self, activity_type: str) -> list:
        phases = ["策划期", "准备期", "执行期", "收尾期"]
        if activity_type == "competition":
            phases.insert(2, "比赛期")
        return phases
