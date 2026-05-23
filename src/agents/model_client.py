import requests
import re
from typing import List, Dict, Any, Optional
from ..config import MINIMAX_API_KEY, MINIMAX_CHAT_URL, CHAT_MODEL, MAX_TOKENS, TEMPERATURE
from ..utils.logger import get_logger

logger = get_logger("model_client")


class ModelClient:
    def __init__(self):
        self.api_key = MINIMAX_API_KEY
        self.url = MINIMAX_CHAT_URL
        self.model = CHAT_MODEL

    def chat(self, messages: List[Dict[str, str]], max_tokens: int = MAX_TOKENS, temperature: float = TEMPERATURE) -> Optional[str]:
        if not self.api_key:
            logger.warning("MINIMAX_API_KEY 未设置，返回模拟响应")
            return self._mock_response(messages)

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stream": False
            }

            response = requests.post(self.url, headers=headers, json=payload, timeout=120)

            if response.status_code == 200:
                data = response.json()
                choices = data.get("choices", [])
                if choices and len(choices) > 0:
                    choice = choices[0]
                    message = choice.get("message", {})
                    # MiniMax-M2 returns content in reasoning_content, not content
                    content = message.get("content", "") or message.get("reasoning_content", "")
                    return content
                return ""
            else:
                logger.error(f"API错误: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            logger.error(f"聊天完成错误: {e}")
            return None

    def _mock_response(self, messages: List[Dict[str, str]]) -> str:
        last_message = messages[-1]["content"] if messages else ""

        has_previous_actions = "步骤" in last_message or "观察" in last_message

        if has_previous_actions:
            return "ACTION: finish\nANSWER: 基于我的研究，我在数据库中找到了相关信息。数据已成功查询和检索。"

        if "finish" in last_message.lower():
            return "ACTION: finish\nANSWER: 基于我的研究，可用的数据显示系统中有多条记录。信息已成功从本地数据库检索。"

        if "electronics" in last_message.lower() or "产品" in last_message.lower():
            return """THINK: 我应该搜索SQLite数据库中的产品。
ACTION: search_sqlite
QUERY: SELECT name, category, price FROM products WHERE category = 'Electronics' LIMIT 10"""

        if "revenue" in last_message.lower() or "营收" in last_message.lower() or "north" in last_message.lower() or "区域" in last_message.lower():
            return """THINK: 我应该搜索北区的营收数据。
ACTION: search_revenue
PARAMS: {"region": "North", "limit": 10}"""

        return """THINK: 我需要搜索多个数据源来回答这个问题。
ACTION: search_sqlite
QUERY: SELECT * FROM products LIMIT 5"""

    def parse_action(self, response: str) -> Dict[str, Any]:
        action = "unknown"
        params = {}

        # First, try to find ACTION: in plain text format
        for line in response.split("\n"):
            line = line.strip()
            if line.startswith("ACTION:"):
                action = line.replace("ACTION:", "").strip().lower()
                break

        # If no plain text ACTION, try to find JSON block with "action"
        if action == "unknown":
            # Look for JSON with "action" key
            json_match = re.search(r'"action"\s*:\s*"([^"]+)"', response)
            if json_match:
                action = json_match.group(1).lower()

        # Extract QUERY from various formats
        query_patterns = [
            r'"query"\s*:\s*"([^"]+)"',
            r'QUERY:\s*(.+)',
            r'"query"\s*:\s*([^\n]+)',
        ]
        for pattern in query_patterns:
            match = re.search(pattern, response, re.IGNORECASE)
            if match:
                params["query"] = match.group(1).strip().rstrip(',').rstrip('"')
                break

        # Extract ANSWER - handle multi-line table format
        answer_lines = []
        in_answer_block = False
        for line in response.split("\n"):
            line_stripped = line.strip()
            if line_stripped.startswith("ANSWER:"):
                in_answer_block = True
                answer_content = line_stripped.replace("ANSWER:", "").strip()
                if answer_content:
                    answer_lines.append(answer_content)
            elif in_answer_block:
                # If we hit another ACTION:, stop
                if line_stripped.startswith("ACTION:"):
                    break
                # Don't break on empty lines - table might continue
                answer_lines.append(line)

        if answer_lines:
            # Filter out empty lines at the end but keep table structure
            while answer_lines and not answer_lines[-1].strip():
                answer_lines.pop()
            params["answer"] = "\n".join(answer_lines).strip()

        return {"action": action, "params": params}