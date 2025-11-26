"""
Configuration module for Oracle Spatial Geometry Processor.
Loads settings from environment variables with sensible defaults.
"""
import os
from typing import Optional


class Config:
    """Configuration settings for the application."""
    
    # Oracle Client Configuration
    ORACLE_CLIENT_LIB_DIR: Optional[str] = os.getenv('ORACLE_CLIENT_LIB_DIR')
    
    # Database Connection Settings
    DB_USERNAME: str = os.getenv('DB_USERNAME', '')
    DB_PASSWORD: str = os.getenv('DB_PASSWORD', '')
    DB_HOST: str = os.getenv('DB_HOST', 'localhost')
    DB_PORT: int = int(os.getenv('DB_PORT', '1521'))
    DB_SERVICE_NAME: str = os.getenv('DB_SERVICE_NAME', '')
    DB_SCHEMA: str = os.getenv('DB_SCHEMA', '')
    
    # Table Names
    SOURCE_TABLE: str = os.getenv('SOURCE_TABLE', 'ICMESUYU_HAT')
    PRIMARY_TABLE: str = os.getenv('PRIMARY_TABLE', 'B_ICMESUYU_HAT')
    ARCHIVE_TABLE: str = os.getenv('ARCHIVE_TABLE', 'B_ICMESUYU_HAT_DEL')
    
    # Processing Settings
    BATCH_SIZE: int = int(os.getenv('BATCH_SIZE', '1000'))
    DELETE_CHUNK_SIZE: int = int(os.getenv('DELETE_CHUNK_SIZE', '1000'))
    
    # Logging Settings
    LOG_FILE: str = os.getenv('LOG_FILE', 'geometry_processor.log')
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    
    # Priority Fields for Record Selection
    PRIORITY_FIELDS: list = [
        'CAP', 'CINSI', 'DAIRESI', 'ISIN_ADI', 'YUKLENICI_FIRMA',
        'HAKEDIS_NO', 'IMALAT_TARIHI', 'HAKEDIS_TARIHI',
        'KONTROL_MUH', 'HAT_TIPI'
    ]
    
    @classmethod
    def validate(cls) -> None:
        """Validate required configuration settings."""
        missing = []
        
        if not cls.DB_USERNAME:
            missing.append('DB_USERNAME')
        if not cls.DB_PASSWORD:
            missing.append('DB_PASSWORD')
        if not cls.DB_SERVICE_NAME:
            missing.append('DB_SERVICE_NAME')
        if not cls.DB_SCHEMA:
            missing.append('DB_SCHEMA')
            
        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                "Please set these variables in your .env file or environment."
            )
    
    @classmethod
    def get_full_table_name(cls, table_name: str) -> str:
        """Get fully qualified table name with schema."""
        return f"{cls.DB_SCHEMA}.{table_name}"
