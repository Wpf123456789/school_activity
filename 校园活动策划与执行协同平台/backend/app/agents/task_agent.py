from typing import Dict, Any, Optional, List
from datetime import datetime
from .base_agent import BaseAgent

class TaskAssignmentAgent(BaseAgent):
    def __init__(self):
        super().__init__("任务分配Agent", "task")

    def get_required_fields(self) -> list:
        return ["activity_id", "timeline"]

    async def execute(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not await self.validate_input(input_data):
            raise ValueError("Missing required fields for task assignment agent")

        activity_id = input_data["activity_id"]
        timeline = input_data["timeline"]
        context = context or {}

        task_assignments = await self._assign_tasks(timeline, context)
        role_definitions = self._define_roles(activity_id, timeline)
        resource_allocation = self._allocate_resources(timeline, context)
        responsibility_matrix = self._create_responsibility_matrix(task_assignments, role_definitions)

        result = {
            "activity_id": activity_id,
            "task_assignments": task_assignments,
            "role_definitions": role_definitions,
            "resource_allocation": resource_allocation,
            "responsibility_matrix": responsibility_matrix,
            "coordination_notes": self._generate_coordination_notes(task_assignments),
            "tokens_used": len(str(task_assignments)) // 4
        }

        return await self.postprocess_output(result)

    async def _assign_tasks(self, timeline: List[Dict[str, Any]], context: Dict[str, Any]) -> List[Dict[str, Any]]:
        assigned_tasks = []

        team_members = context.get("team_members", self._get_default_team())
        activity_type = context.get("activity_type", "other")

        role_pool = {
            "总策划": ["张三"],
            "执行负责人": ["李四"],
            "宣传负责人": ["王五"],
            "后勤负责人": ["赵六"],
            "现场协调": ["钱七"],
            "志愿者": ["志愿者A", "志愿者B", "志愿者C"]
        }

        for task in timeline:
            assigned_task = task.copy()
            assignee = self._determine_assignee(task, role_pool, activity_type)
            assigned_task["assignee"] = assignee["name"]
            assigned_task["assignee_role"] = assignee["role"]
            assigned_task["work_hours_estimate"] = self._estimate_work_hours(task)
            assigned_task["coordination_points"] = self._identify_coordination_points(task, timeline)

            assigned_tasks.append(assigned_task)

        return assigned_tasks

    def _get_default_team(self) -> List[Dict[str, str]]:
        return [
            {"name": "张三", "role": "总策划", "contact": "13800138001"},
            {"name": "李四", "role": "执行负责人", "contact": "13800138002"},
            {"name": "王五", "role": "宣传负责人", "contact": "13800138003"},
            {"name": "赵六", "role": "后勤负责人", "contact": "13800138004"},
            {"name": "钱七", "role": "现场协调", "contact": "13800138005"},
            {"name": "志愿者A", "role": "志愿者", "contact": "13800138006"},
            {"name": "志愿者B", "role": "志愿者", "contact": "13800138007"},
            {"name": "志愿者C", "role": "志愿者", "contact": "13800138008"}
        ]

    def _determine_assignee(self, task: Dict[str, Any], role_pool: Dict[str, List[str]], activity_type: str) -> Dict[str, str]:
        task_name = task.get("name", "")
        phase = task.get("phase", "")

        if "主题" in task_name or "方案" in task_name:
            return {"name": role_pool["总策划"][0], "role": "总策划"}
        elif "场地" in task_name or "物资" in task_name or "后勤" in task_name:
            return {"name": role_pool["后勤负责人"][0], "role": "后勤负责人"}
        elif "宣传" in task_name or "文案" in task_name or "海报" in task_name:
            return {"name": role_pool["宣传负责人"][0], "role": "宣传负责人"}
        elif "现场" in task_name or "布置" in task_name or "执行" in task_name or "签到" in task_name:
            return {"name": role_pool["现场协调"][0], "role": "现场协调"}
        elif "总结" in task_name or "复盘" in task_name or "归档" in task_name:
            return {"name": role_pool["执行负责人"][0], "role": "执行负责人"}
        elif "志愿者" in task_name or "邀请" in task_name:
            return {"name": role_pool["志愿者"][0], "role": "志愿者"}
        else:
            return {"name": role_pool["执行负责人"][0], "role": "执行负责人"}

    def _estimate_work_hours(self, task: Dict[str, Any]) -> float:
        duration_days = task.get("duration_days", 0)
        if duration_days == 0:
            return 0.5
        return duration_days * 4

    def _identify_coordination_points(self, task: Dict[str, Any], timeline: List[Dict[str, Any]]) -> List[str]:
        coordination = []

        task_id = task.get("id", "")
        dependencies = task.get("dependencies", [])

        if dependencies:
            coordination.append("需等待前置任务完成")
            dep_names = [self._find_task_name_by_id(dep, timeline) for dep in dependencies]
            coordination.append(f"依赖任务: {', '.join([n for n in dep_names if n])}")

        if "宣传" in task.get("phase", "") or "执行" in task.get("phase", ""):
            coordination.append("需与宣传负责人协调")
            coordination.append("注意时间节点把控")

        if "执行" in task.get("phase", ""):
            coordination.append("需提前确认场地和设备状态")
            coordination.append("准备好应急预案")

        return coordination

    def _find_task_name_by_id(self, task_id: str, timeline: List[Dict[str, Any]]) -> str:
        for task in timeline:
            if task.get("id") == task_id:
                return task.get("name", "")
        return ""

    def _define_roles(self, activity_id: int, timeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        roles = [
            {
                "id": "role_1",
                "name": "总策划",
                "responsibilities": [
                    "活动整体方案设计",
                    "关键节点把控",
                    "重要决策审批",
                    "对外协调沟通"
                ],
                "tasks": [t["id"] for t in timeline if "方案" in t.get("name", "") or "主题" in t.get("name", "")],
                "authority": "high"
            },
            {
                "id": "role_2",
                "name": "执行负责人",
                "responsibilities": [
                    "活动执行计划制定",
                    "任务进度跟踪",
                    "问题协调解决",
                    "复盘材料汇总"
                ],
                "tasks": [t["id"] for t in timeline if "总结" in t.get("name", "") or "复盘" in t.get("name", "")],
                "authority": "medium"
            },
            {
                "id": "role_3",
                "name": "宣传负责人",
                "responsibilities": [
                    "宣传物料设计制作",
                    "多渠道推广发布",
                    "报名信息管理",
                    "活动回顾发布"
                ],
                "tasks": [t["id"] for t in timeline if "宣传" in t.get("phase", "")],
                "authority": "medium"
            },
            {
                "id": "role_4",
                "name": "后勤负责人",
                "responsibilities": [
                    "场地申请与管理",
                    "物资采购与管理",
                    "设备协调与维护",
                    "现场布置监督"
                ],
                "tasks": [t["id"] for t in timeline if "场地" in t.get("name", "") or "物资" in t.get("name", "") or "后勤" in t.get("name", "")],
                "authority": "medium"
            },
            {
                "id": "role_5",
                "name": "现场协调",
                "responsibilities": [
                    "现场流程执行",
                    "签到引导管理",
                    "突发情况处理",
                    "现场秩序维护"
                ],
                "tasks": [t["id"] for t in timeline if "现场" in t.get("phase", "") or "签到" in t.get("name", "")],
                "authority": "high"
            },
            {
                "id": "role_6",
                "name": "志愿者",
                "responsibilities": [
                    "服从工作分配",
                    "按时到岗值守",
                    "积极主动协助",
                    "记录现场情况"
                ],
                "tasks": [t["id"] for t in timeline if "志愿" in str(t.get("assignee", ""))],
                "authority": "low"
            }
        ]

        return roles

    def _allocate_resources(self, timeline: List[Dict[str, Any]], context: Dict[str, Any]) -> Dict[str, Any]:
        allocation = {
            "personnel": {},
            "materials": {},
            "equipment": {},
            "budget": {}
        }

        for task in timeline:
            phase = task.get("phase", "")
            if phase not in allocation["personnel"]:
                allocation["personnel"][phase] = []
            if task.get("assignee"):
                if task["assignee"] not in allocation["personnel"][phase]:
                    allocation["personnel"][phase].append(task["assignee"])

        allocation["materials"] = {
            "promotion": ["海报模板", "宣传文案", "报名表", "签到表"],
            "venue": ["横幅", "背景板", "桌椅", "引导牌"],
            "activity": ["矿泉水", "奖品", "证书", "文具"]
        }

        allocation["equipment"] = {
            "audio": ["音响", "麦克风", "调音台"],
            "visual": ["投影仪", "LED屏幕", "电脑"],
            "support": ["相机/摄像机", "打印机", "对讲机"]
        }

        return allocation

    def _create_responsibility_matrix(self, tasks: List[Dict[str, Any]], roles: List[Dict[str, Any]]) -> Dict[str, Any]:
        matrix = {}

        for role in roles:
            role_name = role["name"]
            matrix[role_name] = {
                "responsible": [],
                "accountable": [],
                "consulted": [],
                "informed": []
            }

            for task in tasks:
                if task.get("assignee_role") == role_name:
                    if "协调" in task.get("name", "") or "负责" in task.get("name", ""):
                        matrix[role_name]["accountable"].append(task["id"])
                    else:
                        matrix[role_name]["responsible"].append(task["id"])

        return matrix

    def _generate_coordination_notes(self, tasks: List[Dict[str, Any]]) -> List[str]:
        notes = []

        critical_tasks = [t for t in tasks if t.get("priority", 3) == 1]
        if critical_tasks:
            notes.append(f"关键任务共{len(critical_tasks)}项，需重点跟进")

        execution_tasks = [t for t in tasks if "执行" in t.get("phase", "")]
        if execution_tasks:
            notes.append(f"执行阶段共{len(execution_tasks)}项任务，需要现场协调人员提前到位")

        coordination_points = []
        for task in tasks:
            if task.get("coordination_points"):
                coordination_points.extend(task["coordination_points"])

        if coordination_points:
            unique_points = list(set(coordination_points))
            notes.append(f"重要协调点: {', '.join(unique_points[:3])}")

        return notes
