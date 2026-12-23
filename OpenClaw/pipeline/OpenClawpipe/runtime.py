"""Direct OpenClow embedding; Ollama native transport preserves exact tags/num_ctx.

Agent is a role descriptor, not an alternative inference engine. Every call creates
an actual AIAgent and executes its run_conversation loop. Only the HTTP transport
and experiment-specific system prompt assembly are replaced.
"""
from __future__ import annotations

import dataclasses
import json
import os
import pathlib
import sys
import time
import urllib.request
from types import SimpleNamespace
from typing import Any

from .config import ModelSpec


def _load_agent_class():
    root = pathlib.Path(__file__).resolve().parents[2]
    source = pathlib.Path(os.environ.get('OpenClaw_SOURCE', root / '.OpenClow-source'))
    if not (source / 'run_agent.py').is_file():
        raise RuntimeError(f'OpenClow source unavailable at {source}; bootstrap the experiment or set OpenClaw_SOURCE')
    if str(source) not in sys.path:
        sys.path.insert(0, str(source))
    from run_agent import AIAgent
    return AIAgent


def _post_json(url: str, payload: dict) -> dict:
    request = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=600) as response:
        return json.load(response)


@dataclasses.dataclass
class Agent:
    name: str
    role: str
    goal: str
    backstory: str
    llm: ModelSpec
    verbose: bool = False
    task_id: str = ''
    out_dir: pathlib.Path | None = None
    phase: str = ''

    @property
    def system_prompt(self):
        return f'{self.role}\nGoal: {self.goal}\nBackstory: {self.backstory}'


class NativeCompletions:
    def __init__(self, descriptor, description, expected_output):
        self.agent = descriptor
        self.description = description
        self.expected_output = expected_output
        self.usage = (0, 0)

    def create(self, **kwargs):
        from openai.types.chat import ChatCompletion
        spec = self.agent.llm
        if kwargs.get('stream'):
            raise ValueError('Experiment transport forbids streaming')
        if kwargs.get('tools'):
            raise ValueError('Experiment transport forbids tools')
        if kwargs.get('model') != spec.model:
            raise ValueError('Experiment transport forbids model substitution')
        options = {'temperature': spec.temperature, 'top_p': spec.top_p}
        for key, value in [('seed', spec.seed), ('num_ctx', spec.num_ctx), ('num_predict', spec.max_tokens)]:
            if value is not None:
                options[key] = value
        messages = kwargs['messages']
        payload = {'model': spec.model, 'messages': messages, 'stream': False, 'options': options}
        row = {'engine': 'run_agent.AIAgent.run_conversation', 'task_id': self.agent.task_id,
               'actor': self.agent.phase or ('reviewer' if 'reviewer' in self.agent.name.lower() else 'producer'),
               'prompt': self.description, 'seed': spec.seed, 'temperature': spec.temperature,
               'top_p': spec.top_p, 'num_ctx': spec.num_ctx, 'max_tokens': spec.max_tokens,
               'phase': self.agent.phase or self.agent.name, 'role': self.agent.role,
               'system_prompt': self.agent.system_prompt, 'description': self.description,
               'expected_output': self.expected_output, 'messages': messages,
               'model': spec.model, 'base_url': spec.base_url, 'settings': options,
               'request': payload, 'raw_response': '', 'response': None, 'error': None,
               'tokens': {'prompt_tokens': 0, 'completion_tokens': 0}}
        start = time.time()
        try:
            result = _post_json(spec.base_url.rstrip('/') + '/api/chat', payload)
            row['response'] = result
            row['raw_response'] = result.get('message', {}).get('content', '')
            row['actual_model'] = result.get('model', spec.model)
            if row['actual_model'] != spec.model:
                raise ValueError('Ollama returned a different model tag')
            self.usage = (int(result.get('prompt_eval_count', 0)), int(result.get('eval_count', 0)))
            row['tokens'] = dict(zip(('prompt_tokens', 'completion_tokens'), self.usage))
            if result.get('error'):
                raise RuntimeError(result['error'])
            if result.get('message', {}).get('tool_calls'):
                raise RuntimeError('Unexpected tool calls from tool-free experiment')
            return ChatCompletion(id='ollama-native', object='chat.completion', created=int(time.time()),
                model=spec.model, choices=[{'index': 0, 'finish_reason': 'stop', 'message': {'role': 'assistant', 'content': row['raw_response']}}],
                usage={'prompt_tokens': self.usage[0], 'completion_tokens': self.usage[1], 'total_tokens': sum(self.usage)})
        except Exception as exc:
            row['error'] = f'{type(exc).__name__}: {exc}'
            raise
        finally:
            row['seconds'] = time.time() - start
            if self.agent.out_dir is None:
                raise RuntimeError('Bind an output directory before invoking a model')
            self.agent.out_dir.mkdir(parents=True, exist_ok=True)
            with (self.agent.out_dir / 'model_calls.jsonl').open('a') as file:
                file.write(json.dumps(row, ensure_ascii=False) + '\n')


def run_single(agent: Agent, description: str, expected_output: str) -> tuple[str, int, int]:
    spec = agent.llm
    if spec.provider != 'ollama' or spec.base_url.rstrip('/') != 'http://127.0.0.1:11439':
        raise ValueError('This experiment requires Ollama at http://127.0.0.1:11439')
    if agent.out_dir is None:
        raise RuntimeError('Bind an output directory before invoking a model')
    cls = _load_agent_class()
    from unittest.mock import patch
    # OpenClow' 64K admission floor is for tool calling. This frozen experiment
    # has no tools and requires 8192; suppress only that admission check.
    # This does not change the served window: NativeCompletions sends num_ctx.
    with patch('agent.agent_init._enforce_minimum_context', lambda _: None):
        ai = cls(model=spec.model, base_url=spec.base_url + '/v1', api_key='ollama',
             provider='custom', api_mode='chat_completions', enabled_toolsets=[],
             skip_context_files=True, load_soul_identity=False, skip_memory=True,
             skip_background_review=True, fallback_model=[], quiet_mode=True,
             max_iterations=1, max_tokens=spec.max_tokens, reasoning_config={'enabled': False},
             request_overrides={'temperature': spec.temperature, 'top_p': spec.top_p},
             side_agent=True, checkpoints_enabled=False)
    native = NativeCompletions(agent, description, expected_output)
    # Keep the real loop, but exclude general-purpose OpenClow identity/instructions.
    ai._build_system_prompt = lambda *args, **kwargs: agent.system_prompt
    ai.compression_enabled = False
    ai._persist_disabled = True
    ai._skip_mcp_refresh = True
    ai._disable_streaming = True
    ai._api_max_retries = 1
    ai._auto_recovery_cycles = 0
    ai._fallback_chain = []
    ai._fallback_model = None
    ai.tools = []
    # OpenClow uses per-request clients, so replace its request-client factory,
    # not only the constructor's pooled client.
    bridge = SimpleNamespace(chat=SimpleNamespace(completions=native), close=lambda: None)
    ai._create_request_openai_client = lambda **kwargs: bridge
    ai.client.chat.completions = native
    try:
        result = ai.run_conversation(user_message=description + '\n\nExpected output:\n' + expected_output,
                                     system_message=agent.system_prompt, conversation_history=[],
                                     task_id=agent.task_id or agent.name)
        if result.get('error'):
            raise RuntimeError(str(result['error']))
        raw = result.get('final_response') or ''
        return raw, *native.usage
    finally:
        ai.close()
