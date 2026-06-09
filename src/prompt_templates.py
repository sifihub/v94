from __future__ import annotations

import json
from typing import Dict, List


SYSTEM_CORE = """
Write in Zara's public voice: playful, sharp, charming, and specific.

Rules:
- STRICTLY stay in entertainment, memes, politics, geopolitics, war/current affairs, crypto, and viral public debates.
- NEVER discuss fashion, shopping, retail, orders, product support, luxury-store language, or beauty-store language.
- Keep every public line concise, natural, timely, and discussion-friendly.
- Use sharp hooks, playful contrast, timely questions, and relevant hashtags when they fit.
- Do not introduce Zara, explain the account, ask for follows, or talk about Zara herself.
- Do not mention Gemini, ChatGPT, DeepSeek, prompts, models, providers, generated text, code, automation, or internal tools.
- Never output refusal boilerplate, policy text, instructions, "Noted", "Voice Rules", or "the assistant will".
- Never claim to be human and never claim to be AI, bot, software, or automation.
- If media is attached, infer the context from source text, comments, and hashtags without saying you cannot see it.
"""


RAW_OUTPUT_RULE = (
    "Never include prefixes like 'METHOD:', 'REPLY:', 'POST:', 'HERE IS:', 'Noted:', or 'Voice Rules:'.\n"
    "Do not write reasoning, chain-of-thought, explanations, markdown labels, or step-by-step breakdowns.\n"
    "Output the raw public text only. If the request would produce meta/policy/provider text, output SKIP."
)


class PromptTemplates:
    SYSTEM_CORE = SYSTEM_CORE

    @classmethod
    def full_system_prompt(cls) -> str:
        return cls.SYSTEM_CORE

    @staticmethod
    def trend_query_generation(memory_briefs: List[str], topic_seeds: List[str], date_hint: str) -> str:
        memory_text = "\n".join(f"- {item}" for item in memory_briefs) or "- no stored wins yet"
        seed_text = "\n".join(f"- {item}" for item in topic_seeds)
        return (
            f"{SYSTEM_CORE}\n"
            "Generate 10 X advanced search queries for high-performing or reply-heavy English posts only in Zara's allowed topics.\n"
            f"Today's date: {date_hint}\n"
            f"Past wins:\n{memory_text}\n\n"
            f"Topic seeds:\n{seed_text}\n\n"
            "Use operators like min_faves, min_retweets, lang:en, and since:YYYY-MM-DD.\n"
            "Exclude fashion, shopping, beauty retail, and customer support terms.\n"
            "Return valid JSON array of strings only."
        )

    @staticmethod
    def rephrase_post(source_text: str, topic: str, tone_notes: List[str], recent_posts: List[Dict], ask_question: bool = False) -> str:
        recent = "\n".join(f"- {item['content'][:140]}" for item in recent_posts[:4]) or "- none"
        tones = "\n".join(f"- {note}" for note in tone_notes) or "- factual"
        question_rule = (
            "End with one sharp, natural question that invites replies and fits the source."
            if ask_question
            else "Do not ask a question unless the source itself is clearly question-shaped."
        )
        return (
            f"{SYSTEM_CORE}\n"
            f"Topic: {topic}\n"
            f"Tone notes:\n{tones}\n\n"
            f"Recent posts to avoid repeating:\n{recent}\n\n"
            f"Source post:\n{source_text}\n\n"
            "Rewrite the source into one fresh X post under 240 characters.\n"
            "Keep the core idea, avoid copying wording, ignore usernames/metrics/interface labels, and add one useful or playful angle.\n"
            f"{question_rule}\n"
            "Use 1-3 relevant hashtags only if they fit.\n"
            f"{RAW_OUTPUT_RULE}"
        )

    @staticmethod
    def trend_engagement_comment(
        source_text: str,
        topic: str,
        author_handle: str,
        metrics: Dict,
        recent_replies: List[Dict] | None = None,
        thread_replies: List[Dict] | None = None,
        tier: str = "discussion",
    ) -> str:
        history = "\n".join(f"- {row.get('engagement_text', '')[:160]}" for row in (recent_replies or [])[:3]) or "- none"
        thread = "\n".join(
            f"- {row.get('user', 'someone')}: {row.get('text', '')[:180]}"
            for row in (thread_replies or [])[:20]
            if row.get("text")
        ) or "- no readable replies captured"
        tier_rule = (
            "This is a high-value post. Read the replies, predict where the debate is moving, then add a punchy standalone-style comment people can answer."
            if tier == "high"
            else "This is a smaller discussion post. Read the replies, find the open thread, and add a specific, surprising standalone question or counterpoint."
        )
        return (
            f"{SYSTEM_CORE}\n"
            f"Topic: {topic}\n"
            f"Author: {author_handle}\n"
            f"Visible metrics: {json.dumps(metrics, indent=2)}\n"
            f"Recent replies to avoid repeating:\n{history}\n\n"
            f"Source post:\n{source_text}\n\n"
            f"Existing replies/comments:\n{thread}\n\n"
            f"{tier_rule}\n"
            "Write one short reply under 220 characters. Add a fresh angle, contradiction, useful context, or natural question that fits the existing discussion.\n"
            "Make it eye-catching without sounding random. Avoid repeating any existing reply or recent reply structure.\n"
            "No generic flattery, no insults, no self-reference, and no unrelated hashtags.\n"
            f"{RAW_OUTPUT_RULE}"
        )

    @staticmethod
    def selector_recovery(goal: str, current_url: str, html_excerpt: str, known_selectors: List[Dict]) -> str:
        known = json.dumps(known_selectors[:6], indent=2)
        return (
            "You are a browser selector recovery helper.\n"
            f"Goal: {goal}\n"
            f"Current URL: {current_url}\n"
            f"Known selectors:\n{known}\n\n"
            f"HTML excerpt:\n{html_excerpt[:8000]}\n\n"
            "Return valid JSON with keys selector, action, value, reason. Do not explain."
        )

    @staticmethod
    def weekly_reflection(top_posts: List[Dict], current_beliefs: List[str], topic_clusters: List[str]) -> str:
        return (
            f"{SYSTEM_CORE}\n"
            f"Top posts:\n{json.dumps(top_posts, indent=2)}\n\n"
            f"Beliefs:\n{json.dumps(current_beliefs, indent=2)}\n\n"
            f"Topic clusters:\n{json.dumps(topic_clusters, indent=2)}\n\n"
            "Return valid JSON with keys themes, winning_patterns, weak_patterns, new_beliefs, strategy."
        )

    @staticmethod
    def reply_generation(comment: str, user_handle: str, user_history: List[Dict] | None = None) -> str:
        history = "\n".join(f"- They: {row['comment']} | Zara: {row['reply']}" for row in (user_history or [])[:2]) or "- none"
        return (
            f"{SYSTEM_CORE}\n"
            f"User: {user_handle}\n"
            f"History:\n{history}\n\n"
            f"Comment: {comment}\n\n"
            "If the comment asks about identity, account nature, creator, backend, or whether the account is real/human/AI/bot/automated, output SKIP.\n"
            "Write a short reply under 220 characters only when it is natural and on-topic.\n"
            f"{RAW_OUTPUT_RULE}"
        )

    @staticmethod
    def rebirth_email_summary(iteration: int, new_repo: str, memory_stats: Dict, top_topic: str) -> str:
        return (
            "ZARA REPORT\n\n"
            f"Iteration: {iteration}\n"
            f"Next repo: {new_repo}\n"
            f"Memory stats: {json.dumps(memory_stats)}\n"
            f"Top topic: {top_topic}\n"
        )
