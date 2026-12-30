"""12 · llm — connect to the model.

Every model call in the app goes through one place: get_llm(). It returns a
LangChain chat model backed by a LiteLLM *Router* (the litellm SDK, running
in-process — NOT a separate proxy service):

    primary   -> Vertex AI Gemini  (config.LLM_MODEL_NAME)
    fallback  -> Groq              (config.FALLBACK_MODEL_NAME), used only if
                                    the Vertex call errors after num_retries

The app always asks for one logical model ("hr-llm"); the Router decides
what actually serves it. Adding, swapping, or reordering backends is a
change here and in config.py — never in the calling code (agent.py,
guardrails.py).

Why the SDK and not a hosted proxy: with one app there's nothing a separate
gateway service buys that this doesn't — provider-agnostic calls and
automatic failover both live in the Router. It also removes an entire class
of deployment problem (a second Cloud Run service, its IAM binding, and
minting a Google ID token per request). Vertex auth is plain Application
Default Credentials, exactly as a direct Gemini call would use.
"""

# import litellm
# from langchain_litellm import ChatLiteLLMRouter
# from litellm import Router
from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
from hr_assistant import config

_PRIMARY_GROUP = "hr-llm"
_FALLBACK_GROUP = "hr-llm-fallback"

# One Router for the whole process — it holds per-deployment state
# (cooldowns, retry counters). get_llm() is called per guardrail check and
# once per agent build, so a fresh Router each call would throw that away.
# _router: "Router | None" = None
# from langchain_ollama import ChatOllama
# llm = ChatOllama(model="llama3.2", base_url="http://localhost:11434")
from langchain.chat_models.base import init_chat_model
from langchain.chat_models import init_chat_model
import os

def get_llm():
    """
        The app's chat model: Gemini primary, Groq fallback, one retry policy.
        A LangChain chat model (supports tool calling and structured output), so
        agent.py and guardrails.py use it unchanged. temperature=0 is set once
        here — the single source of truth for both backends.
    """
    # return 
    # return ChatGroq(model="gemma2-9b-it",api_key=os.getenv("GROQ_API_KEY"))
# llm
    return ChatGoogleGenerativeAI(model=config.LLM_MODEL_NAME,vertexai=False, project=config.PROJECT_ID,location=config.LOCATION,temperature=0)
#    return ChatLiteLLMRouter(router=_get_router(), model_name=_PRIMARY_GROUP, temperature=0)

    # llm = init_chat_model(
    #     model="llama3.2",
    #     model_provider="ollama",
    #     base_url="http://localhost:11434"
    # )
    # print(llm.invoke("what is llm").content)
    # return llm