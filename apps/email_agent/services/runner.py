"""Exécution d'un tour d'agent e-mail (DeepSeek + outils scopés « email »).

Le runner est volontairement découplé de ``AgentSession`` : le contexte
utilisateur est l'expéditeur de l'e-mail, jamais un opérateur. Il réutilise
toutefois la couche LLM et le registre d'outils existants.
"""
import json
import logging
from types import SimpleNamespace

from django.conf import settings

from apps.ia_agent.services.llm_client import get_llm_client
from apps.ia_agent.tools import get_tool, tool_specs

from .prompt import build_email_system_prompt

logger = logging.getLogger(__name__)


class EmailAgentRunner:
    """Exécute un tour de génération de réponse pour un e-mail entrant."""

    def __init__(self, expert, thread=None):
        self.expert = expert
        self.thread = thread
        self.user = expert.user if expert else None
        self.session = SimpleNamespace(user=self.user, scope='email')

    # ── Boucle tool-use ────────────────────────────────────────────────────

    def run(self, inbound):
        if not self.expert or not self.user:
            return {'text': '', 'error': "Profil expert introuvable.", 'sources': [], 'used_tools': False}

        llm = get_llm_client('deepseek')
        if llm is None:
            return {
                'text': '', 'error': "Service IA non configuré.",
                'sources': [], 'used_tools': False,
            }

        system = build_email_system_prompt(self.expert)
        tools = tool_specs('email')
        messages = self._build_history(inbound)
        max_iter = getattr(settings, 'IA_AGENT_MAX_TOOL_ITERATIONS', 8)

        sources = []
        used_tools = False
        try:
            for _ in range(max_iter):
                response = llm.complete(system, messages, tools)
                if response.stop_reason != 'tool_use':
                    return {
                        'text': response.text or '',
                        'error': '',
                        'sources': sources,
                        'used_tools': used_tools,
                    }

                messages.append(llm.build_assistant_message(response.raw_assistant_content))
                tool_results = []
                for tool_call in response.tool_calls:
                    used_tools = True
                    output = self._execute(tool_call.name, tool_call.input)
                    if tool_call.name == 'email_search_documents' and isinstance(output, dict):
                        sources.extend(output.get('results') or [])
                    tool_results.append({
                        'id': tool_call.id,
                        'name': tool_call.name,
                        'content': json.dumps(output, default=str, ensure_ascii=False),
                    })
                messages.extend(llm.build_tool_result_message(tool_results))
        except Exception as exc:  # panne réseau / quota / parse
            logger.warning("Agent e-mail : échec de l'appel LLM (%s)", type(exc).__name__)
            return {'text': '', 'error': str(exc)[:300], 'sources': sources, 'used_tools': used_tools}

        return {
            'text': '',
            'error': "Limite d'itérations atteinte.",
            'sources': sources,
            'used_tools': used_tools,
        }

    # ── Outils ─────────────────────────────────────────────────────────────

    def _execute(self, name, tool_input):
        spec = get_tool(name)
        if spec is None or 'email' not in spec['scopes']:
            return {"error": f"Outil '{name}' non disponible pour l'agent e-mail."}
        try:
            return spec['handler'](session=self.session, **(tool_input or {}))
        except Exception as exc:
            logger.exception("Agent e-mail : erreur de l'outil %s", name)
            return {"error": str(exc)[:300]}

    # ── Historique du fil ──────────────────────────────────────────────────

    def _build_history(self, inbound):
        messages = []
        if self.thread is not None:
            prior = list(
                self.thread.inbound_emails
                .exclude(pk=inbound.pk)
                .order_by('-received_at', '-pk')[:6]
            )
            for email in reversed(prior):
                messages.append({
                    'role': 'user',
                    'content': f"Objet : {email.subject}\n\n{email.body_text}"[:4000],
                })
                sent = email.replies.filter(status='SENT').order_by('-created_at').first()
                if sent:
                    messages.append({'role': 'assistant', 'content': sent.body[:4000]})

        messages.append({
            'role': 'user',
            'content': f"Objet : {inbound.subject}\n\n{inbound.body_text}"[:6000],
        })
        return messages
