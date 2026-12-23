"""CrewAI LLM that sends exactly the request the Hermes version sends.

Fairness alignment with ``controlleragent-hermes`` (see CREWAI_FAIRNESS_FIX.md):

* **Prompt wrapper** — CrewAI's executor builds its own role-play system prompt
  and ``Thought:``/``Final Answer:`` instructions. This LLM ignores those
  framework-built messages and sends the two messages the Hermes version sends,
  built from the same Agent/Task fields:

      system: "{role}\\nGoal: {goal}\\nBackstory: {backstory}"
      user:   "{task description}\\n\\nExpected output:\\n{expected_output}"

* **Transport** — native Ollama ``POST /api/chat`` (not the OpenAI-compatible
  ``/v1`` route), ``stream: false``.
* **Context window** — the original (bare) model tag with ``num_ctx`` sent in
  ``options`` per request, exactly like Hermes; no derived ``-ctx8k`` tags.
* **Generation options** — ``temperature``, ``top_p``, ``seed``, ``num_ctx``,
  ``num_predict`` (= max_tokens), in the same order as Hermes.
* No stop words, no tools, no retries (Hermes uses one attempt per call).

CrewAI still owns orchestration: Agent, Task, Crew.kickoff() and its executor
loop/output handling are unchanged.
"""

from __future__ import annotations

from typing import Any

import httpx

from crewai.llms.base_llm import BaseLLM

EXPERIMENT_ENDPOINT = "http://127.0.0.1:11439"


def hermes_system_prompt(role: str, goal: str, backstory: str) -> str:
    return f"{role}\nGoal: {goal}\nBackstory: {backstory}"


def hermes_user_message(description: str, expected_output: str) -> str:
    return description + "\n\nExpected output:\n" + expected_output


class OllamaNativeLLM(BaseLLM):
    llm_type: str = "ollama_native"
    provider: str = "ollama"
    num_ctx: int | None = None
    timeout_s: float = 600.0

    def supports_stop_words(self) -> bool:  # Hermes sends no stop sequences
        return False

    def supports_function_calling(self) -> bool:
        return False

    def get_context_window_size(self) -> int:
        return int(self.num_ctx or 8192)

    def options(self) -> dict[str, Any]:
        opts: dict[str, Any] = {"temperature": self.temperature, "top_p": self.top_p}
        for key, value in (("seed", self.seed), ("num_ctx", self.num_ctx),
                           ("num_predict", self.max_tokens)):
            if value is not None:
                opts[key] = value
        return opts

    def payload(self, role: str, goal: str, backstory: str,
                description: str, expected_output: str) -> dict[str, Any]:
        return {
            "model": self.model,
            "messages": [
                {"role": "system", "content": hermes_system_prompt(role, goal, backstory)},
                {"role": "user", "content": hermes_user_message(description, expected_output)},
            ],
            "stream": False,
            "options": self.options(),
        }

    def call(self, messages: Any, tools: Any = None, callbacks: Any = None,
             available_functions: Any = None, from_task: Any = None,
             from_agent: Any = None, response_model: Any = None, **_: Any) -> str:
        if tools:
            raise ValueError("experiment transport forbids tools")
        if from_task is None or from_agent is None:
            raise RuntimeError("OllamaNativeLLM needs CrewAI's task/agent context")
        if (self.base_url or "").rstrip("/") != EXPERIMENT_ENDPOINT:
            raise ValueError(f"experiment requires Ollama at {EXPERIMENT_ENDPOINT}")
        body = self.payload(from_agent.role, from_agent.goal, from_agent.backstory,
                            from_task.description, from_task.expected_output)
        with httpx.Client(timeout=self.timeout_s) as client:
            resp = client.post(EXPERIMENT_ENDPOINT + "/api/chat", json=body)
        if resp.status_code >= 400:
            raise RuntimeError(f"Ollama HTTP {resp.status_code}: {resp.text[:300]}")
        data = resp.json()
        if data.get("error"):
            raise RuntimeError(str(data["error"]))
        if data.get("model") != self.model:
            raise ValueError(f"Ollama answered with {data.get('model')}, expected {self.model}")
        if data.get("message", {}).get("tool_calls"):
            raise RuntimeError("unexpected tool calls from tool-free experiment")
        self._track_token_usage_internal({
            "prompt_tokens": int(data.get("prompt_eval_count", 0) or 0),
            "completion_tokens": int(data.get("eval_count", 0) or 0),
            "total_tokens": int(data.get("prompt_eval_count", 0) or 0) + int(data.get("eval_count", 0) or 0),
        })
        return data.get("message", {}).get("content", "")
