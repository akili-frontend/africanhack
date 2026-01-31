"""
Configuration settings for Africa Commerce Platform
Optimized for Tanzania market with TZS currency
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # App Settings
    APP_NAME: str = "Africa Commerce Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Africa's Talking Credentials
    AT_USERNAME: str = "sandbox"
    AT_API_KEY: str = "your_api_key_here"
    AT_SHORTCODE: str = "12345"
    AT_SENDER_ID: Optional[str] = None
    
    # OpenAI Settings
    OPENAI_API_KEY: str = "your_openai_key_here"
    OPENAI_MODEL: str = "gpt-4o-mini"
    
    # Currency Settings (Tanzania)
    DEFAULT_CURRENCY: str = "TZS"
    CURRENCY_SYMBOL: str = "TSh"
    
    # Incentive Thresholds (in TZS)
    FIRST_TIME_BONUS: int = 500  # TZS airtime for first purchase
    BULK_PURCHASE_THRESHOLD: int = 5  # Minimum items for bulk bonus
    BULK_PURCHASE_BONUS: int = 1000  # TZS airtime for bulk
    EXPENSIVE_ITEM_THRESHOLD: int = 50000  # Single item price threshold
    EXPENSIVE_ITEM_BONUS: int = 1500  # TZS airtime for expensive item
    HIGH_VALUE_ORDER_THRESHOLD: int = 100000  # Total cart threshold
    HIGH_VALUE_ORDER_BONUS: int = 2500  # TZS airtime for high-value
    
    # Fraud Control Limits
    MAX_DAILY_AIRTIME_PER_CUSTOMER: int = 5000  # TZS per day
    MAX_DAILY_ORDERS_PER_CUSTOMER: int = 10
    MAX_INCENTIVES_PER_DAY: int = 3
    
    # Marketing Settings
    RECOMMENDATION_DELAY_MINUTES: int = 30
    MAX_RECOMMENDATIONS_PER_MESSAGE: int = 3
    
    # USSD Settings
    USSD_SERVICE_CODE: str = "*123#"
    USSD_SESSION_TIMEOUT_SECONDS: int = 180
    
    # Mobile Money Providers (Tanzania)
    SUPPORTED_PAYMENT_METHODS: list = ["MPESA", "TIGOPESA", "AIRTELMONEY", "HALOPESA"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
