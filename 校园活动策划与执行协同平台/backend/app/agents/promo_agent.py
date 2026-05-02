from typing import Dict, Any, Optional, List
from datetime import datetime
from .base_agent import BaseAgent

class PromotionalAgent(BaseAgent):
    def __init__(self):
        super().__init__("宣传文案Agent", "promo")

    def get_required_fields(self) -> list:
        return ["activity_id", "activity_info"]

    async def execute(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not await self.validate_input(input_data):
            raise ValueError("Missing required fields for promotional agent")

        activity_id = input_data["activity_id"]
        activity_info = input_data["activity_info"]
        context = context or {}

        promotional_materials = await self._generate_materials(activity_info)
        channel_adaptations = self._adapt_for_channels(promotional_materials, activity_info)
        posting_schedule = self._create_posting_schedule(activity_info)

        result = {
            "activity_id": activity_id,
            "promotional_materials": promotional_materials,
            "channel_adaptations": channel_adaptations,
            "posting_schedule": posting_schedule,
            "tips": self._generate_tips(activity_info),
            "tokens_used": len(str(promotional_materials)) // 4
        }

        return await self.postprocess_output(result)

    async def _generate_materials(self, activity_info: Dict[str, Any]) -> Dict[str, Any]:
        activity_type = activity_info.get("type", "other")
        title = activity_info.get("title", "校园活动")
        description = activity_info.get("description", "")
        scale = activity_info.get("scale", 50)
        location = activity_info.get("location", "待定")
        start_time = activity_info.get("start_time")
        budget = activity_info.get("budget", 0)

        materials = {
            "announcement": self._generate_announcement(activity_type, title, description, scale, location, start_time, budget),
            "registration_notice": self._generate_registration_notice(title, start_time, location),
            "reminder": self._generate_reminder(activity_type, title, start_time, location),
            "social_media": self._generate_social_media_posts(activity_type, title, description, start_time),
            "poster_text": self._generate_poster_text(activity_type, title, description, start_time, location, scale),
            "email_template": self._generate_email_template(title, description, start_time, location, scale)
        }

        return materials

    def _generate_announcement(
        self,
        activity_type: str,
        title: str,
        description: str,
        scale: int,
        location: str,
        start_time: Any,
        budget: float
    ) -> Dict[str, str]:
        activity_type_text = {
            "lecture": "讲座",
            "competition": "比赛",
            "meeting": "活动",
            "gala": "晚会",
            "exhibition": "展览",
            "other": "活动"
        }

        type_text = activity_type_text.get(activity_type, "活动")

        formatted_time = self._format_datetime(start_time)

        return {
            "title": f"【{type_text}预告】{title}",
            "content": f"""🎉 {type_text}预告 | {title}

📅 时间: {formatted_time}
📍 地点: {location}
👥 规模: 约{scale}人

{'活动简介' if description else '精彩活动不容错过！'}

{description or '一场精彩的校园活动即将拉开帷幕，我们期待您的参与！'}

💡 报名方式: [具体报名方式]
⏰ 报名截止: {self._calculate_deadline(start_time)}

✨ 主办方: [组织名称]
📞 咨询方式: [联系方式]

#校园活动 #{type_text} #{title.replace(' ', '')}""",
            "type": "announcement",
            "platform": "通用"
        }

    def _generate_registration_notice(self, title: str, start_time: Any, location: str) -> Dict[str, str]:
        formatted_time = self._format_datetime(start_time)

        return {
            "title": f"报名开启 | {title}",
            "content": f"""📢 报名通知

亲爱的同学们：

{title} 现已开放报名！

🕐 活动时间: {formatted_time}
📍 活动地点: {location}

报名方式：
1. 点击链接报名：[报名链接]
2. 扫描二维码报名：[二维码图片]

报名截止时间: {self._calculate_deadline(start_time)}

注意事项：
• 请如实填写报名信息
• 报名后请按时参加
• 如有疑问请联系：[联系方式]

期待您的参与！""",
            "type": "registration",
            "platform": "通知"
        }

    def _generate_reminder(self, activity_type: str, title: str, start_time: Any, location: str) -> Dict[str, str]:
        formatted_time = self._format_datetime(start_time)

        return {
            "title": f"活动提醒 | {title}明天开始！",
            "content": f"""⏰ 活动提醒

明天就是 {title} 啦！

🕐 时间: {formatted_time}
📍 地点: {location}

📋 注意事项：
• 请提前10分钟到达现场
• 记得带上你的学生证
• 签到后领取活动资料

💡 小贴士：
• 提前了解活动流程
• 准备好你的问题
• 带上愉快的心情！

有任何问题随时联系我们~

不见不散！🌟""",
            "type": "reminder",
            "platform": "提醒"
        }

    def _generate_social_media_posts(self, activity_type: str, title: str, description: str, start_time: Any) -> List[Dict[str, str]]:
        posts = []

        posts.append({
            "platform": "微信朋友圈",
            "content": f"""🎓 {title}

{description[:50]}... if description else '精彩即将上演！'

⏰ {self._format_datetime(start_time)}
📍 [地点]

👇 点击报名↓""",
            "format": "图文"
        })

        posts.append({
            "platform": "QQ空间",
            "content": f"""{title}来啦！🎉

{description[:80]} if description else '超精彩的活动等你来！'}

💫 活动时间：{self._format_datetime(start_time)}
💫 活动地点：[具体地点]
💫 名额有限，先到先得！

感兴趣的小伙伴们快来报名吧~

#校园活动 #学生组织 #大学生活""",
            "format": "说说"
        })

        posts.append({
            "platform": "微博",
            "content": f"""📢 #校园活动# {title}

{description[:100]} if description else '一场不容错过的校园盛宴！'}

⏰ {self._format_datetime(start_time)}
📍 [地点]
👥 报名从速！

@学校团委 @学生社团联合会

#大学生活 #校园生活 #学生活动""",
            "format": "微博"
        })

        posts.append({
            "platform": "抖音/短视频",
            "content": f"""📱 短视频文案：

"错过等一年！{title}

超好玩的校园活动，{description[:30]}... if description else '应有尽有！'}

快来和我们一起嗨！

⏰ {self._format_datetime(start_time)}
📍 [地点]

#校园活动 #大学生 #学校""",
            "format": "短视频"
        })

        return posts

    def _generate_poster_text(self, activity_type: str, title: str, description: str, start_time: Any, location: str, scale: int) -> Dict[str, str]:
        formatted_time = self._format_datetime(start_time)

        return {
            "main_title": title,
            "subtitle": self._get_subtitle(activity_type),
            "time": formatted_time,
            "location": location,
            "scale": f"规模 {scale}人",
            "highlights": self._get_highlights(activity_type),
            "registration": "立即报名",
            "qr_code_text": "扫码报名",
            "organizer": "主办：[组织名称]",
            "contact": "咨询：[联系方式]"
        }

    def _generate_email_template(self, title: str, description: str, start_time: Any, location: str, scale: int) -> Dict[str, str]:
        formatted_time = self._format_datetime(start_time)

        return {
            "subject": f"活动邀请 | {title}",
            "body": f"""Dear 各位同学：

您好！

诚挚邀请您参加 {title}！

【活动详情】
📅 时间: {formatted_time}
📍 地点: {location}
👥 规模: 约{scale}人

【活动简介】
{description or '精彩活动，期待您的参与！'}

【报名方式】
请回复本邮件或点击以下链接报名：[报名链接]

【截止日期】
请于 {self._calculate_deadline(start_time)} 前完成报名。

如有任何问题，请联系：[联系方式]

期待与您相见！

Best regards,
[组织名称]
[联系方式]""",
            "signature": """[组织名称]
[联系人]
[联系方式]
[组织地址]"""
        }

    def _adapt_for_channels(self, materials: Dict[str, Any], activity_info: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        adaptations = {
            "wechat": {
                "title": activity_info.get("title", "校园活动"),
                "style": "正式、简洁",
                "length": "150-300字",
                "format": "图文消息",
                "key_points": ["突出活动亮点", "明确时间地点", "提供报名方式"]
            },
            "qq": {
                "title": activity_info.get("title", "校园活动"),
                "style": "活泼、亲切",
                "length": "100-200字",
                "format": "说说/群公告",
                "key_points": ["强调参与感", "使用emoji", "简短有力"]
            },
            "email": {
                "title": activity_info.get("title", "校园活动"),
                "style": "正式、详细",
                "length": "300-500字",
                "format": "正式邮件",
                "key_points": ["完整活动信息", "明确报名流程", "专业措辞"]
            },
            "poster": {
                "title": activity_info.get("title", "校园活动"),
                "style": "醒目、简洁",
                "length": "标题+关键信息",
                "format": "海报文案",
                "key_points": ["活动名称醒目", "时间地点突出", "报名方式明确"]
            }
        }

        return adaptations

    def _create_posting_schedule(self, activity_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        start_time = activity_info.get("start_time")
        if not start_time:
            start_time = datetime.now()

        schedule = [
            {
                "phase": "预热期",
                "timing": self._days_before(start_time, 14),
                "content": "活动预告发布",
                "channels": ["微信", "QQ", "微博"],
                "format": "预告图文",
                "key_message": "活动预告，引起关注"
            },
            {
                "phase": "报名期",
                "timing": self._days_before(start_time, 7),
                "content": "正式开启报名",
                "channels": ["微信", "QQ", "邮件", "线下"],
                "format": "详细通知",
                "key_message": "报名通道开放，吸引报名"
            },
            {
                "phase": "提醒期",
                "timing": self._days_before(start_time, 3),
                "content": "第一次活动提醒",
                "channels": ["微信", "QQ", "邮件"],
                "format": "提醒文案",
                "key_message": "提醒报名，确认参与"
            },
            {
                "phase": "确认期",
                "timing": self._days_before(start_time, 1),
                "content": "活动前一天最终确认",
                "channels": ["微信", "短信"],
                "format": "确认提醒",
                "key_message": "最终确认，准备参加"
            },
            {
                "phase": "回顾期",
                "timing": self._days_after(start_time, 1),
                "content": "活动回顾发布",
                "channels": ["微信", "微博", "QQ"],
                "format": "回顾图文",
                "key_message": "总结活动，扩大影响"
            }
        ]

        return schedule

    def _generate_tips(self, activity_info: Dict[str, Any]) -> List[str]:
        tips = [
            "提前准备好宣传素材，包括海报、封面图等视觉元素",
            "多平台同步发布，扩大传播范围",
            "设置报名表单时注意字段精简，避免用户流失",
            "活动前3天开始密集提醒，提高到场率",
            "活动期间可进行实时图文直播，增加参与感",
            "活动结束后及时发布回顾，总结经验教训"
        ]

        if activity_info.get("scale", 0) > 100:
            tips.append("大规模活动建议提前1-2周开始预热宣传")

        if activity_info.get("type") == "competition":
            tips.append("比赛类活动可设置投票环节，增加互动性")

        return tips

    def _get_subtitle(self, activity_type: str) -> str:
        subtitles = {
            "lecture": "知识分享 · 精彩开讲",
            "competition": "巅峰对决 · 等你来战",
            "meeting": "凝聚力量 · 共创未来",
            "gala": "视听盛宴 · 精彩纷呈",
            "exhibition": "创意展示 · 多元呈现",
            "other": "精彩活动 · 不容错过"
        }
        return subtitles.get(activity_type, "精彩活动 · 不容错过")

    def _get_highlights(self, activity_type: str) -> List[str]:
        default_highlights = ["大咖嘉宾", "精彩环节", "互动抽奖"]
        highlights = {
            "lecture": ["重量级嘉宾", "深度内容分享", "互动问答"],
            "competition": ["公平竞争", "专业评审", "丰厚奖品"],
            "meeting": ["深入讨论", "团队协作", "成果展示"],
            "gala": ["精彩节目", "互动游戏", "神秘礼品"],
            "exhibition": ["创意展示", "互动体验", "交流学习"]
        }
        return highlights.get(activity_type, default_highlights)

    def _format_datetime(self, dt: Any) -> str:
        if not dt:
            return "时间待定"
        if isinstance(dt, str):
            try:
                dt = datetime.fromisoformat(dt)
            except:
                return dt
        return dt.strftime("%Y年%m月%d日 %H:%M")

    def _calculate_deadline(self, start_time: Any) -> str:
        if not start_time:
            return "活动前3天"
        if isinstance(start_time, str):
            try:
                start_time = datetime.fromisoformat(start_time)
            except:
                return "活动前3天"
        deadline = start_time - timedelta(days=3)
        return deadline.strftime("%Y年%m月%d日 %H:%M")

    def _days_before(self, dt: Any, days: int) -> str:
        if isinstance(dt, str):
            try:
                dt = datetime.fromisoformat(dt)
            except:
                return f"T-{days}"
        target = dt - timedelta(days=days)
        return target.strftime("%m月%d日 %H:%M")

    def _days_after(self, dt: Any, days: int) -> str:
        if isinstance(dt, str):
            try:
                dt = datetime.fromisoformat(dt)
            except:
                return f"T+{days}"
        target = dt + timedelta(days=days)
        return target.strftime("%m月%d日 %H:%M")


from datetime import timedelta
