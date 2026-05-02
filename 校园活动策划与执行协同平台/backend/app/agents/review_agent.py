from typing import Dict, Any, Optional, List
from datetime import datetime
from .base_agent import BaseAgent

class ReviewAgent(BaseAgent):
    def __init__(self):
        super().__init__("复盘Agent", "review")

    def get_required_fields(self) -> list:
        return ["activity_id", "execution_records"]

    async def execute(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not await self.validate_input(input_data):
            raise ValueError("Missing required fields for review agent")

        activity_id = input_data["activity_id"]
        execution_records = input_data["execution_records"]
        context = context or {}

        review_report = await self._generate_review_report(execution_records, context)
        experience_extraction = self._extract_experiences(execution_records, review_report)
        template_generation = self._generate_templates(review_report, context)
        recommendations = self._generate_recommendations(review_report)

        result = {
            "activity_id": activity_id,
            "review_report": review_report,
            "experience_extraction": experience_extraction,
            "template_generation": template_generation,
            "recommendations": recommendations,
            "knowledge_update": self._prepare_knowledge_update(experience_extraction),
            "tokens_used": len(str(review_report)) // 4
        }

        return await self.postprocess_output(result)

    async def _generate_review_report(self, execution_records: List[Dict[str, Any]], context: Dict[str, Any]) -> Dict[str, Any]:
        activity_type = context.get("activity_type", "other")
        activity_title = context.get("title", "校园活动")

        report = {
            "basic_info": {
                "activity_id": context.get("activity_id"),
                "title": activity_title,
                "type": activity_type,
                "actual_start": context.get("actual_start"),
                "actual_end": context.get("actual_end"),
                "actual_scale": context.get("actual_scale", 0),
                "review_date": datetime.utcnow().isoformat()
            },
            "execution_summary": self._summarize_execution(execution_records),
            "successes": self._identify_successes(execution_records),
            "areas_for_improvement": self._identify_improvements(execution_records),
            "metrics": self._calculate_metrics(execution_records, context),
            "participant_feedback": self._analyze_feedback(execution_records)
        }

        return report

    def _summarize_execution(self, execution_records: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not execution_records:
            return {
                "overall_status": "unknown",
                "summary": "缺乏执行记录，无法进行全面评估",
                "task_completion_rate": 0,
                "key_events": []
            }

        completed_tasks = sum(1 for r in execution_records if r.get("status") == "completed")
        total_tasks = len(execution_records)

        summary = {
            "overall_status": "success" if completed_tasks / total_tasks > 0.8 else "partial_success",
            "summary": f"活动执行{'顺利完成' if completed_tasks / total_tasks > 0.8 else '基本完成'}，完成率{completed_tasks/total_tasks*100:.1f}%",
            "task_completion_rate": completed_tasks / total_tasks if total_tasks > 0 else 0,
            "completed_tasks": completed_tasks,
            "total_tasks": total_tasks,
            "key_events": self._extract_key_events(execution_records)
        }

        return summary

    def _identify_successes(self, execution_records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        successes = []

        completed_on_time = [r for r in execution_records if r.get("status") == "completed" and r.get("on_time", False)]
        if completed_on_time:
            successes.append({
                "area": "时间管理",
                "description": f"{len(completed_on_time)}项任务按时完成，展现了良好的时间把控能力",
                "examples": [r.get("task_name", "") for r in completed_on_time[:3]]
            })

        high_quality_tasks = [r for r in execution_records if r.get("quality_rating", 0) >= 4]
        if high_quality_tasks:
            successes.append({
                "area": "工作质量",
                "description": f"{len(high_quality_tasks)}项任务获得高质量评价",
                "examples": [r.get("task_name", "") for r in high_quality_tasks[:3]]
            })

        positive_feedback = [r for r in execution_records if r.get("feedback_score", 0) >= 4]
        if positive_feedback:
            successes.append({
                "area": "参与者反馈",
                "description": "获得参与者普遍好评",
                "examples": [str(r.get("feedback", ""))[:50] for r in positive_feedback[:2]]
            })

        teamwork_highlights = [r for r in execution_records if r.get("teamwork_rating", 0) >= 4]
        if teamwork_highlights:
            successes.append({
                "area": "团队协作",
                "description": "团队成员配合默契，协作效率高",
                "examples": ["团队成员相互支持", "信息传递及时", "问题响应迅速"]
            })

        return successes

    def _identify_improvements(self, execution_records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        improvements = []

        delayed_tasks = [r for r in execution_records if not r.get("on_time", True) and r.get("status") == "completed"]
        if delayed_tasks:
            improvements.append({
                "area": "时间管理",
                "issue": "部分任务存在延迟",
                "root_cause": "任务依赖关系处理不当或预留时间不足",
                "suggestion": "优化任务时间评估，增加缓冲时间，明确任务依赖",
                "examples": [r.get("task_name", "") for r in delayed_tasks[:3]]
            })

        low_quality_tasks = [r for r in execution_records if 0 < r.get("quality_rating", 5) < 3]
        if low_quality_tasks:
            improvements.append({
                "area": "质量控制",
                "issue": "部分任务质量有待提升",
                "root_cause": "检查机制不完善或资源分配不足",
                "suggestion": "建立质量检查清单，增加资源投入",
                "examples": [r.get("task_name", "") for r in low_quality_tasks[:3]]
            })

        communication_issues = [r for r in execution_records if r.get("communication_issues", False)]
        if communication_issues:
            improvements.append({
                "area": "沟通协调",
                "issue": "沟通环节存在不畅",
                "root_cause": "信息传递渠道不明确或反馈机制缺失",
                "suggestion": "建立定期沟通机制，明确信息负责人",
                "examples": ["部分成员信息滞后", "任务变更通知不及时"]
            })

        resource_issues = [r for r in execution_records if r.get("resource_issues", False)]
        if resource_issues:
            improvements.append({
                "area": "资源配置",
                "issue": "资源配置存在不足",
                "root_cause": "预估不准确或临时调整较多",
                "suggestion": "加强资源预估准确性，建立资源储备机制",
                "examples": ["设备临时调配", "物资补充采购"]
            })

        return improvements

    def _calculate_metrics(self, execution_records: List[Dict[str, Any]], context: Dict[str, Any]) -> Dict[str, Any]:
        expected_scale = context.get("scale", 50)
        actual_scale = context.get("actual_scale", expected_scale)

        planned_budget = context.get("budget", 0)
        actual_budget = context.get("actual_budget", planned_budget)

        metrics = {
            "participation_rate": actual_scale / expected_scale if expected_scale > 0 else 1.0,
            "budget_utilization": actual_budget / planned_budget if planned_budget > 0 else 1.0,
            "task_completion": len([r for r in execution_records if r.get("status") == "completed"]) / len(execution_records) if execution_records else 0,
            "on_time_rate": len([r for r in execution_records if r.get("on_time", True)]) / len(execution_records) if execution_records else 0,
            "satisfaction_score": sum(r.get("feedback_score", 0) for r in execution_records) / len(execution_records) if execution_records else 0,
            "teamwork_score": sum(r.get("teamwork_rating", 0) for r in execution_records) / len(execution_records) if execution_records else 0
        }

        metrics["overall_score"] = (
            metrics["participation_rate"] * 0.2 +
            metrics["task_completion"] * 0.3 +
            metrics["on_time_rate"] * 0.2 +
            metrics["satisfaction_score"] / 5 * 0.3
        ) * 100

        return metrics

    def _analyze_feedback(self, execution_records: List[Dict[str, Any]]) -> Dict[str, Any]:
        all_feedback = []
        for record in execution_records:
            if record.get("feedback"):
                all_feedback.append(record["feedback"])

        positive_count = len([f for f in all_feedback if any(word in str(f).lower() for word in ["好", "棒", "赞", "不错", "精彩"])])
        negative_count = len([f for f in all_feedback if any(word in str(f).lower() for word in ["问题", "不足", "改进", "失望"])])

        return {
            "total_feedbacks": len(all_feedback),
            "positive_count": positive_count,
            "negative_count": negative_count,
            "positive_rate": positive_count / len(all_feedback) if all_feedback else 0,
            "common_praises": self._extract_common_themes(all_feedback, positive=True),
            "common_complaints": self._extract_common_themes(all_feedback, positive=False),
            "sample_feedbacks": all_feedback[:5]
        }

    def _extract_common_themes(self, feedbacks: List[str], positive: bool = True) -> List[str]:
        themes = []
        if positive:
            keywords = ["好", "棒", "赞", "不错", "精彩", "喜欢", "满意"]
        else:
            keywords = ["问题", "不足", "改进", "失望", "遗憾"]

        for feedback in feedbacks:
            for keyword in keywords:
                if keyword in str(feedback):
                    if positive:
                        if keyword in ["好", "棒", "赞"]:
                            themes.append("活动整体体验好")
                        elif keyword in ["不错", "满意"]:
                            themes.append("活动组织满意")
                        elif keyword == "精彩":
                            themes.append("活动内容精彩")
                    else:
                        if keyword in ["问题", "不足"]:
                            themes.append("存在问题和不足")
                        elif keyword in ["改进", "遗憾"]:
                            themes.append("有改进空间")
                    break

        return list(set(themes))[:5]

    def _extract_key_events(self, execution_records: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        key_events = []

        milestones = [r for r in execution_records if r.get("is_milestone", False)]
        for milestone in milestones[:5]:
            key_events.append({
                "event": milestone.get("task_name", "关键节点"),
                "status": milestone.get("status", "unknown"),
                "timestamp": milestone.get("completed_at", "unknown")
            })

        return key_events

    def _extract_experiences(self, execution_records: List[Dict[str, Any]], review_report: Dict[str, Any]) -> List[Dict[str, Any]]:
        experiences = []

        for success in review_report.get("successes", []):
            experiences.append({
                "category": "成功经验",
                "area": success["area"],
                "experience": success["description"],
                "applicability": "高",
                "priority": "high"
            })

        for improvement in review_report.get("areas_for_improvement", []):
            experiences.append({
                "category": "改进教训",
                "area": improvement["area"],
                "experience": f"问题：{improvement['issue']}，建议：{improvement['suggestion']}",
                "applicability": "高",
                "priority": "medium"
            })

        return experiences

    def _generate_templates(self, review_report: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        activity_type = context.get("activity_type", "other")

        templates = {
            "meeting_minutes": self._generate_meeting_template(),
            "task_checklist": self._generate_checklist_template(activity_type),
            "feedback_form": self._generate_feedback_template(),
            "risk_assessment": self._generate_risk_template()
        }

        return templates

    def _generate_meeting_template(self) -> str:
        return """【活动复盘会议纪要模板】

会议基本信息
- 会议时间：[填写]
- 参会人员：[填写]
- 会议主题：{title} 复盘会议

一、活动概况
1. 活动名称：[填写]
2. 活动时间：[填写]
3. 参与人数：[填写]
4. 活动地点：[填写]

二、成功经验
1. [填写]
2. [填写]
3. [填写]

三、存在问题
1. [填写]
2. [填写]
3. [填写]

四、改进建议
1. [填写]
2. [填写]
3. [填写]

五、下一步行动
负责人 | 任务 | 截止日期
--------|-----|----------
[填写] | [填写] | [填写]

会议主持人：[填写]
记录人：[填写]
""")

    def _generate_checklist_template(self, activity_type: str) -> str:
        return f"""【{{title}} 任务检查清单模板】

活动基本信息
□ 活动名称：{activity_type}
□ 活动类型：
□ 活动时间：
□ 活动地点：
□ 参与人数：

前期准备阶段
□ 确定活动主题和形式
□ 编写详细活动方案
□ 申请活动场地
□ 筹备活动物资
□ 招募活动志愿者
□ 邀请嘉宾/评委（如适用）
□ 制定预算并申请经费
□ 确认最终参与人员名单

宣传推广阶段
□ 制作宣传海报和文案
□ 发布活动预告（线上渠道）
□ 开启报名通道
□ 推广活动信息（多渠道）
□ 收集和确认报名信息
□ 发送活动提醒

现场执行阶段
□ 活动现场布置
□ 设备调试和检查
□ 签到入场
□ 活动正式开始
□ [具体执行任务...]
□ 现场收尾和清理
□ 物资归还

后期收尾阶段
□ 整理活动照片和资料
□ 撰写活动总结报告
□ 发布活动回顾
□ 归档活动文档
□ 整理财务报销材料
□ 感谢相关人员
□ 收集活动反馈
□ 编写复盘文档

签发：________________
日期：________________
""")

    def _generate_feedback_template(self) -> str:
        return """【活动参与者反馈表模板】

亲爱的同学：

感谢您参加本次活动！请您抽出几分钟时间完成以下反馈，您的意见对我们非常重要。

一、基本信息
姓名（选填）：_______________
参与角色：□ 观众 □ 参与者 □ 志愿者 □ 工作人员 □ 嘉宾

二、活动评价（1-5分，5分为最高分）
1. 活动整体满意度：□ 1 □ 2 □ 3 □ 4 □ 5
2. 活动内容质量：□ 1 □ 2 □ 3 □ 4 □ 5
3. 组织安排合理性：□ 1 □ 2 □ 3 □ 4 □ 5
4. 现场执行效果：□ 1 □ 2 □ 3 □ 4 □ 5
5. 工作人员服务态度：□ 1 □ 2 □ 3 □ 4 □ 5

三、开放性问题
1. 您认为本次活动最值得肯定的地方是？
   _______________________________________

2. 您认为本次活动需要改进的地方是？
   _______________________________________

3. 您对下次类似活动有什么建议？
   _______________________________________

4. 您愿意推荐同学参加类似活动吗？
   □ 非常愿意 □ 愿意 □ 一般 □ 不愿意

感谢您的参与！
"""

    def _generate_risk_template(self) -> str:
        return """【活动风险评估表模板】

活动名称：_______________________
评估时间：_______________________
评估人员：_______________________

一、时间风险
风险点 | 影响程度 | 发生概率 | 应对措施
-------|---------|---------|--------
□ 任务延迟 | □高 □中 □低 | □高 □中 □低 | ___________
□ 时间冲突 | □高 □中 □低 | □高 □中 □低 | ___________
□ 进度延误 | □高 □中 □低 | □高 □中 □低 | ___________

二、资源风险
风险点 | 影响程度 | 发生概率 | 应对措施
-------|---------|---------|--------
□ 场地问题 | □高 □中 □低 | □高 □中 □低 | ___________
□ 设备故障 | □高 □中 □低 | □高 □中 □低 | ___________
□ 物资不足 | □高 □中 □低 | □高 □中 □低 | ___________

三、人员风险
风险点 | 影响程度 | 发生概率 | 应对措施
-------|---------|---------|--------
□ 人员缺席 | □高 □中 □低 | □高 □中 □低 | ___________
□ 沟通不畅 | □高 □中 □低 | □高 □中 □低 | ___________
□ 分工不清 | □高 □中 □低 | □高 □中 □低 | ___________

四、突发情况预案
□ 恶劣天气预案：_______________________
□ 设备故障预案：_______________________
□ 人员受伤预案：_______________________
□ 秩序混乱预案：_______________________
□ 其他突发预案：_______________________

签字：_______________________
"""

    def _generate_recommendations(self, review_report: Dict[str, Any]) -> List[str]:
        recommendations = []

        metrics = review_report.get("metrics", {})
        if metrics.get("on_time_rate", 1.0) < 0.8:
            recommendations.append("建议优化任务时间评估方法，增加缓冲时间设置")

        if metrics.get("satisfaction_score", 5) < 4.0:
            recommendations.append("建议加强活动内容策划，提升参与者体验")

        if review_report.get("areas_for_improvement"):
            recommendations.append("建议将改进项纳入下次活动策划的检查清单")

        if metrics.get("budget_utilization", 1.0) > 1.0:
            recommendations.append("建议加强预算管理，建立费用预警机制")

        if len(review_report.get("successes", [])) > 0:
            recommendations.append("建议将成功经验形成标准化流程，便于传承")

        return recommendations

    def _prepare_knowledge_update(self, experiences: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "experiences_to_save": experiences,
            "templates_to_save": [],
            "improvements_to_implement": [
                exp["experience"] for exp in experiences
                if exp.get("category") == "改进教训"
            ],
            "successes_to_replicate": [
                exp["experience"] for exp in experiences
                if exp.get("category") == "成功经验"
            ]
        }
