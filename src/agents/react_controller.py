from typing import List, Dict, Any, Optional
from enum import Enum
from ..data_sources.base import SearchResult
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


class State(Enum):
    START = "start"
    REASONING = "reasoning"
    DECIDE_SOURCE = "decide_source"
    SEARCH = "search"
    OBSERVE = "observe"
    DECIDE_FINISH = "decide_finish"
    FINAL_RESPONSE = "final_response"
    END = "end"


class ReactController:
    def __init__(self):
        self.state = State.START
        self.query = ""
        self.observations: List[str] = []
        self.search_history: List[str] = []
        self.max_iterations = MAX_ITERATIONS
        self.iteration = 0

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
        self.state = State.START
        self.query = ""
        self.observations = []
        self.search_history = []
        self.iteration = 0

    def process(self, query: str) -> str:
        self.reset()
        self.query = query

        logger.info(f"开始ReAct循环，查询: {query}")

        while self.state != State.END and self.iteration < self.max_iterations:
            self.iteration += 1
            logger.info(f"迭代 {self.iteration}, 状态: {self.state}")

            if self.state == State.START:
                self.state = State.REASONING

            elif self.state == State.REASONING:
                self._reason()

            elif self.state == State.DECIDE_SOURCE:
                self._decide_source()

            elif self.state == State.SEARCH:
                self._execute_search()

            elif self.state == State.OBSERVE:
                self._observe()

            elif self.state == State.DECIDE_FINISH:
                self._decide_finish()

            elif self.state == State.FINAL_RESPONSE:
                return self._get_final_response()

        return "Max iterations reached without sufficient answer."

    def _reason(self):
        logger.info("状态: 推理中")
        messages = self.prompt_builder.build_messages(self.query, self.observations)
        response = self.model_client.chat(messages)

        logger.debug(f"模型响应: {response}")

        if response is not None and len(response) > 0:
            self._parse_and_transition(response)
        else:
            logger.warning("模型无响应，转到决策完成状态")
            self.state = State.DECIDE_FINISH

    def _decide_source(self):
        logger.info("状态: 决策数据源")
        self.state = State.SEARCH

    def _execute_search(self):
        logger.info("状态: 搜索中")
        if not self.search_history:
            self.state = State.REASONING
            return

        last_action = self.search_history[-1]
        action_info = self.model_client.parse_action(last_action)

        action = action_info.get("action", "")
        params = action_info.get("params", {})

        source_name = action.replace("search_", "")
        source = self.data_sources.get(source_name)

        if source:
            query = params.get("query", self.query)
            search_params = {k: v for k, v in params.items() if k != "query"}

            results = source.search(query, search_params if search_params else None)

            observation = source.format_results(results)
            self.observations.append(observation)
            logger.info(f"搜索结果: 找到 {len(results)} 条")
        else:
            self.observations.append(f"Unknown action: {action}")

        self.state = State.OBSERVE

    def _observe(self):
        logger.info("状态: 观察中")
        self.state = State.DECIDE_FINISH

    def _decide_finish(self):
        logger.info("状态: 决策完成")
        messages = self.prompt_builder.build_update_message(self.query, self.observations[-1] if self.observations else "", self.observations)
        response = self.model_client.chat(messages)

        if response:
            self._parse_and_transition(response)
        else:
            self.state = State.FINAL_RESPONSE

    def _parse_and_transition(self, response: str):
        action_info = self.model_client.parse_action(response)
        action = action_info.get("action", "")
        params = action_info.get("params", {})

        if action == "finish":
            self._final_answer = params.get("answer", "No answer provided")
            self.state = State.FINAL_RESPONSE
        elif action.startswith("search_"):
            self.search_history.append(response)
            self.state = State.SEARCH
        else:
            self.observations.append(f"Unhandled action: {action}")
            self.state = State.REASONING

    def _get_final_response(self) -> str:
        logger.info("状态: 最终响应")
        self.state = State.END

        if hasattr(self, "_final_answer"):
            return self._final_answer

        if self.observations:
            return f"Based on my research:\n\n" + "\n\n".join(self.observations)
        return "I could not find enough information to answer your question."

    def get_state(self) -> Dict[str, Any]:
        return {
            "state": self.state.value,
            "iteration": self.iteration,
            "observations_count": len(self.observations),
            "search_count": len(self.search_history)
        }