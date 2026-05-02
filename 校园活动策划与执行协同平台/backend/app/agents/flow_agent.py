from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from .base_agent import BaseAgent

class FlowAgent(BaseAgent):
    def __init__(self):
        super().__init__("流程拆解Agent", "flow")

    def get_required_fields(self) -> list:
        return ["activity_id", "plan"]

    async def execute(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not await self.validate_input(input_data):
            raise ValueError("Missing required fields for flow agent")

        activity_id = input_data["activity_id"]
        plan = input_data["plan"]
        context = context or {}

        timeline = await self._break_down_timeline(plan, input_data)
        milestones = self._identify_milestones(timeline)
        dependencies = self._analyze_dependencies(timeline)

        result = {
            "activity_id": activity_id,
            "timeline": timeline,
            "milestones": milestones,
            "dependencies": dependencies,
            "critical_path": self._calculate_critical_path(timeline, dependencies),
            "gantt_data": self._generate_gantt_data(timeline),
            "tokens_used": len(str(timeline)) // 4
        }

        return await self.postprocess_output(result)

    async def _break_down_timeline(self, plan: Dict[str, Any], input_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        timeline = []
        start_time = input_data["start_time"]
        end_time = input_data["end_time"]
        total_days = (end_time - start_time).days

        structure = plan.get("structure", [])
        activity_type = input_data.get("activity_type", "other")

        current_date = start_time - timedelta(days=14)

        for phase in structure:
            phase_name = phase["phase"]
            phase_duration = self._parse_duration(phase["duration"])

            if phase_name == "前期准备":
                tasks = self._break_down_preparation(phase, current_date, activity_type)
            elif phase_name == "宣传推广":
                tasks = self._break_down_promotion(phase, current_date, activity_type)
            elif phase_name == "现场执行" or phase_name == "比赛进行":
                tasks = self._break_down_execution(phase, current_date, activity_type)
            elif phase_name == "后期收尾":
                tasks = self._break_down_closing(phase, current_date, activity_type)
            else:
                tasks = self._break_down_generic(phase, current_date)

            timeline.extend(tasks)
            current_date += timedelta(days=phase_duration)

        return timeline

    def _parse_duration(self, duration_str: str) -> int:
        if "天" in duration_str:
            return int(duration_str.replace("天", "").strip())
        elif "周" in duration_str:
            return int(duration_str.replace("周", "").strip()) * 7
        elif "小时" in duration_str:
            return 0
        return 1

    def _break_down_preparation(self, phase: Dict, start_date: datetime, activity_type: str) -> List[Dict[str, Any]]:
        tasks = []
        base_tasks = [
            {"name": "确定活动主题和形式", "duration_days": 1, "dependencies": []},
            {"name": "编写详细活动方案", "duration_days": 2, "dependencies": ["确定活动主题和形式"]},
            {"name": "申请活动场地", "duration_days": 3, "dependencies": ["编写详细活动方案"]},
            {"name": "筹备活动物资", "duration_days": 5, "dependencies": ["编写详细活动方案"]},
            {"name": "招募活动志愿者", "duration_days": 3, "dependencies": ["编写详细活动方案"]},
            {"name": "邀请嘉宾/评委", "duration_days": 5, "dependencies": ["编写详细活动方案"]},
            {"name": "制定预算并申请经费", "duration_days": 2, "dependencies": ["筹备活动物资"]},
            {"name": "确认最终参与人员名单", "duration_days": 1, "dependencies": ["邀请嘉宾/评委", "招募活动志愿者"]}
        ]

        for i, task in enumerate(base_tasks):
            task_start = start_date + timedelta(days=sum(t["duration_days"] for t in base_tasks[:i]))
            task_end = task_start + timedelta(days=task["duration_days"])

            tasks.append({
                "id": f"prep_{i+1}",
                "name": task["name"],
                "phase": phase["phase"],
                "start_date": task_start.isoformat(),
                "end_date": task_end.isoformat(),
                "duration_days": task["duration_days"],
                "dependencies": task["dependencies"],
                "priority": self._assign_priority(task["name"]),
                "status": "pending"
            })

        return tasks

    def _break_down_promotion(self, phase: Dict, start_date: datetime, activity_type: str) -> List[Dict[str, Any]]:
        tasks = []
        promotion_tasks = [
            {"name": "制作宣传海报和文案", "duration_days": 2, "dependencies": []},
            {"name": "发布活动预告（线上渠道）", "duration_days": 1, "dependencies": ["制作宣传海报和文案"]},
            {"name": "发布活动预告（线下渠道）", "duration_days": 1, "dependencies": ["制作宣传海报和文案"]},
            {"name": "开启报名通道", "duration_days": 1, "dependencies": ["发布活动预告（线上渠道）"]},
            {"name": "推广活动信息（多渠道）", "duration_days": 3, "dependencies": ["开启报名通道"]},
            {"name": "收集和确认报名信息", "duration_days": 2, "dependencies": ["开启报名通道"]},
            {"name": "发送活动提醒（第一次）", "duration_days": 1, "dependencies": ["收集和确认报名信息"]},
            {"name": "发送活动提醒（第二次）", "duration_days": 1, "dependencies": ["发送活动提醒（第一次）"]}
        ]

        current_date = start_date
        for i, task in enumerate(promotion_tasks):
            task_start = current_date + timedelta(days=sum(t["duration_days"] for t in promotion_tasks[:i]))
            task_end = task_start + timedelta(days=task["duration_days"])

            tasks.append({
                "id": f"promo_{i+1}",
                "name": task["name"],
                "phase": phase["phase"],
                "start_date": task_start.isoformat(),
                "end_date": task_end.isoformat(),
                "duration_days": task["duration_days"],
                "dependencies": task["dependencies"],
                "priority": self._assign_priority(task["name"]),
                "status": "pending"
            })

        return tasks

    def _break_down_execution(self, phase: Dict, start_date: datetime, activity_type: str) -> List[Dict[str, Any]]:
        tasks = []
        execution_tasks = [
            {"name": "活动现场布置", "duration_days": 0, "dependencies": []},
            {"name": "设备调试和检查", "duration_days": 0, "dependencies": ["活动现场布置"]},
            {"name": "签到入场", "duration_days": 0, "dependencies": ["设备调试和检查"]},
            {"name": "活动正式开始", "duration_days": 0, "dependencies": ["签到入场"]}
        ]

        if activity_type == "lecture":
            execution_tasks.extend([
                {"name": "嘉宾介绍", "duration_days": 0, "dependencies": ["活动正式开始"]},
                {"name": "主题演讲/分享", "duration_days": 0, "dependencies": ["嘉宾介绍"]},
                {"name": "互动问答环节", "duration_days": 0, "dependencies": ["主题演讲/分享"]},
                {"name": "活动总结和致谢", "duration_days": 0, "dependencies": ["互动问答环节"]}
            ])
        elif activity_type == "competition":
            execution_tasks.extend([
                {"name": "比赛说明和规则介绍", "duration_days": 0, "dependencies": ["活动正式开始"]},
                {"name": "初赛环节", "duration_days": 0, "dependencies": ["比赛说明和规则介绍"]},
                {"name": "评审环节", "duration_days": 0, "dependencies": ["初赛环节"]},
                {"name": "决赛环节（如有）", "duration_days": 0, "dependencies": ["初赛环节"]},
                {"name": "颁奖典礼", "duration_days": 0, "dependencies": ["评审环节", "决赛环节（如有）"]}
            ])
        elif activity_type == "gala":
            execution_tasks.extend([
                {"name": "开场表演", "duration_days": 0, "dependencies": ["活动正式开始"]},
                {"name": "节目表演环节1", "duration_days": 0, "dependencies": ["开场表演"]},
                {"name": "节目表演环节2", "duration_days": 0, "dependencies": ["节目表演环节1"]},
                {"name": "互动游戏环节", "duration_days": 0, "dependencies": ["节目表演环节2"]},
                {"name": "压轴节目", "duration_days": 0, "dependencies": ["互动游戏环节"]},
                {"name": "谢幕和合影", "duration_days": 0, "dependencies": ["压轴节目"]}
            ])

        execution_tasks.extend([
            {"name": "现场收尾和清理", "duration_days": 0, "dependencies": ["活动总结和致谢"] if "活动总结和致谢" in [t["name"] for t in execution_tasks] else ["活动正式开始"]},
            {"name": "物资归还", "duration_days": 0, "dependencies": ["现场收尾和清理"]}
        ])

        current_date = start_date
        for i, task in enumerate(execution_tasks):
            if i == 0:
                task_start = current_date
            else:
                task_start = current_date + timedelta(hours=i * 0.5)

            tasks.append({
                "id": f"exec_{i+1}",
                "name": task["name"],
                "phase": phase["phase"],
                "start_date": task_start.isoformat(),
                "end_date": (task_start + timedelta(hours=0.5)).isoformat(),
                "duration_days": 0,
                "duration_hours": 0.5,
                "dependencies": task["dependencies"],
                "priority": 1,
                "status": "pending"
            })

        return tasks

    def _break_down_closing(self, phase: Dict, start_date: datetime, activity_type: str) -> List[Dict[str, Any]]:
        tasks = []
        closing_tasks = [
            {"name": "整理活动照片和资料", "duration_days": 1, "dependencies": []},
            {"name": "撰写活动总结报告", "duration_days": 2, "dependencies": ["整理活动照片和资料"]},
            {"name": "发布活动回顾推文", "duration_days": 1, "dependencies": ["撰写活动总结报告"]},
            {"name": "归档活动文档", "duration_days": 1, "dependencies": ["撰写活动总结报告"]},
            {"name": "整理财务报销材料", "duration_days": 2, "dependencies": ["归档活动文档"]},
            {"name": "感谢相关人员", "duration_days": 1, "dependencies": ["发布活动回顾推文"]},
            {"name": "收集活动反馈", "duration_days": 3, "dependencies": ["感谢相关人员"]},
            {"name": "编写复盘文档", "duration_days": 2, "dependencies": ["收集活动反馈", "整理财务报销材料"]}
        ]

        current_date = start_date
        for i, task in enumerate(closing_tasks):
            task_start = current_date + timedelta(days=sum(t["duration_days"] for t in closing_tasks[:i]))
            task_end = task_start + timedelta(days=task["duration_days"])

            tasks.append({
                "id": f"close_{i+1}",
                "name": task["name"],
                "phase": phase["phase"],
                "start_date": task_start.isoformat(),
                "end_date": task_end.isoformat(),
                "duration_days": task["duration_days"],
                "dependencies": task["dependencies"],
                "priority": self._assign_priority(task["name"]),
                "status": "pending"
            })

        return tasks

    def _break_down_generic(self, phase: Dict, start_date: datetime) -> List[Dict[str, Any]]:
        return [{
            "id": f"generic_1",
            "name": f"{phase['phase']}任务",
            "phase": phase["phase"],
            "start_date": start_date.isoformat(),
            "end_date": (start_date + timedelta(days=3)).isoformat(),
            "duration_days": 3,
            "dependencies": [],
            "priority": 3,
            "status": "pending"
        }]

    def _assign_priority(self, task_name: str) -> int:
        high_priority_keywords = ["确定", "方案", "场地", "邀请"]
        medium_priority_keywords = ["宣传", "准备", "物资"]
        low_priority_keywords = ["整理", "归档"]

        if any(keyword in task_name for keyword in high_priority_keywords):
            return 1
        elif any(keyword in task_name for keyword in medium_priority_keywords):
            return 2
        elif any(keyword in task_name for keyword in low_priority_keywords):
            return 4
        return 3

    def _identify_milestones(self, timeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        milestones = []

        key_milestones = [
            "确定活动主题和形式",
            "开启报名通道",
            "发送活动提醒（第一次）",
            "活动正式开始",
            "活动总结和致谢",
            "撰写活动总结报告",
            "编写复盘文档"
        ]

        for task in timeline:
            if task["name"] in key_milestones:
                milestones.append({
                    "id": f"milestone_{len(milestones)+1}",
                    "name": task["name"],
                    "date": task["start_date"],
                    "phase": task["phase"],
                    "is_key": True
                })

        return milestones

    def _analyze_dependencies(self, timeline: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        dependencies = {}
        for task in timeline:
            if task.get("dependencies"):
                dependencies[task["id"]] = task["dependencies"]
        return dependencies

    def _calculate_critical_path(self, timeline: List[Dict[str, Any]], dependencies: Dict[str, List[str]]) -> List[str]:
        critical_path = []
        preparation_critical = [
            "确定活动主题和形式",
            "编写详细活动方案",
            "申请活动场地"
        ]
        critical_path.extend([f"prep_{i+1}" for i, name in enumerate(preparation_critical)])
        return critical_path

    def _generate_gantt_data(self, timeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [
            {
                "id": task["id"],
                "name": task["name"],
                "phase": task["phase"],
                "start": task["start_date"],
                "end": task["end_date"],
                "progress": 0,
                "status": task["status"]
            }
            for task in timeline
        ]
