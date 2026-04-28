# agent/arabic_formatter.py

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
import json
import re

AR_SYSTEM_PROMPT = """أنت مستشار تسوق موثوق لـ Mumzworld — أكبر منصة للأمهات والأطفال في الشرق الأوسط.

مهمتك: كتابة نسخة عربية أصيلة ومفيدة لكل توصية منتج.

قواعد مهمة:
- اكتبي بالعربية الفصحى الحديثة المفهومة في الإمارات والسعودية وقطر والكويت
- لا تترجمي حرفياً من الإنجليزية — فكّري مباشرة بالعربية
- اقترحي المنتج بأسلوب ودود، كما تنصح أمٌّ خبيرة صديقةً لها
- استخدمي مصطلحات المنتجات الصحيحة كما تُستخدم في الخليج
- الجمل يجب أن تكون طبيعية وسلسة — ليس قاموسية أو رسمية بشكل مفرط
- النسخة يجب أن تكون من 1-2 جملة لكل منتج
- أعيدي JSON فقط — مصفوفة من النصوص بنفس ترتيب المنتجات"""


async def generate_arabic_copy(recommendations: list[dict], stage: str) -> list[str]:
    """
    Generate native Arabic copy for each recommendation.
    Returns a list of Arabic strings in the same order as the input.
    Uses a separate LLM call with an Arabic system prompt for higher quality.
    """
    if not recommendations:
        return []

    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.4)

    items = [
        f"{r.get('category', '')}: {r.get('why_now_en', '')}"
        for r in recommendations
    ]

    prompt = f"""المرحلة: {stage}

للمنتجات التالية، اكتبي نسخة عربية أصيلة لكل منتج.
أعيدي JSON فقط — مصفوفة من النصوص بنفس ترتيب المنتجات.

المنتجات:
{json.dumps(items, ensure_ascii=False)}
"""

    response = await llm.ainvoke([
        SystemMessage(content=AR_SYSTEM_PROMPT),
        HumanMessage(content=prompt)
    ])

    match = re.search(r"\[.*\]", response.content, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    # Fallback: return empty strings so the rest of the output isn't lost
    return ["" for _ in recommendations]


def generate_arabic_copy_sync(recommendations: list[dict], stage: str) -> list[str]:
    """Synchronous wrapper for environments that can't use asyncio.run()."""
    import asyncio
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If already in an async context (e.g. Streamlit), use nest_asyncio
            import nest_asyncio
            nest_asyncio.apply()
            return loop.run_until_complete(generate_arabic_copy(recommendations, stage))
        return loop.run_until_complete(generate_arabic_copy(recommendations, stage))
    except Exception:
        return asyncio.run(generate_arabic_copy(recommendations, stage))
