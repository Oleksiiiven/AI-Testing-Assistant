#!/usr/bin/env python3
"""
AI Testing Assistant - Configuration Management
Centralized configuration with environment variable support
"""

import os
from dataclasses import dataclass, field
from typing import List, Optional
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

@dataclass
class ClaudeConfig:
    """Claude AI configuration"""
    api_key: str = field(default_factory=lambda: os.getenv('CLAUDE_API_KEY', ''))
    model: str = field(default_factory=lambda: os.getenv('CLAUDE_MODEL', 'claude-sonnet-4-20250514'))
    max_tokens: int = field(default_factory=lambda: int(os.getenv('CLAUDE_MAX_TOKENS', '8192')))
    temperature: float = field(default_factory=lambda: float(os.getenv('CLAUDE_TEMPERATURE', '0.7')))

    # Fallback models
    fallback_models: List[str] = field(default_factory=lambda: [
        'claude-sonnet-4-20250514',
        'claude-3-5-sonnet-20241022',
        'claude-3-opus-20240229',
        'claude-3-sonnet-20240229'
    ])


@dataclass
class RAGConfig:
    """RAG system configuration"""
    embedding_model: str = field(
        default_factory=lambda: os.getenv('RAG_EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
    )
    vector_db_path: str = field(
        default_factory=lambda: os.getenv('RAG_VECTOR_DB', './milvus_requirements.db')
    )
    chunk_size: int = field(default_factory=lambda: int(os.getenv('RAG_CHUNK_SIZE', '1000')))
    chunk_overlap: int = field(default_factory=lambda: int(os.getenv('RAG_CHUNK_OVERLAP', '200')))
    top_k_results: int = field(default_factory=lambda: int(os.getenv('RAG_TOP_K', '5')))


@dataclass
class PlaywrightConfig:
    """Playwright browser configuration"""
    headless: bool = field(default_factory=lambda: os.getenv('BROWSER_HEADLESS', 'true').lower() == 'true')
    browser_type: str = field(default_factory=lambda: os.getenv('BROWSER_TYPE', 'chromium'))
    viewport_width: int = field(default_factory=lambda: int(os.getenv('VIEWPORT_WIDTH', '1920')))
    viewport_height: int = field(default_factory=lambda: int(os.getenv('VIEWPORT_HEIGHT', '1080')))

    # Timeouts (in milliseconds)
    page_timeout: int = field(default_factory=lambda: int(os.getenv('PAGE_TIMEOUT', '60000')))
    element_timeout: int = field(default_factory=lambda: int(os.getenv('ELEMENT_TIMEOUT', '30000')))
    navigation_timeout: int = field(default_factory=lambda: int(os.getenv('NAV_TIMEOUT', '60000')))

    # Wait times
    initial_wait: int = field(default_factory=lambda: int(os.getenv('INITIAL_WAIT', '8000')))
    element_wait: int = field(default_factory=lambda: int(os.getenv('ELEMENT_WAIT', '15000')))
    action_wait: int = field(default_factory=lambda: int(os.getenv('ACTION_WAIT', '1000')))

    # Recording
    record_video: bool = field(default_factory=lambda: os.getenv('RECORD_VIDEO', 'false').lower() == 'true')
    screenshot_on_failure: bool = field(
        default_factory=lambda: os.getenv('SCREENSHOT_ON_FAILURE', 'true').lower() == 'true'
    )


@dataclass
class TestConfig:
    """Test execution configuration"""
    parallel_execution: bool = field(
        default_factory=lambda: os.getenv('PARALLEL_EXECUTION', 'false').lower() == 'true'
    )
    max_workers: int = field(default_factory=lambda: int(os.getenv('MAX_WORKERS', '4')))
    test_timeout: int = field(default_factory=lambda: int(os.getenv('TEST_TIMEOUT', '300000')))
    retry_on_failure: bool = field(
        default_factory=lambda: os.getenv('RETRY_ON_FAILURE', 'false').lower() == 'true'
    )
    max_retries: int = field(default_factory=lambda: int(os.getenv('MAX_RETRIES', '2')))


@dataclass
class AgentConfig:
    """Agent-specific configuration"""
    requirements_agent_enabled: bool = True
    auth_agent_enabled: bool = True
    discovery_agent_enabled: bool = True
    test_generator_enabled: bool = True
    executor_agent_enabled: bool = True
    reporter_agent_enabled: bool = True

    # Agent-specific settings
    max_discovered_elements: int = field(default_factory=lambda: int(os.getenv('MAX_ELEMENTS', '100')))
    min_test_cases: int = field(default_factory=lambda: int(os.getenv('MIN_TEST_CASES', '10')))
    max_test_cases: int = field(default_factory=lambda: int(os.getenv('MAX_TEST_CASES', '25')))


@dataclass
class StorageConfig:
    """Storage and logging configuration"""
    logs_dir: Path = field(default_factory=lambda: Path(os.getenv('LOGS_DIR', './logs')))
    videos_dir: Path = field(default_factory=lambda: Path(os.getenv('VIDEOS_DIR', './videos')))
    screenshots_dir: Path = field(default_factory=lambda: Path(os.getenv('SCREENSHOTS_DIR', './screenshots')))
    reports_dir: Path = field(default_factory=lambda: Path(os.getenv('REPORTS_DIR', './reports')))

    # Retention
    log_retention_days: int = field(default_factory=lambda: int(os.getenv('LOG_RETENTION', '30')))
    video_retention_days: int = field(default_factory=lambda: int(os.getenv('VIDEO_RETENTION', '7')))


@dataclass
class FlaskConfig:
    """Flask application configuration"""
    host: str = field(default_factory=lambda: os.getenv('FLASK_HOST', '0.0.0.0'))
    port: int = field(default_factory=lambda: int(os.getenv('FLASK_PORT', '5000')))
    debug: bool = field(default_factory=lambda: os.getenv('FLASK_DEBUG', 'false').lower() == 'true')

    # CORS
    cors_origins: List[str] = field(default_factory=lambda: os.getenv('CORS_ORIGINS', '*').split(','))


@dataclass
class AppConfig:
    """Main application configuration"""
    claude: ClaudeConfig = field(default_factory=ClaudeConfig)
    rag: RAGConfig = field(default_factory=RAGConfig)
    playwright: PlaywrightConfig = field(default_factory=PlaywrightConfig)
    test: TestConfig = field(default_factory=TestConfig)
    agent: AgentConfig = field(default_factory=AgentConfig)
    storage: StorageConfig = field(default_factory=StorageConfig)
    flask: FlaskConfig = field(default_factory=FlaskConfig)

    def __post_init__(self):
        """Validate configuration and create directories"""
        self._validate()
        self._create_directories()

    def _validate(self):
        """Validate configuration"""
        if not self.claude.api_key:
            raise ValueError("CLAUDE_API_KEY environment variable is required")

        if self.test.max_workers < 1:
            raise ValueError("MAX_WORKERS must be at least 1")

        if self.rag.chunk_size < 100:
            raise ValueError("RAG_CHUNK_SIZE must be at least 100")

    def _create_directories(self):
        """Create required directories"""
        self.storage.logs_dir.mkdir(parents=True, exist_ok=True)
        self.storage.videos_dir.mkdir(parents=True, exist_ok=True)
        self.storage.screenshots_dir.mkdir(parents=True, exist_ok=True)
        self.storage.reports_dir.mkdir(parents=True, exist_ok=True)

    def to_dict(self) -> dict:
        """Convert configuration to dictionary"""
        return {
            'claude': {
                'model': self.claude.model,
                'max_tokens': self.claude.max_tokens,
                'temperature': self.claude.temperature
            },
            'rag': {
                'embedding_model': self.rag.embedding_model,
                'chunk_size': self.rag.chunk_size,
                'chunk_overlap': self.rag.chunk_overlap,
                'top_k': self.rag.top_k_results
            },
            'playwright': {
                'headless': self.playwright.headless,
                'browser': self.playwright.browser_type,
                'viewport': f"{self.playwright.viewport_width}x{self.playwright.viewport_height}"
            },
            'test': {
                'parallel': self.test.parallel_execution,
                'max_workers': self.test.max_workers,
                'retry_on_failure': self.test.retry_on_failure
            }
        }

    def print_summary(self):
        """Print configuration summary"""
        print("=" * 60)
        print("AI Testing Assistant - Configuration")
        print("=" * 60)
        print(f"\nClaude AI:")
        print(f"  Model: {self.claude.model}")
        print(f"  Max Tokens: {self.claude.max_tokens}")
        print(f"  Temperature: {self.claude.temperature}")

        print(f"\nRAG System:")
        print(f"  Embedding: {self.rag.embedding_model}")
        print(f"  Chunk Size: {self.rag.chunk_size}")
        print(f"  Top K: {self.rag.top_k_results}")

        print(f"\nBrowser:")
        print(f"  Type: {self.playwright.browser_type}")
        print(f"  Headless: {self.playwright.headless}")
        print(f"  Viewport: {self.playwright.viewport_width}x{self.playwright.viewport_height}")

        print(f"\nTest Execution:")
        print(f"  Parallel: {self.test.parallel_execution}")
        print(f"  Max Workers: {self.test.max_workers}")
        print(f"  Retry on Failure: {self.test.retry_on_failure}")

        print(f"\nStorage:")
        print(f"  Logs: {self.storage.logs_dir}")
        print(f"  Videos: {self.storage.videos_dir}")
        print(f"  Screenshots: {self.storage.screenshots_dir}")

        print(f"\nFlask:")
        print(f"  Host: {self.flask.host}")
        print(f"  Port: {self.flask.port}")
        print(f"  Debug: {self.flask.debug}")
        print("=" * 60)


# Singleton instance
_config_instance: Optional[AppConfig] = None


def get_config() -> AppConfig:
    """Get configuration singleton instance"""
    global _config_instance
    if _config_instance is None:
        _config_instance = AppConfig()
    return _config_instance


def reload_config() -> AppConfig:
    """Reload configuration from environment"""
    global _config_instance
    _config_instance = AppConfig()
    return _config_instance


if __name__ == "__main__":
    """Test configuration"""
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "generate":
        print("Use setup.sh or setup.bat to generate .env template")
    else:
        try:
            config = get_config()
            config.print_summary()
        except Exception as e:
            print(f"❌ Configuration error: {str(e)}")
            print("\nMake sure CLAUDE_API_KEY is set in .env file")
