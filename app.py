import oracledb
import logging
import os
from typing import List, Dict, Optional
from datetime import datetime
import traceback
import json
from dotenv import load_dotenv
from config import Config

# Load environment variables from .env file
load_dotenv()


class CustomAdapter(logging.LoggerAdapter):
    """Custom logging adapter to support structured logging with details."""
    
    def process(self, msg, kwargs):
        extra = kwargs.get('extra', {})
        if 'details' not in extra:
            extra['details'] = '{}'
        kwargs['extra'] = extra
        return msg, kwargs


class GeometryProcessor:
    """
    Processes geometrically overlapping records in Oracle Spatial databases.
    
    This processor identifies identical geometries using Oracle Spatial's SDO_EQUAL,
    prioritizes records based on data completeness, and organizes them into
    primary and archive tables.
    """
    
    def __init__(self, connection_params: Dict[str, str], config: Optional[Config] = None):
        """
        Initialize the GeometryProcessor.
        
        Args:
            connection_params: Database connection parameters (username, password, dsn)
            config: Configuration object (defaults to Config class if not provided)
        """
        self.connection_params = connection_params
        self.config = config or Config
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.LoggerAdapter:
        """Set up structured logging with console and file handlers."""
        logger = logging.getLogger('GeometryProcessor')
        logger.setLevel(getattr(logging, self.config.LOG_LEVEL.upper(), logging.INFO))
        
        # Clear existing handlers
        logger.handlers = []
        
        # Console Handler - Simple format
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
        
        # File Handler - Detailed format
        file_handler = logging.FileHandler(self.config.LOG_FILE)
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s\n%(details)s\n'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
        
        return CustomAdapter(logger, {})

    def _log_message(self, level: int, message: str, details: dict = None):
        """
        Structured logging helper method.
        
        Args:
            level: Logging level (e.g., logging.INFO)
            message: Log message
            details: Additional details to log (will be JSON formatted)
        """
        if details is None:
            details = {}
        self.logger.log(level, message, extra={
            'details': json.dumps(details, default=str, indent=2)
        })
    
    def _get_connection(self) -> oracledb.Connection:
        """Establish database connection."""
        self._log_message(logging.INFO, "Attempting database connection", {
            "username": self.connection_params['username'],
            "host": self.config.DB_HOST,
            "service": self.config.DB_SERVICE_NAME
        })
        
        try:
            connection = oracledb.connect(
                user=self.connection_params['username'],
                password=self.connection_params['password'],
                dsn=self.connection_params['dsn']
            )
            self._log_message(logging.INFO, "Database connection successful", {
                "version": connection.version
            })
            return connection
        except Exception as e:
            self._log_message(logging.ERROR, "Database connection failed", {
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            raise

    def _verify_spatial_indexes(self, connection: oracledb.Connection) -> bool:
        """
        Verify the existence and status of spatial indexes.
        
        Args:
            connection: Active database connection
            
        Returns:
            True if all required spatial indexes and metadata exist, False otherwise
        """
        try:
            tables = [self.config.SOURCE_TABLE, self.config.PRIMARY_TABLE, self.config.ARCHIVE_TABLE]
            
            with connection.cursor() as cursor:
                # Check table existence
                placeholders = ','.join([f":{i+1}" for i in range(len(tables))])
                cursor.execute(f"""
                    SELECT table_name 
                    FROM user_tables 
                    WHERE table_name IN ({placeholders})
                """, tables)
                existing_tables = [t[0] for t in cursor.fetchall()]
                
                if len(existing_tables) < 3:
                    self._log_message(logging.ERROR, "Required tables missing", {
                        "existing_tables": existing_tables,
                        "required_tables": tables
                    })
                    return False

                # Check spatial indexes
                cursor.execute(f"""
                    SELECT table_name, index_name 
                    FROM user_indexes 
                    WHERE table_name IN ({placeholders})
                    AND index_type = 'DOMAIN'
                """, tables)
                indexes = cursor.fetchall()
                
                # Check metadata
                cursor.execute(f"""
                    SELECT table_name, column_name 
                    FROM user_sdo_geom_metadata
                    WHERE table_name IN ({placeholders})
                """, tables)
                metadata = cursor.fetchall()
                
                self._log_message(logging.INFO, "Spatial configuration status", {
                    "indexes": [{"table_name": idx[0], "index_name": idx[1]} for idx in indexes],
                    "metadata": [{"table_name": meta[0], "column_name": meta[1]} for meta in metadata]
                })
                
                if not indexes:
                    self._log_message(logging.ERROR, "No spatial indexes found")
                    return False
                    
                if not metadata:
                    self._log_message(logging.ERROR, "No spatial metadata found")
                    return False
                
                return True
                
        except Exception as e:
            self._log_message(logging.ERROR, "Spatial index verification failed", {
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            raise

    def _get_priority_score(self, record: Dict) -> int:
        """
        Calculate priority score for a record based on field completeness.
        
        Args:
            record: Record dictionary
            
        Returns:
            Priority score (higher is better)
        """
        filled_fields = []
        score = 0
        
        for field in self.config.PRIORITY_FIELDS:
            if record.get(field) is not None and str(record.get(field)).strip():
                score += 1
                filled_fields.append(field)
        
        self._log_message(logging.DEBUG, f"Priority score calculated - Record ID: {record.get('ID')}", {
            "record_id": record.get('ID'),
            "score": score,
            "filled_fields": filled_fields,
            "total_fields": len(self.config.PRIORITY_FIELDS)
        })
        
        return score

    def _insert_into_primary_table(self, record: Dict, connection: oracledb.Connection) -> None:
        """
        Insert record into primary table.
        
        Args:
            record: Record dictionary
            connection: Active database connection
        """
        try:
            table_name = self.config.get_full_table_name(self.config.PRIMARY_TABLE)
            insert_query = f"""
            INSERT INTO {table_name} (
                ID, ACTIVE, CREATEBY_ID, IS_DEFAULT, MODIFIEDBY_ID, VERSION,
                ACIKLAMA, ALT_BOLGE_NO, AMBAR_KODU, CAP, CINSI, DAIRESI,
                FROM_ENTITY, FROM_ID, GEOMETRY, HAKEDIS_NO, HAKEDIS_TARIHI,
                HAT_TIPI, HATTIN_DURUMU, IMALAT_TARIHI, ISIN_ADI, KONTROL_MUH,
                OPERATOR_ADI, OPERATOR_TARIHI, SOKAK, SURVEYAN_DEFTERI,
                TO_ENTITY, TO_ID, UZUNLUK, YUKLENICI_FIRMA, ZONU,
                SURVEYAN_DEFTERI_NO, KLASOR_SIRA_NO, ID1, CREATE_TIME,
                MODIFY_TIME, ILCE, MAHALLE
            ) VALUES (
                :1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13,
                :14, :15, :16, :17, :18, :19, :20, :21, :22, :23, :24,
                :25, :26, :27, :28, :29, :30, :31, :32, :33, :34, :35,
                :36, :37, :38
            )
            """
            
            with connection.cursor() as cursor:
                values = [record.get(field) for field in [
                    'ID', 'ACTIVE', 'CREATEBY_ID', 'IS_DEFAULT', 'MODIFIEDBY_ID',
                    'VERSION', 'ACIKLAMA', 'ALT_BOLGE_NO', 'AMBAR_KODU', 'CAP',
                    'CINSI', 'DAIRESI', 'FROM_ENTITY', 'FROM_ID', 'GEOMETRY',
                    'HAKEDIS_NO', 'HAKEDIS_TARIHI', 'HAT_TIPI', 'HATTIN_DURUMU',
                    'IMALAT_TARIHI', 'ISIN_ADI', 'KONTROL_MUH', 'OPERATOR_ADI',
                    'OPERATOR_TARIHI', 'SOKAK', 'SURVEYAN_DEFTERI', 'TO_ENTITY',
                    'TO_ID', 'UZUNLUK', 'YUKLENICI_FIRMA', 'ZONU',
                    'SURVEYAN_DEFTERI_NO', 'KLASOR_SIRA_NO', 'ID1', 'CREATE_TIME',
                    'MODIFY_TIME', 'ILCE', 'MAHALLE'
                ]]
                
                cursor.execute(insert_query, values)
                connection.commit()
                
                self._log_message(logging.INFO, f"Record inserted into {self.config.PRIMARY_TABLE} - ID: {record['ID']}")
                
        except Exception as e:
            self._log_message(logging.ERROR, f"Failed to insert into {self.config.PRIMARY_TABLE} - ID: {record['ID']}", {
                "record_id": record['ID'],
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            raise

    def _insert_into_archive_table(self, record: Dict, primary_record_id: int, connection: oracledb.Connection) -> None:
        """
        Insert duplicate record into archive table.
        
        Args:
            record: Record dictionary
            primary_record_id: ID of the primary record this duplicates
            connection: Active database connection
        """
        try:
            table_name = self.config.get_full_table_name(self.config.ARCHIVE_TABLE)
            insert_query = f"""
            INSERT INTO {table_name} (
                ID, ACTIVE, CREATEBY_ID, IS_DEFAULT, MODIFIEDBY_ID, VERSION,
                ACIKLAMA, ALT_BOLGE_NO, AMBAR_KODU, CAP, CINSI, DAIRESI,
                FROM_ENTITY, FROM_ID, GEOMETRY, HAKEDIS_NO, HAKEDIS_TARIHI,
                HAT_TIPI, HATTIN_DURUMU, IMALAT_TARIHI, ISIN_ADI, KONTROL_MUH,
                OPERATOR_ADI, OPERATOR_TARIHI, SOKAK, SURVEYAN_DEFTERI,
                TO_ENTITY, TO_ID, UZUNLUK, YUKLENICI_FIRMA, ZONU,
                SURVEYAN_DEFTERI_NO, KLASOR_SIRA_NO, ID1, CREATE_TIME,
                MODIFY_TIME, ILCE, MAHALLE, SILINME_NEDENI, KESISEN_HAT_ID
            ) VALUES (
                :1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13,
                :14, :15, :16, :17, :18, :19, :20, :21, :22, :23, :24,
                :25, :26, :27, :28, :29, :30, :31, :32, :33, :34, :35,
                :36, :37, :38, :39, :40
            )
            """
            
            with connection.cursor() as cursor:
                values = [record.get(field) for field in [
                    'ID', 'ACTIVE', 'CREATEBY_ID', 'IS_DEFAULT', 'MODIFIEDBY_ID',
                    'VERSION', 'ACIKLAMA', 'ALT_BOLGE_NO', 'AMBAR_KODU', 'CAP',
                    'CINSI', 'DAIRESI', 'FROM_ENTITY', 'FROM_ID', 'GEOMETRY',
                    'HAKEDIS_NO', 'HAKEDIS_TARIHI', 'HAT_TIPI', 'HATTIN_DURUMU',
                    'IMALAT_TARIHI', 'ISIN_ADI', 'KONTROL_MUH', 'OPERATOR_ADI',
                    'OPERATOR_TARIHI', 'SOKAK', 'SURVEYAN_DEFTERI', 'TO_ENTITY',
                    'TO_ID', 'UZUNLUK', 'YUKLENICI_FIRMA', 'ZONU',
                    'SURVEYAN_DEFTERI_NO', 'KLASOR_SIRA_NO', 'ID1', 'CREATE_TIME',
                    'MODIFY_TIME', 'ILCE', 'MAHALLE'
                ]]
                values.extend(['GEOMETRY_EQUAL', primary_record_id])
                
                cursor.execute(insert_query, values)
                connection.commit()
                
                self._log_message(logging.INFO, 
                    f"Record archived in {self.config.ARCHIVE_TABLE} (ID: {record['ID']}, Matching ID: {primary_record_id})")
                
        except Exception as e:
            self._log_message(logging.ERROR, f"Failed to insert into {self.config.ARCHIVE_TABLE} - ID: {record['ID']}", {
                "record_id": record['ID'],
                "matching_record": primary_record_id,
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            raise

    def _process_group(self, records: List[Dict], connection: oracledb.Connection) -> None:
        """
        Process a group of matching records.
        
        Args:
            records: List of matching record dictionaries
            connection: Active database connection
        """
        try:
            # Sort records by priority score (highest first)
            sorted_records = sorted(records, 
                                key=lambda x: self._get_priority_score(x),
                                reverse=True)
            
            if not sorted_records:
                self._log_message(logging.WARNING, "No records to process")
                return

            # Log group processing start
            self._log_message(logging.DEBUG, "Processing matching group", {
                "group_size": len(sorted_records),
                "record_ids": [r['ID'] for r in sorted_records],
                "selected_record_id": sorted_records[0]['ID']
            })

            # Highest priority record goes to primary table
            primary_record = sorted_records[0]
            self._insert_into_primary_table(primary_record, connection)
            
            # Others go to archive table
            for record in sorted_records[1:]:
                self._insert_into_archive_table(record, primary_record['ID'], connection)

            self._log_message(logging.INFO, "Group processing complete", {
                "selected_record": primary_record['ID'],
                "archived_records": [r['ID'] for r in sorted_records[1:]],
                "matching_relationships": [
                    {"archived_id": r['ID'], "primary_id": primary_record['ID']} 
                    for r in sorted_records[1:]
                ]
            })
            
        except Exception as e:
            self._log_message(logging.ERROR, "Group processing error", {
                "record_ids": [r['ID'] for r in records],
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            raise
    
    def _process_and_cleanup_records(self, connection: oracledb.Connection) -> None:
        """
        Main record processing and cleanup method.
        
        Args:
            connection: Active database connection
        """
        try:
            batch_size = self.config.BATCH_SIZE
            total_processed = 0
            
            source_table = self.config.get_full_table_name(self.config.SOURCE_TABLE)
            
            # Check total record count
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT COUNT(*) FROM {source_table}")
                total_count = cursor.fetchone()[0]
                
                self._log_message(logging.INFO, "Total record count retrieved", {
                    "total_records": total_count
                })
                
                if total_count == 0:
                    self._log_message(logging.INFO, "No records to process")
                    return
            
            while True:
                # Get batch of records to process
                base_query = f"""
                SELECT *
                FROM (
                    SELECT a.*,
                        ROW_NUMBER() OVER (ORDER BY a.ID) as rn
                    FROM {source_table} a
                )
                WHERE rn <= :batch_size
                """
                
                with connection.cursor() as cursor:
                    cursor.execute(base_query, batch_size=batch_size)
                    columns = [col[0] for col in cursor.description if col[0] != 'RN']
                    base_records = []
                    
                    for row in cursor.fetchall():
                        record = {}
                        for i, col in enumerate(cursor.description):
                            if col[0] != 'RN':
                                record[col[0]] = row[i]
                        base_records.append(record)

                if not base_records:
                    self._log_message(logging.INFO, "No more records to process")
                    break

                # Check for matches for each record
                processed_ids = set()
                for base_record in base_records:
                    if base_record['ID'] in processed_ids:
                        continue

                    # Find exact matches using SDO_EQUAL
                    matching_query = f"""
                    SELECT b.*
                    FROM {source_table} b
                    WHERE b.ID != :base_id
                    AND SDO_EQUAL(b.GEOMETRY, :base_geometry) = 'TRUE'
                    """
                    
                    with connection.cursor() as cursor:
                        cursor.execute(matching_query, 
                                    base_id=base_record['ID'],
                                    base_geometry=base_record['GEOMETRY'])
                        matching_records = [dict(zip(columns, row)) 
                                        for row in cursor.fetchall()]

                    if matching_records:
                        # Process matching group
                        matching_group = matching_records + [base_record]
                        self._process_group(matching_group, connection)
                        processed_ids.update(r['ID'] for r in matching_group)
                    else:
                        # No matches, insert directly
                        self._insert_into_primary_table(base_record, connection)
                        processed_ids.add(base_record['ID'])

                # Delete processed records
                if processed_ids:
                    id_list = list(processed_ids)
                    chunk_size = self.config.DELETE_CHUNK_SIZE
                    
                    for i in range(0, len(id_list), chunk_size):
                        chunk = id_list[i:i + chunk_size]
                        with connection.cursor() as cursor:
                            cursor.executemany(
                                f"DELETE FROM {source_table} WHERE ID = :1",
                                [[id_] for id_ in chunk]
                            )
                            connection.commit()

                total_processed += len(processed_ids)
                
                self._log_message(logging.INFO, "Batch processing complete", {
                    "processed_batch": len(processed_ids),
                    "total_processed": total_processed,
                    "progress_percentage": (total_processed / total_count) * 100 if total_count > 0 else 0
                })

        except Exception as e:
            self._log_message(logging.ERROR, "Record processing error", {
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            raise
    
    def process_geometries(self) -> None:
        """Main processing method."""
        connection = None
        start_time = datetime.now()
        
        try:
            self._log_message(logging.INFO, "Starting geometry processing", {
                "start_time": start_time.isoformat()
            })
            
            connection = self._get_connection()
            
            # Verify spatial indexes
            if not self._verify_spatial_indexes(connection):
                raise Exception("Required spatial configuration missing")
            
            # Process and cleanup records
            self._process_and_cleanup_records(connection)
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            self._log_message(logging.INFO, "Geometry processing complete", {
                "duration_seconds": duration
            })
            
        except Exception as e:
            self._log_message(logging.ERROR, "Processing failed", {
                "error": str(e),
                "traceback": traceback.format_exc(),
                "duration": (datetime.now() - start_time).total_seconds()
            })
            raise
        finally:
            if connection:
                connection.close()
                self._log_message(logging.INFO, "Database connection closed")


def main():
    """Main execution function."""
    try:
        # Validate configuration
        Config.validate()
        
        # Initialize Oracle client if library directory is specified
        if Config.ORACLE_CLIENT_LIB_DIR:
            oracledb.init_oracle_client(lib_dir=Config.ORACLE_CLIENT_LIB_DIR)
        
        # Create DSN connection string
        dsn = oracledb.makedsn(
            Config.DB_HOST, 
            Config.DB_PORT, 
            service_name=Config.DB_SERVICE_NAME
        )
        
        connection_params = {
            'username': Config.DB_USERNAME,
            'password': Config.DB_PASSWORD,
            'dsn': dsn
        }
        
        # Initialize and run processor
        processor = GeometryProcessor(connection_params)
        processor.process_geometries()
        
    except ValueError as e:
        print(f"Configuration error: {str(e)}")
        print("\nPlease ensure all required environment variables are set.")
        print("You can copy .env.example to .env and fill in your values.")
        raise
    except Exception as e:
        print(f"Critical error: {str(e)}")
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()