from typing import List, Dict, Any
from ..data_sources.sqlite_source import SQLiteDataSource
from ..data_sources.vector_source import VectorDataSource
from ..data_sources.keyword_source import KeywordDataSource
from ..data_sources.log_source import LogDataSource
from ..data_sources.code_source import CodeDataSource
from ..data_sources.sdk_source import SDKDataSource
from ..data_sources.revenue_source import RevenueDataSource
from ..agents.model_client import ModelClient
from ..agents.prompt_builder import PromptBuilder
from ..config import MAX_ITERATIONS
from ..utils.logger import get_logger

logger = get_logger("react_controller")


class ReactController:
    def __init__(self):
        self.query = ""
        self.iteration = 0
        self.max_iterations = MAX_ITERATIONS
        self.observations: List[str] = []
        self.actions_taken: List[str] = []

        self.data_sources = {
            "sqlite": SQLiteDataSource(),
            "vector": VectorDataSource(),
            "keyword": KeywordDataSource(),
            "logs": LogDataSource(),
            "code": CodeDataSource(),
            "sdk": SDKDataSource(),
            "revenue": RevenueDataSource()
        }

        self.model_client = ModelClient()
        self.prompt_builder = PromptBuilder()

    def reset(self):
        self.query = ""
        self.iteration = 0
        self.observations = []
        self.actions_taken = []

    def process(self, query: str) -> str:
        self.reset()
        self.query = query

        logger.info(f"开始ReAct循环，查询: {query}")

        while self.iteration < self.max_iterations:
            self.iteration += 1
            logger.info(f"=== 迭代 {self.iteration} ===")

            # 构建消息，包含历史观察
            messages = self.prompt_builder.build_messages(self.query, self.observations)

            # 模型思考并决定动作
            response = self.model_client.chat(messages)

            if not response:
                logger.warning("模型无响应")
                break

            print(f"\n{'='*60}")
            print(f"[迭代 {self.iteration}] 模型思考过程:")
            print(f"{'='*60}")
            print(response)
            print(f"{'='*60}")

            # 解析动作
            action_info = self.model_client.parse_action(response)
            action = action_info.get("action", "")
            params = action_info.get("params", {})

            logger.info(f"模型决定: {action}")
            if params.get("query"):
                logger.info(f"执行查询: {params['query']}")

            # 执行动作
            if action == "finish" or action == "unknown":
                # If action is unknown but there's an answer, treat as finish
                answer = params.get("answer", "No answer provided")
                if not answer or answer == "No answer provided":
                    # Try to extract any text that looks like an answer
                    if "共" in response or "有" in response or "以下是" in response:
                        # Model gave a response without proper ACTION: format
                        answer = response[:500]
                    else:
                        logger.warning(f"未处理的动作: {action}，且无有效回答")
                        continue

                logger.info(f"完成！迭代次数: {self.iteration}")
                print("\n" + "="*60)
                print("最终回答:")
                print("="*60)
                print(answer)
                print("="*60)
                return answer

            elif action.startswith("search_"):
                self.actions_taken.append(action)
                result = self._execute_search(action, params)
                self.observations.append(result)
                print(f"\n[迭代 {self.iteration}] 搜索结果:")
                print("-"*40)
                print(result[:500] if len(result) > 500 else result)
                print("-"*40)

            else:
                logger.warning(f"未处理的动作: {action}")

        return f"达到最大迭代次数 ({self.max_iterations})，未能获得足够信息。"

    def _execute_search(self, action: str, params: Dict[str, Any]) -> str:
        source_name = action.replace("search_", "")
        source = self.data_sources.get(source_name)

        if not source:
            return f"未知数据源: {source_name}"

        query = params.get("query", self.query)
        search_params = {k: v for k, v in params.items() if k != "query"}

        try:
            logger.info(f"数据源: {source_name}, 查询: {query}")
            results = source.search(query, search_params if search_params else None)
            formatted = source.format_results(results)
            logger.info(f"搜索 {source_name}，找到 {len(results)} 条结果")
            return formatted
        except Exception as e:
            logger.error(f"搜索错误: {e}")
            return f"搜索错误: {str(e)}"

    def get_state(self) -> Dict[str, Any]:
        return {
            "iteration": self.iteration,
            "observations_count": len(self.observations),
            "actions_count": len(self.actions_taken),
            "actions": self.actions_taken
        }