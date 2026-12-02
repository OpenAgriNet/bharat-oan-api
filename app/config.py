import os
from pathlib import Path
from typing import List, Optional
import httpx
from pydantic_settings import BaseSettings
from pydantic import SecretStr
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    # Core Application Settings
    app_name: str = "Bharatvistaar AI API"
    environment: str = os.getenv("ENVIRONMENT", "production")
    debug: bool = False
    base_dir: Path = Path(__file__).resolve().parent.parent
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    timezone: str = "Asia/Kolkata"

    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    api_prefix: str = "/api"
    rate_limit_requests_per_minute: int = 1000

    # Security Settings
    allowed_origins: List[str] = os.getenv("ALLOWED_ORIGINS", "*").split(",")
    allowed_credentials: bool = True
    allowed_methods: List[str] = ["*"]
    allowed_headers: List[str] = ["*"]

    # JWT Configuration
    jwt_algorithm: str = "RS256"
    jwt_public_key_path: str = os.getenv("JWT_PUBLIC_KEY_PATH", "jwt_public_key.pem")
    jwt_private_key_path: Optional[str] = os.getenv("JWT_PRIVATE_KEY_PATH")
    jwt_expiry_minutes: int = int(os.getenv("JWT_EXPIRY_MINUTES", "15"))

    # API Key Auth Configuration
    api_key_auth_token: Optional[str] = os.getenv("API_KEY_AUTH_TOKEN")
    api_key_auth_token_prefix: str = os.getenv("API_KEY_AUTH_TOKEN_PREFIX", "API_KEY_AUTH_TOKEN_")

    # Play Integrity Auth Configuration
    play_integrity_package_name: Optional[str] = os.getenv("PLAY_INTEGRITY_PACKAGE_NAME")
    play_integrity_service_account_file: Optional[str] = os.getenv("PLAY_INTEGRITY_SERVICE_ACCOUNT_FILE")
    play_integrity_service_account_base_path: Optional[str] = os.getenv("PLAY_INTEGRITY_SERVICE_ACCOUNT_BASE_PATH")
    play_integrity_package_name_prefix: str = os.getenv("PLAY_INTEGRITY_PACKAGE_NAME_PREFIX", "PLAY_INTEGRITY_PACKAGE_NAME_")
    play_integrity_private_key_prefix: str = os.getenv("PLAY_INTEGRITY_PRIVATE_KEY_PREFIX", "PLAY_INTEGRITY_PRIVATE_KEY_")
    play_integrity_freshness_seconds: int = int(os.getenv("PLAY_INTEGRITY_FRESHNESS_SECONDS", "120"))
    play_integrity_default_name: str = os.getenv("PLAY_INTEGRITY_DEFAULT_NAME", "android_user")
    play_integrity_default_role: str = os.getenv("PLAY_INTEGRITY_DEFAULT_ROLE", "public")
    play_integrity_default_metadata: str = os.getenv("PLAY_INTEGRITY_DEFAULT_METADATA", "")

    # Worker Settings
    uvicorn_workers: int = os.cpu_count() or 1

    # Redis Settings
    redis_host: str = os.getenv("REDIS_HOST", "localhost")
    redis_port: int = int(os.getenv("REDIS_PORT", "6379"))
    redis_db: int = int(os.getenv("REDIS_DB", "0"))
    redis_key_prefix: str = os.getenv("REDIS_KEY_PREFIX", "sva-cache-")
    redis_socket_connect_timeout: int = int(os.getenv("REDIS_SOCKET_CONNECT_TIMEOUT", "10"))
    redis_socket_timeout: int = int(os.getenv("REDIS_SOCKET_TIMEOUT", "10"))
    redis_max_connections: int = int(os.getenv("REDIS_MAX_CONNECTIONS", "100"))
    redis_retry_on_timeout: bool = os.getenv("REDIS_RETRY_ON_TIMEOUT", "true").strip().lower() in ("1", "true", "yes", "on")

    # Master Catalog snapshot key (unprefixed, written by docs-pipeline). When set,
    # this exact Redis key is read; otherwise it defaults to master-catalog:<tier>:snapshot.
    master_catalog_redis_key: str = os.getenv("MASTER_CATALOG_REDIS_KEY", "")
    # Optional separate Redis for the docs-pipeline scheme catalogue (as in voice-oan-api); empty = the main Redis.
    master_catalog_redis_host: str = os.getenv("MASTER_CATALOG_REDIS_HOST", "")
    master_catalog_redis_port: str = os.getenv("MASTER_CATALOG_REDIS_PORT", "")
    master_catalog_redis_db: str = os.getenv("MASTER_CATALOG_REDIS_DB", "")
    master_catalog_redis_password: str = os.getenv("MASTER_CATALOG_REDIS_PASSWORD", "")

    # Turns whose tool calls/results are resent to the model. Empty = all kept turns (bh-dev behaviour);
    # 0 = none (question/answer text + session state only).
    history_tool_turns: Optional[int] = (
        int(os.getenv("HISTORY_TOOL_TURNS")) if os.getenv("HISTORY_TOOL_TURNS", "").strip() else None
    )

    # Conversation tokens resent (newest turns, at least HISTORY_MIN_TURNS). Empty = bh-dev's 64k trim.
    history_conversation_tokens: Optional[int] = (
        int(os.getenv("HISTORY_CONVERSATION_TOKENS")) if os.getenv("HISTORY_CONVERSATION_TOKENS", "").strip() else None
    )
    history_min_turns: int = int(os.getenv("HISTORY_MIN_TURNS", "3"))
    # Older turns beyond HISTORY_TOOL_TURNS: "drop" removes their tool calls and results; "stub" keeps the calls
    # and replaces each result with a short placeholder.
    history_old_tool_results: str = os.getenv("HISTORY_OLD_TOOL_RESULTS", "drop").strip().lower()

    # Cache Configuration
    default_cache_ttl: int = 60 * 60 * 24  # 24 hours
    suggestions_cache_ttl: int = 60 * 30    # 30 minutes
    callback_session_ttl_seconds: int = int(os.getenv("CALLBACK_SESSION_TTL_SECONDS", "604800"))
    agristack_callback_api_key: Optional[str] = os.getenv("AGRISTACK_CALLBACK_API_KEY")
    callback_audit_db_url: Optional[str] = os.getenv("CALLBACK_AUDIT_DB_URL")
    callback_audit_table_name: str = os.getenv("CALLBACK_AUDIT_TABLE_NAME", "agristack_callback_audit")

    # Logging Configuration
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # External Service URLs
    ffs_base_url: str = ""
    ffs_esa_key: SecretStr = SecretStr("")
    ffs_esa_iv: SecretStr = SecretStr("")
    ffs_app_version: str = ""

    telemetry_api_url: str = os.getenv("TELEMETRY_API_URL", "https://dev-vistaar.da.gov.in/observability-service/action/data/v3/telemetry")
    telemetry_origin: str = os.getenv("TELEMETRY_ORIGIN", "https://dev-vistaar.da.gov.in")
    telemetry_referer: str = os.getenv("TELEMETRY_REFERER", "https://dev-vistaar.da.gov.in/chat")
    telemetry_channel: Optional[str] = os.getenv("TELEMETRY_CHANNEL")
    telemetry_auth_token: Optional[str] = os.getenv("TELEMETRY_AUTH_TOKEN")
    telemetry_auth_key: Optional[str] = os.getenv("TELEMETRY_AUTH_KEY")
    telemetry_auth_secret: Optional[str] = os.getenv("TELEMETRY_AUTH_SECRET")
    # Which surfaces this process serves. One image; prod runs chat and voice as separate deployments, so each
    # deployment sets its own env (voice: DEFAULT_API_TIMEOUT=20, DEFAULT_API_READ_TIMEOUT=30 as in voice-oan-api).
    chat_route_enabled: bool = os.getenv("CHAT_ROUTE_ENABLED", "true").strip().lower() in ("1", "true", "yes", "on")
    voice_route_enabled: bool = os.getenv("VOICE_ROUTE_ENABLED", "false").strip().lower() in ("1", "true", "yes", "on")
    # Voice (Sarvam calls, POST /v1/chat/completions; app/voice)
    # false = Sarvam may call without a bearer token; a token that is sent is still verified.
    # AUTH_ENABLED is voice-oan-api's name for the same switch; either works.
    voice_auth_enabled: bool = (os.getenv("VOICE_AUTH_ENABLED") or os.getenv("AUTH_ENABLED") or "true").strip().lower() in ("1", "true", "yes")
    # First turn: speak the hold message before the answer.
    voice_hold_message_enabled: bool = os.getenv("VOICE_HOLD_MESSAGE_ENABLED", "true").lower() in ("true", "1", "yes")
    # Any turn: speak the delay message if no answer has started after this many seconds.
    voice_delay_message_enabled: bool = os.getenv("VOICE_DELAY_MESSAGE_ENABLED", "true").lower() in ("true", "1", "yes")
    voice_delay_message_after_seconds: float = float(os.getenv("VOICE_DELAY_MESSAGE_AFTER_SECONDS", "6.0"))
    # How long a call's history is kept in Redis (voice-oan-api: 1 hour).
    voice_history_ttl_seconds: int = int(os.getenv("VOICE_HISTORY_TTL_SECONDS", str(60 * 60)))

    bhashini_api_url: str = ""
    ollama_endpoint_url: Optional[str] = None
    marqo_endpoint_url: Optional[str] = None
    inference_endpoint_url: Optional[str] = None

    # External Service API Keys
    openai_api_key: Optional[str] = None
    sarvam_api_key: Optional[str] = None
    meity_api_key_value: Optional[str] = None
    logfire_token: Optional[str] = None
    bhashini_api_key: str = ""
    langfuse_public_key: Optional[str] = None
    langfuse_secret_key: Optional[str] = None
    langfuse_host: Optional[str] = None
    # Langfuse UI "Env" badge + OTel resource; defaults to app ENVIRONMENT so it matches env: tags in chat traces.
    langfuse_tracing_environment: str = (
        os.getenv("LANGFUSE_TRACING_ENVIRONMENT") or os.getenv("ENVIRONMENT", "production")
    )
    eleven_labs_api_key: str = ""
    inference_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    mapbox_api_token: Optional[str] = None

    # NPSS Configuration
    npss_base_url: Optional[str] = os.getenv("NPSS_BASE_URL")
    npss_username: Optional[str] = os.getenv("NPSS_USERNAME")
    npss_password: Optional[str] = os.getenv("NPSS_PASSWORD")

    # AWS Configuration
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_region: Optional[str] = None
    aws_s3_bucket: Optional[str] = None

    # LLM Configuration
    llm_provider: Optional[str] = None
    llm_model_name: Optional[str] = None
    marqo_index_name: Optional[str] = None
    marqo_pests_diseases_index_name: Optional[str] = None

    # Qdrant vector search (scheme documents)
    qdrant_url: Optional[str] = os.getenv("QDRANT_URL")
    qdrant_api_key: Optional[str] = os.getenv("QDRANT_API_KEY")
    qdrant_collection_name: str = os.getenv("QDRANT_COLLECTION_NAME", "schemes-index")
    qdrant_video_collection_name: str = os.getenv("QDRANT_VIDEO_COLLECTION_NAME", "video_data_collection")

    # HTTP client timeouts for outbound API calls (connect and read; read should be > connect)
    default_api_timeout: float = float(os.getenv("DEFAULT_API_TIMEOUT", 5.0))   # connect timeout (DEFAULT_API_TIMEOUT)
    default_api_read_timeout: float = float(os.getenv("DEFAULT_API_READ_TIMEOUT", 10.0)) # read timeout (DEFAULT_API_READ_TIMEOUT)

    class Config:
        env_file = ".env"
        extra = 'ignore'  # Ignore extra fields from .env

settings = Settings()


def get_default_httpx_timeout() -> httpx.Timeout:
    """Default timeout for outbound API calls. Connect from DEFAULT_API_TIMEOUT, read from DEFAULT_API_READ_TIMEOUT (read > connect)."""
    return httpx.Timeout(settings.default_api_timeout, read=settings.default_api_read_timeout)


# Backward compatibility for modules importing the previous constant.
DEFAULT_HTTP_TIMEOUT = get_default_httpx_timeout()
