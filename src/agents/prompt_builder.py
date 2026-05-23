from typing import List, Dict, Any


class PromptBuilder:
    SYSTEM_PROMPT = """你是一个智能数据检索助手，可以访问多个数据源。

数据源类型:
1. sqlite - SQLite数据库（产品、客户、订单表）
2. vector - 向量数据库，用于语义搜索（基于嵌入向量）
3. keyword - 全文搜索，使用FTS5
4. logs - 应用日志和审计日志
5. code - 代码仓库和代码片段
6. sdk - 企业SDK（模拟的内部API）
7. revenue - 营收和财务数据

ReAct循环:
1. 推理（REASON）- 分析查询和你需要什么信息
2. 决策（DECIDE）- 选择搜索哪个数据源，使用什么参数
3. 执行（EXECUTE）- 执行搜索操作
4. 观察（OBSERVE）- 查看搜索结果
5. 重复（REPEAT）- 必要时重复直到获得足够信息

当你决定搜索时:
ACTION: <操作类型>
QUERY: <搜索查询>
PARAMS: <JSON格式的附加参数>

可用操作:
- search_sqlite: 查询SQLite数据库（在QUERY中传入SQL）
- search_vector: 语义搜索（传入查询文本，参数：top_k）
- search_keyword: 全文搜索（传入查询文本）
- search_logs: 搜索日志（参数：level, source, since_days）
- search_code: 搜索代码（参数：language, search_in）
- search_sdk: 查询SDK（参数：endpoint）
- search_revenue: 查询营收数据（参数：period, region, category）

当你有足够信息时:
ACTION: finish
ANSWER: <你的完整回答>

首先推理这个查询，然后选择第一个要搜索的数据源。"""

    def __init__(self):
        self.system_prompt = self.SYSTEM_PROMPT

    def build_messages(self, query: str, context: List[str] = None) -> List[Dict[str, str]]:
        messages = [{"role": "system", "content": self.system_prompt}]

        if context:
            context_text = "\n\n".join([f"观察 {i+1}: {c}" for i, c in enumerate(context)])
            messages.append({
                "role": "user",
                "content": f"查询: {query}\n\n之前的观察:\n{context_text}\n\n你的下一个行动是什么?"
            })
        else:
            messages.append({
                "role": "user",
                "content": f"查询: {query}\n\n你的第一个行动是什么?"
            })

        return messages

    def build_update_message(self, query: str, observation: str, history: List[str]) -> List[Dict[str, str]]:
        messages = [{"role": "system", "content": self.system_prompt}]

        context_parts = []
        for i, h in enumerate(history):
            context_parts.append(f"步骤 {i+1}: {h}")
        context_parts.append(f"观察: {observation}")

        context_text = "\n".join(context_parts)
        messages.append({
            "role": "user",
            "content": f"查询: {query}\n\n对话进度:\n{context_text}\n\n你的下一个行动是什么，或者你有足够信息回答了吗?"
        })

        return messages