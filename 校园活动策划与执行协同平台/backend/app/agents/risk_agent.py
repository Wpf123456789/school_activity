from typing import Dict, Any, Optional, List
from datetime import datetime
from .base_agent import BaseAgent

class RiskAnalysisAgent(BaseAgent):
    def __init__(self):
        super().__init__("风险分析Agent", "risk")

    def get_required_fields(self) -> list:
        return ["activity_id", "tasks", "timeline"]

    async def execute(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not await self.validate_input(input_data):
            raise ValueError("Missing required fields for risk analysis agent")

        activity_id = input_data["activity_id"]
        tasks = input_data["tasks"]
        timeline = input_data.get("timeline", [])
        context = context or {}

        identified_risks = await self._identify_risks(tasks, timeline, context)
        risk_assessment = self._assess_risks(identified_risks)
        mitigation_plans = self._generate_mitigation_plans(identified_risks)
        early_warnings = self._generate_early_warnings(identified_risks, timeline)

        result = {
            "activity_id": activity_id,
            "identified_risks": identified_risks,
            "risk_assessment": risk_assessment,
            "mitigation_plans": mitigation_plans,
            "early_warnings": early_warnings,
            "risk_summary": self._generate_risk_summary(identified_risks),
            "tokens_used": len(str(identified_risks)) // 4
        }

        return await self.postprocess_output(result)

    async def _identify_risks(
        self,
        tasks: List[Dict[str, Any]],
        timeline: List[Dict[str, Any]],
        context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        risks = []
        activity_type = context.get("activity_type", "other")

        risks.extend(self._check_timing_risks(tasks, timeline))
        risks.extend(self._check_resource_risks(tasks))
        risks.extend(self._check_personnel_risks(tasks))
        risks.extend(self._check_process_risks(tasks, timeline, activity_type))
        risks.extend(self._check_communication_risks(tasks))

        return risks

    def _check_timing_risks(self, tasks: List[Dict[str, Any]], timeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        risks = []

        promo_tasks = [t for t in tasks if "宣传" in t.get("phase", "")]
        if promo_tasks:
            first_promo = min(promo_tasks, key=lambda x: x.get("start_date", ""))
            event_tasks = [t for t in timeline if "执行" in t.get("phase", "") or "正式" in t.get("name", "")]
            if event_tasks:
                first_event = min(event_tasks, key=lambda x: x.get("start_date", ""))
                days_before_event = (datetime.fromisoformat(first_event["start_date"]) -
                                    datetime.fromisoformat(first_promo["start_date"])).days
                if days_before_event < 7:
                    risks.append({
                        "id": f"risk_timing_{len(risks)+1}",
                        "type": "timing",
                        "title": "宣传时间可能过晚",
                        "description": f"首轮宣传距离活动开始仅{days_before_event}天，可能影响参与人数",
                        "severity": "high" if days_before_event < 5 else "medium",
                        "affected_tasks": [first_promo["id"]],
                        "indicator": f"宣传开始时间: {first_promo['start_date']}"
                    })

        registration_tasks = [t for t in tasks if "报名" in t.get("name", "")]
        if registration_tasks:
            reg_deadline = max(registration_tasks, key=lambda x: x.get("end_date", ""))
            event_tasks = [t for t in timeline if "执行" in t.get("phase", "")]
            if event_tasks:
                first_event = min(event_tasks, key=lambda x: x.get("start_date", ""))
                days_before_event = (datetime.fromisoformat(first_event["start_date"]) -
                                    datetime.fromisoformat(reg_deadline["end_date"])).days
                if days_before_event < 3:
                    risks.append({
                        "id": f"risk_timing_{len(risks)+1}",
                        "type": "timing",
                        "title": "报名截止时间过晚",
                        "description": f"报名截止距活动开始仅{days_before_event}天，可能影响场地和物资准备",
                        "severity": "medium",
                        "affected_tasks": [reg_deadline["id"]],
                        "indicator": f"报名截止: {reg_deadline['end_date']}"
                    })

        dependencies = {}
        for task in tasks:
            deps = task.get("dependencies", [])
            if deps:
                for dep in deps:
                    if dep not in dependencies:
                        dependencies[dep] = []
                    dependencies[dep].append(task["id"])

        for dep_task_id, dependent_tasks in dependencies.items():
            dep_task = next((t for t in tasks if t.get("id") == dep_task_id), None)
            if dep_task:
                dep_end = datetime.fromisoformat(dep_task["end_date"])
                for dep_id in dependent_tasks:
                    dependent_task = next((t for t in tasks if t.get("id") == dep_id), None)
                    if dependent_task:
                        dep_start = datetime.fromisoformat(dependent_task["start_date"])
                        if (dep_start - dep_end).total_seconds() < 3600:
                            risks.append({
                                "id": f"risk_timing_{len(risks)+1}",
                                "type": "timing",
                                "title": "任务衔接时间过紧",
                                "description": f"任务'{dep_task['name']}'结束后立即开始'{dependent_task['name']}'，缓冲时间不足",
                                "severity": "high",
                                "affected_tasks": [dep_task_id, dep_id],
                                "indicator": f"缓冲时间不足1小时"
                            })

        return risks

    def _check_resource_risks(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        risks = []
        equipment_dependent = [t for t in tasks if any(kw in t.get("name", "") for kw in ["设备", "投影", "音响", "调试"])]

        if equipment_dependent:
            for task in equipment_dependent:
                if not any(dep in [d for t in tasks for d in t.get("dependencies", [])] for dep in ["活动现场布置", "设备调试"]):
                    risks.append({
                        "id": f"risk_resource_{len(risks)+1}",
                        "type": "resource",
                        "title": "设备准备可能不充分",
                        "description": f"任务'{task['name']}'未明确设备检查依赖，可能导致现场问题",
                        "severity": "medium",
                        "affected_tasks": [task["id"]],
                        "indicator": "缺少设备检查流程"
                    })

        materials_tasks = [t for t in tasks if any(kw in t.get("name", "") for kw in ["物资", "材料", "奖品"])]
        if materials_tasks:
            procurement_tasks = [t for t in tasks if any(kw in t.get("name", "") for kw in ["采购", "筹备"])]
            if not procurement_tasks:
                risks.append({
                    "id": f"risk_resource_{len(risks)+1}",
                    "type": "resource",
                    "title": "物资准备流程不明确",
                    "description": "存在物资相关任务但未明确采购流程",
                    "severity": "medium",
                    "affected_tasks": [t["id"] for t in materials_tasks],
                    "indicator": "缺少采购任务"
                })

        return risks

    def _check_personnel_risks(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        risks = []

        unassigned_tasks = [t for t in tasks if not t.get("assignee")]
        if unassigned_tasks:
            risks.append({
                "id": f"risk_personnel_{len(risks)+1}",
                "type": "personnel",
                "title": "存在未分配任务",
                "description": f"共{len(unassigned_tasks)}项任务未指定负责人，可能影响执行",
                "severity": "high",
                "affected_tasks": [t["id"] for t in unassigned_tasks[:5]],
                "indicator": f"未分配: {[t['name'] for t in unassigned_tasks[:3]]}"
            })

        execution_tasks = [t for t in tasks if "执行" in t.get("phase", "")]
        if execution_tasks:
            assigned_execution = [t for t in execution_tasks if t.get("assignee")]
            if len(assigned_execution) < len(execution_tasks) * 0.5:
                risks.append({
                    "id": f"risk_personnel_{len(risks)+1}",
                    "type": "personnel",
                    "title": "执行阶段人员配置不足",
                    "description": f"执行阶段{len(execution_tasks)}项任务中仅{len(assigned_execution)}项已分配",
                    "severity": "critical",
                    "affected_tasks": [t["id"] for t in execution_tasks if not t.get("assignee")],
                    "indicator": "执行人员不足"
                })

        critical_tasks = [t for t in tasks if t.get("priority", 3) == 1]
        if critical_tasks:
            single_point_tasks = []
            for task in critical_tasks:
                assignee = task.get("assignee")
                if assignee:
                    assignee_task_count = sum(1 for t in tasks if t.get("assignee") == assignee)
                    if assignee_task_count > 5:
                        single_point_tasks.append((task, assignee))

            if single_point_tasks:
                risks.append({
                    "id": f"risk_personnel_{len(risks)+1}",
                    "type": "personnel",
                    "title": "关键任务过于集中",
                    "description": "部分关键任务分配给同一人员，工作负荷过重",
                    "severity": "medium",
                    "affected_tasks": [t[0]["id"] for t in single_point_tasks[:3]],
                    "indicator": f"涉及人员: {set(t[1] for t in single_point_tasks)}"
                })

        return risks

    def _check_process_risks(self, tasks: List[Dict[str, Any]], timeline: List[Dict[str, Any]], activity_type: str) -> List[Dict[str, Any]]:
        risks = []

        sign_in_tasks = [t for t in tasks if "签到" in t.get("name", "")]
        if sign_in_tasks:
            sign_in_task = sign_in_tasks[0]
            expected_scale = 50
            if sign_in_task.get("duration_hours", 1) < 0.5:
                risks.append({
                    "id": f"risk_process_{len(risks)+1}",
                    "type": "process",
                    "title": "签到流程可能拥堵",
                    "description": f"预计参与人数约{expected_scale}人，签到时间窗口较短，容易造成拥堵",
                    "severity": "medium",
                    "affected_tasks": [sign_in_task["id"]],
                    "indicator": f"签到时长: {sign_in_task.get('duration_hours', 0.5)}小时"
                })

        venue_tasks = [t for t in tasks if "场地" in t.get("name", "")]
        if not venue_tasks:
            risks.append({
                "id": f"risk_process_{len(risks)+1}",
                "type": "process",
                "title": "场地申请流程缺失",
                "description": "未找到场地申请相关任务，可能影响活动正常进行",
                "severity": "critical",
                "affected_tasks": [],
                "indicator": "缺少场地任务"
            })

        backup_tasks = [t for t in tasks if any(kw in t.get("name", "") for kw in ["备用", "应急", "备份"])]
        if len(backup_tasks) == 0:
            risks.append({
                "id": f"risk_process_{len(risks)+1}",
                "type": "process",
                "title": "缺少应急预案",
                "description": "任务列表中未发现应急预案相关任务，建议增加备用方案",
                "severity": "medium",
                "affected_tasks": [],
                "indicator": "无应急预案"
            })

        return risks

    def _check_communication_risks(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        risks = []

        reminder_tasks = [t for t in tasks if "提醒" in t.get("name", "")]
        if len(reminder_tasks) < 2:
            risks.append({
                "id": f"risk_communication_{len(risks)+1}",
                "type": "communication",
                "title": "活动提醒次数不足",
                "description": "仅发现1次活动提醒，建议增加多次提醒以提高参与率",
                "severity": "low",
                "affected_tasks": [t["id"] for t in reminder_tasks],
                "indicator": f"提醒次数: {len(reminder_tasks)}"
            })

        return risks

    def _assess_risks(self, risks: List[Dict[str, Any]]) -> Dict[str, Any]:
        severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for risk in risks:
            severity = risk.get("severity", "medium")
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

        overall_rating = "low"
        if severity_counts["critical"] > 0:
            overall_rating = "critical"
        elif severity_counts["high"] > 0:
            overall_rating = "high"
        elif severity_counts["medium"] > 0:
            overall_rating = "medium"

        return {
            "overall_rating": overall_rating,
            "severity_distribution": severity_counts,
            "total_risks": len(risks),
            "requires_attention": severity_counts["critical"] + severity_counts["high"] > 0
        }

    def _generate_mitigation_plans(self, risks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        mitigation_plans = []

        for risk in risks:
            plan = {
                "risk_id": risk["id"],
                "risk_type": risk["type"],
                "prevention": self._get_prevention_strategy(risk),
                "contingency": self._get_contingency_strategy(risk),
                "monitoring": self._get_monitoring_plan(risk)
            }
            mitigation_plans.append(plan)

        return mitigation_plans

    def _get_prevention_strategy(self, risk: Dict[str, Any]) -> str:
        strategies = {
            "timing": "提前规划时间节点，设置缓冲时间，建立时间预警机制",
            "resource": "提前确认资源可用性，建立资源储备，准备替代方案",
            "personnel": "明确责任分工，建立AB角制度，定期沟通协调",
            "process": "制定详细流程，进行预演彩排，建立检查清单",
            "communication": "建立多渠道通知机制，设置重要节点提醒，增加确认环节"
        }
        return strategies.get(risk["type"], "制定相应预防措施")

    def _get_contingency_strategy(self, risk: Dict[str, Any]) -> str:
        strategies = {
            "timing": "启动快速响应流程，压缩非关键任务时间，增加人力资源",
            "resource": "启用备用资源，调整活动规模，延期或改变形式",
            "personnel": "启动备选人员，临时调配人员，简化任务内容",
            "process": "启动应急预案，简化流程，增加现场协调",
            "communication": "启动紧急通知渠道，加强现场引导，增加志愿者"
        }
        return strategies.get(risk["type"], "制定相应应急措施")

    def _get_monitoring_plan(self, risk: Dict[str, Any]) -> str:
        return f"在任务{risk['affected_tasks'][0] if risk['affected_tasks'] else '相关'}设置检查点，定期跟踪风险状态"

    def _generate_early_warnings(self, risks: List[Dict[str, Any]], timeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        warnings = []

        critical_high_risks = [r for r in risks if r["severity"] in ["critical", "high"]]

        for risk in critical_high_risks:
            affected_tasks = risk.get("affected_tasks", [])
            if affected_tasks:
                task = next((t for t in timeline if t.get("id") == affected_tasks[0]), None)
                if task:
                    warnings.append({
                        "id": f"warning_{len(warnings)+1}",
                        "risk_id": risk["id"],
                        "title": risk["title"],
                        "warning_level": risk["severity"],
                        "check_date": task.get("start_date"),
                        "action_required": f"在{self._format_date(task.get('start_date'))}前确认{', '.join(affected_tasks)}任务状态"
                    })

        return warnings

    def _generate_risk_summary(self, risks: List[Dict[str, Any]]) -> str:
        if not risks:
            return "未识别到明显风险点，活动准备工作较为完善。"

        summary_parts = [f"共识别{len(risks)}个潜在风险点"]
        severity_counts = {}
        for risk in risks:
            severity = risk["severity"]
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

        if severity_counts.get("critical", 0) > 0:
            summary_parts.append(f"其中{severity_counts['critical']}个为高危风险")
            summary_parts.append("建议优先处理关键和高风险项")

        risk_types = set(risk["type"] for risk in risks)
        summary_parts.append(f"主要风险类型: {', '.join(risk_types)}")

        return "。".join(summary_parts) + "。"

    def _format_date(self, date_str: str) -> str:
        if not date_str:
            return "T-1天"
        try:
            dt = datetime.fromisoformat(date_str)
            return dt.strftime("%m月%d日%H:%M")
        except:
            return date_str
