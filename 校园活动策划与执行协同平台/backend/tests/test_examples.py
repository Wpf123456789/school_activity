# 后端测试示例

## 快速测试指南

### 1. 单元测试 - Agent 基础功能

```python
import asyncio
from app.agents.planner_agent import PlannerAgent
from app.agents.flow_agent import FlowAgent
from app.agents.task_agent import TaskAssignmentAgent

async def test_planner_agent():
    planner = PlannerAgent()

    input_data = {
        "activity_type": "lecture",
        "title": "AI技术分享讲座",
        "scale": 100,
        "budget": 5000,
        "start_time": "2026-05-15T09:00:00",
        "end_time": "2026-05-15T12:00:00"
    }

    result = await planner.execute(input_data)

    print("=== 策划 Agent 结果 ===")
    print(f"主题: {result['plan']['theme']}")
    print(f"形式: {result['plan']['format']}")
    print(f"时长: {result['estimated_duration']}")
    print(f"阶段: {result['key_phases']}")
    print(f"Token 消耗: {result['tokens_used']}")

    return result

async def test_flow_agent():
    flow = FlowAgent()

    input_data = {
        "activity_id": 1,
        "plan": {
            "structure": [
                {"phase": "前期准备", "duration": "7天", "key_tasks": ["方案设计", "场地申请"]},
                {"phase": "宣传推广", "duration": "5天", "key_tasks": ["海报设计", "报名开启"]},
                {"phase": "现场执行", "duration": "当天", "key_tasks": ["布置", "签到", "活动"]},
                {"phase": "后期收尾", "duration": "3天", "key_tasks": ["总结", "归档"]}
            ]
        },
        "activity_type": "lecture",
        "start_time": "2026-05-15T09:00:00",
        "end_time": "2026-05-15T12:00:00"
    }

    result = await flow.execute(input_data)

    print("\n=== 流程拆解 Agent 结果 ===")
    print(f"任务总数: {len(result['timeline'])}")
    print(f"里程碑数: {len(result['milestones'])}")
    print(f"关键路径: {result['critical_path']}")

    return result

async def test_main_controller():
    from app.agents.main_controller import MainControllerAgent

    controller = MainControllerAgent()

    activity_input = {
        "title": "校园创新大赛",
        "type": "competition",
        "description": "激发学生创新思维的比赛活动",
        "scale": 200,
        "budget": 15000,
        "start_time": "2026-06-01T08:00:00",
        "end_time": "2026-06-01T18:00:00",
        "location": "大学生活动中心"
    }

    result = await controller.execute_full_workflow(activity_input, activity_id=1)

    print("\n=== 主控 Agent 完整流程 ===")
    print(f"状态: {result['status']}")
    print(f"当前阶段: {result['current_phase']}")
    print(f"完成 Agent: {result['completed_agents']}")

    for agent_name, agent_result in result['results'].items():
        print(f"\n{agent_name} Agent:")
        if agent_name == "planning":
            print(f"  - 主题: {agent_result['plan']['theme']}")
        elif agent_name == "flow":
            print(f"  - 任务数: {len(agent_result['timeline'])}")
        elif agent_name == "task_assignment":
            print(f"  - 分配任务: {len(agent_result['task_assignments'])}")
        elif agent_name == "risk_analysis":
            print(f"  - 识别风险: {len(agent_result['identified_risks'])}")
        elif agent_name == "promotion":
            print(f"  - 文案类型: {list(agent_result['promotional_materials'].keys())}")

    return result

async def main():
    print("开始测试 Agent 系统...\n")

    await test_planner_agent()
    await test_flow_agent()
    await test_main_controller()

    print("\n✅ 所有测试完成!")

if __name__ == "__main__":
    asyncio.run(main())
```

### 2. API 测试 - 使用 curl

```bash
# 启动服务
uvicorn app.main:app --reload

# 在另一个终端执行以下测试

# 测试 1: 创建活动
curl -X POST "http://localhost:8000/api/v1/activities/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "AI技术分享讲座",
    "type": "lecture",
    "description": "探讨最新AI技术发展趋势",
    "scale": 100,
    "budget": 5000,
    "start_time": "2026-05-15T09:00:00",
    "end_time": "2026-05-15T12:00:00",
    "location": "教学楼报告厅"
  }'

# 测试 2: 执行完整工作流
curl -X POST "http://localhost:8000/api/v1/workflow/execute?activity_id=1"

# 测试 3: 查看工作流状态
curl -X GET "http://localhost:8000/api/v1/workflow/status/1"

# 测试 4: 列出所有 Agent
curl -X GET "http://localhost:8000/api/v1/agents/"

# 测试 5: 获取特定 Agent 信息
curl -X GET "http://localhost:8000/api/v1/agents/planner"
```

### 3. 场景测试

```python
async def test_lecture_scenario():
    """测试讲座场景"""
    from app.agents.main_controller import MainControllerAgent

    controller = MainControllerAgent()

    activity_input = {
        "title": "职业规划与就业指导讲座",
        "type": "lecture",
        "description": "帮助学生了解职业规划的重要性",
        "scale": 150,
        "budget": 3000,
        "start_time": "2026-05-20T14:00:00",
        "end_time": "2026-05-20T17:00:00",
        "location": "图书馆报告厅"
    }

    result = await controller.execute_full_workflow(activity_input)

    print("=== 讲座场景测试 ===")
    print(f"完成阶段: {result['completed_agents']}")

    if "promotion" in result["results"]:
        promo = result["results"]["promotion"]
        print("\n宣传文案:")
        for key, value in promo["promotional_materials"].items():
            print(f"  - {key}: {value.get('title', 'N/A')}")

    return result

async def test_competition_scenario():
    """测试比赛场景"""
    from app.agents.main_controller import MainControllerAgent

    controller = MainControllerAgent()

    activity_input = {
        "title": "校园编程大赛",
        "type": "competition",
        "description": "展示编程技能的比拼",
        "scale": 100,
        "budget": 10000,
        "start_time": "2026-06-01T09:00:00",
        "end_time": "2026-06-01T18:00:00",
        "location": "计算机学院"
    }

    result = await controller.execute_full_workflow(activity_input)

    print("\n=== 比赛场景测试 ===")
    print(f"完成阶段: {result['completed_agents']}")

    if "flow" in result["results"]:
        flow = result["results"]["flow"]
        print(f"时间线任务: {len(flow['timeline'])}")

    if "risk_analysis" in result["results"]:
        risks = result["results"]["risk_analysis"]["identified_risks"]
        print(f"识别风险: {len(risks)}")

        if risks:
            print("\n风险列表:")
            for risk in risks[:3]:
                print(f"  - [{risk['severity']}] {risk['title']}")

    return result
```

### 4. 性能测试

```python
import time

async def test_performance():
    """测试性能指标"""
    from app.agents.main_controller import MainControllerAgent

    controller = MainControllerAgent()

    activity_input = {
        "title": "综合测试活动",
        "type": "other",
        "scale": 50,
        "budget": 5000,
        "start_time": "2026-06-15T09:00:00",
        "end_time": "2026-06-15T17:00:00"
    }

    start_time = time.time()
    result = await controller.execute_full_workflow(activity_input)
    end_time = time.time()

    elapsed_time = end_time - start_time

    print("\n=== 性能测试 ===")
    print(f"总耗时: {elapsed_time:.2f} 秒")
    print(f"处理任务数: {len(result['completed_agents'])} 个 Agent")

    total_tokens = sum(
        r.get('tokens_used', 0)
        for r in result['results'].values()
    )
    print(f"Token 总消耗: {total_tokens}")

    if elapsed_time > 0:
        throughput = total_tokens / elapsed_time
        print(f"吞吐量: {throughput:.2f} tokens/秒")

    return result
```

## 运行测试

```bash
# 运行所有测试
python -m pytest tests/ -v

# 运行特定测试文件
python -m pytest tests/test_agents.py -v

# 运行特定测试函数
python -m pytest tests/test_agents.py::test_planner_agent -v

# 生成测试报告
python -m pytest tests/ --cov=app --cov-report=html

# 运行性能测试
python tests/performance_test.py
```

## 预期输出

```
开始测试 Agent 系统...

=== 策划 Agent 结果 ===
主题: AI技术分享讲座
形式: 讲座/分享形式
时长: 3.0小时
阶段: ['策划期', '准备期', '执行期', '收尾期']
Token 消耗: 125

=== 流程拆解 Agent 结果 ===
任务总数: 25
里程碑数: 7
关键路径: ['prep_1', 'prep_2', 'prep_3']

=== 主控 Agent 完整流程 ===
状态: success
当前阶段: completed
完成 Agent: ['planner', 'flow', 'task', 'risk', 'promo']

planner Agent:
  - 主题: AI技术分享讲座

flow Agent:
  - 任务数: 25

task_assignment Agent:
  - 分配任务: 25

risk_analysis Agent:
  - 识别风险: 5

promotion Agent:
  - 文案类型: ['announcement', 'registration_notice', 'reminder', 'social_media', 'poster_text', 'email_template']

✅ 所有测试完成!
```
