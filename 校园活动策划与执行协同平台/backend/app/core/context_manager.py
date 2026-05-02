from typing import Dict, Any, List, Optional
from datetime import datetime
from collections import deque
import json

class ContextLayer:
    L1_CURRENT = "current"
    L2_ACTIVE = "active"
    L3_HISTORICAL = "historical"
    L4_KNOWLEDGE = "knowledge"

class ProjectContextManager:
    def __init__(self, max_tokens: int = 100000):
        self.max_tokens = max_tokens
        self.layers: Dict[str, Any] = {
            ContextLayer.L1_CURRENT: {},
            ContextLayer.L2_ACTIVE: deque(maxlen=50),
            ContextLayer.L3_HISTORICAL: deque(maxlen=100),
            ContextLayer.L4_KNOWLEDGE: []
        }
        self.token_count = 0

    def add_to_layer(self, layer: str, key: str, value: Any):
        if layer == ContextLayer.L1_CURRENT:
            self.layers[layer][key] = value
        elif layer in [ContextLayer.L2_ACTIVE, ContextLayer.L3_HISTORICAL]:
            self.layers[layer].append({
                "key": key,
                "value": value,
                "timestamp": datetime.utcnow().isoformat()
            })
        elif layer == ContextLayer.L4_KNOWLEDGE:
            self.layers[layer].append(value)

        self.update_token_count()

    def get_context(self, layers: Optional[List[str]] = None) -> str:
        if layers is None:
            layers = [ContextLayer.L1_CURRENT, ContextLayer.L2_ACTIVE]

        context_parts = []
        for layer in layers:
            if layer == ContextLayer.L1_CURRENT:
                if self.layers[layer]:
                    context_parts.append("当前活动信息:\n")
                    context_parts.append(json.dumps(self.layers[layer], ensure_ascii=False, indent=2))
            elif layer == ContextLayer.L2_ACTIVE:
                if self.layers[layer]:
                    context_parts.append("\n近期任务状态:\n")
                    for item in list(self.layers[layer])[-10:]:
                        context_parts.append(f"- {item['key']}: {item['value']}")
            elif layer == ContextLayer.L3_HISTORICAL:
                if self.layers[layer]:
                    context_parts.append("\n历史活动记录:\n")
                    for item in list(self.layers[layer])[-5:]:
                        context_parts.append(f"- {item['timestamp']}: {item['key']}")
            elif layer == ContextLayer.L4_KNOWLEDGE:
                if self.layers[layer]:
                    context_parts.append("\n相关经验知识:\n")
                    for knowledge in self.layers[layer][:3]:
                        context_parts.append(f"- {knowledge}")

        return "\n".join(context_parts)

    def update_token_count(self):
        context_str = self.get_context()
        self.token_count = len(context_str) // 4

    def should_compress(self) -> bool:
        return self.token_count > self.max_tokens * 0.8

    def compress_context(self):
        if len(self.layers[ContextLayer.L2_ACTIVE]) > 10:
            old_items = list(self.layers[ContextLayer.L2_ACTIVE])[:-10]
            summary = self._generate_summary(old_items)
            self.layers[ContextLayer.L3_HISTORICAL].append({
                "key": "compressed_active",
                "value": summary,
                "timestamp": datetime.utcnow().isoformat()
            })
            self.layers[ContextLayer.L2_ACTIVE] = deque(
                list(self.layers[ContextLayer.L2_ACTIVE])[-10:],
                maxlen=50
            )
        self.update_token_count()

    def _generate_summary(self, items: List[Dict]) -> str:
        if not items:
            return "无"
        summaries = [f"{item['key']}" for item in items[:5]]
        return f"已压缩{len(items)}条记录，最近: {', '.join(summaries)}"

    def clear_layer(self, layer: str):
        if layer in [ContextLayer.L1_CURRENT]:
            self.layers[layer] = {}
        elif layer in [ContextLayer.L2_ACTIVE, ContextLayer.L3_HISTORICAL]:
            self.layers[layer].clear()
        elif layer == ContextLayer.L4_KNOWLEDGE:
            self.layers[layer] = []

    def reset(self):
        self.layers = {
            ContextLayer.L1_CURRENT: {},
            ContextLayer.L2_ACTIVE: deque(maxlen=50),
            ContextLayer.L3_HISTORICAL: deque(maxlen=100),
            ContextLayer.L4_KNOWLEDGE: []
        }
        self.token_count = 0
