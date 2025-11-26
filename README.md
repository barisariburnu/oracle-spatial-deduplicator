# Oracle Spatial Geometry Deduplicator

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Oracle](https://img.shields.io/badge/database-Oracle%20Spatial-red.svg)](https://www.oracle.com/database/spatial/)

A Python application for detecting and managing geometrically identical records in Oracle Spatial databases. This tool intelligently identifies duplicate spatial features, prioritizes records based on data completeness, and organizes them into appropriate tables for data quality management.

## Features

- **🔍 Automated Duplicate Detection**: Uses Oracle Spatial's `SDO_EQUAL` function to identify geometrically identical records
- **📊 Smart Prioritization**: Automatically selects the most complete record based on configurable field priorities
- **⚙️ Configurable**: Environment-based configuration for flexibility across different environments
- **📝 Comprehensive Logging**: Structured logging with both console and file outputs for debugging and monitoring
- **🚀 Batch Processing**: Efficient handling of large datasets with configurable batch sizes
- **🔄 Automated Cleanup**: Automatically removes processed records from source table
- **🛡️ Error Handling**: Robust error handling and detailed error reporting

## Use Cases

This tool is particularly useful for:
- Water infrastructure data management (drinking water pipelines, sewerage systems)
- GIS data quality assurance
- Spatial database deduplication
- Infrastructure asset management
- Any scenario requiring spatial duplicate detection and management

## Prerequisites

- **Python**: 3.8 or higher
- **Oracle Instant Client**: 19c or higher (23.5 recommended)
- **Oracle Database**: With Spatial features enabled
- **Required Python Packages**: Listed in `requirements.txt`

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/barisariburnu/oracle-spatial-deduplicator.git
cd oracle-spatial-deduplicator
```

### 2. Install Oracle Instant Client

Download and extract Oracle Instant Client:

**Windows:**
```bash
# Download from Oracle website and extract to:
# Example: D:\instantclient_23_5
```

**Linux:**
```bash
# Download and extract
wget https://download.oracle.com/otn_software/linux/instantclient/...
unzip instantclient-basic-linux.x64-*.zip
sudo mv instantclient_*_* /opt/oracle/instantclient
```

**macOS:**
```bash
# Using Homebrew
brew tap InstantClientTap/instantclient
brew install instantclient-basic
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file and edit it with your configuration:

```bash
cp .env.example .env
```

Edit `.env` with your database credentials and settings:

```ini
# Database Connection
DB_USERNAME=your_username
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=1521
DB_SERVICE_NAME=your_service
DB_SCHEMA=your_schema

# Oracle Client (optional if in system PATH)
ORACLE_CLIENT_LIB_DIR=D:\instantclient_23_5

# Table Names (customize if needed)
SOURCE_TABLE=ICMESUYU_HAT
PRIMARY_TABLE=B_ICMESUYU_HAT
ARCHIVE_TABLE=B_ICMESUYU_HAT_DEL

# Processing Settings (optional, defaults shown)
BATCH_SIZE=1000
DELETE_CHUNK_SIZE=1000
LOG_FILE=geometry_processor.log
LOG_LEVEL=INFO
```

## Database Requirements

### Required Tables

The application expects three Oracle tables with spatial features:

1. **Source Table** (default: `ICMESUYU_HAT`)
   - Contains records to be processed
   - Must have `SDO_GEOMETRY` column named `GEOMETRY`

2. **Primary Table** (default: `B_ICMESUYU_HAT`)
   - Destination for primary (most complete) records
   - Same structure as source table

3. **Archive Table** (default: `B_ICMESUYU_HAT_DEL`)
   - Archive for duplicate records
   - Same structure as source table plus:
     - `SILINME_NEDENI` (deletion reason)
     - `KESISEN_HAT_ID` (matching record ID)

### Table Structure Example

```sql
CREATE TABLE ICMESUYU_HAT (
    ID NUMBER PRIMARY KEY,
    GEOMETRY SDO_GEOMETRY,
    CAP VARCHAR2(50),
    CINSI VARCHAR2(100),
    DAIRESI VARCHAR2(100),
    ISIN_ADI VARCHAR2(200),
    YUKLENICI_FIRMA VARCHAR2(200),
    HAKEDIS_NO VARCHAR2(50),
    IMALAT_TARIHI DATE,
    HAKEDIS_TARIHI DATE,
    KONTROL_MUH VARCHAR2(100),
    HAT_TIPI VARCHAR2(50),
    -- ... other fields
    ACTIVE NUMBER(1),
    CREATEBY_ID NUMBER,
    CREATE_TIME TIMESTAMP,
    MODIFIEDBY_ID NUMBER,
    MODIFY_TIME TIMESTAMP
);

-- Spatial index (required)
CREATE INDEX icmesuyu_hat_spidx ON ICMESUYU_HAT(GEOMETRY)
    INDEXTYPE IS MDSYS.SPATIAL_INDEX;

-- Spatial metadata (required)
INSERT INTO USER_SDO_GEOM_METADATA VALUES (
    'ICMESUYU_HAT',
    'GEOMETRY',
    SDO_DIM_ARRAY(
        SDO_DIM_ELEMENT('X', -180, 180, 0.005),
        SDO_DIM_ELEMENT('Y', -90, 90, 0.005)
    ),
    4326  -- WGS84 SRID
);
COMMIT;
```

## Usage

### Basic Usage

```bash
python app.py
```

### Understanding the Process

The application performs the following steps:

1. **Verification**: Checks spatial database configuration (indexes, metadata)
2. **Batch Processing**: Processes records in configurable batches
3. **Duplicate Detection**: Uses `SDO_EQUAL` to find geometrically identical records
4. **Prioritization**: Scores records based on field completeness
5. **Organization**:
   - Most complete record → Primary table
   - Duplicates → Archive table (with reference to primary)
6. **Cleanup**: Removes processed records from source table
7. **Logging**: Generates detailed logs for monitoring and debugging

### Record Prioritization

Records are scored based on the completeness of these fields:
- `CAP` (Diameter)
- `CINSI` (Type)
- `DAIRESI` (Department)
- `ISIN_ADI` (Work Name)
- `YUKLENICI_FIRMA` (Contractor)
- `HAKEDIS_NO` (Payment Number)
- `IMALAT_TARIHI` (Construction Date)
- `HAKEDIS_TARIHI` (Payment Date)
- `KONTROL_MUH` (Control Engineer)
- `HAT_TIPI` (Line Type)

The record with the most filled fields is selected as the primary record.

## Configuration Options

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DB_USERNAME` | ✅ | - | Database username |
| `DB_PASSWORD` | ✅ | - | Database password |
| `DB_HOST` | ❌ | `localhost` | Database host |
| `DB_PORT` | ❌ | `1521` | Database port |
| `DB_SERVICE_NAME` | ✅ | - | Oracle service name |
| `DB_SCHEMA` | ✅ | - | Schema containing tables |
| `ORACLE_CLIENT_LIB_DIR` | ❌ | - | Path to Oracle Instant Client |
| `SOURCE_TABLE` | ❌ | `ICMESUYU_HAT` | Source table name |
| `PRIMARY_TABLE` | ❌ | `B_ICMESUYU_HAT` | Primary table name |
| `ARCHIVE_TABLE` | ❌ | `B_ICMESUYU_HAT_DEL` | Archive table name |
| `BATCH_SIZE` | ❌ | `1000` | Records per batch |
| `DELETE_CHUNK_SIZE` | ❌ | `1000` | Delete operation chunk size |
| `LOG_FILE` | ❌ | `geometry_processor.log` | Log file name |
| `LOG_LEVEL` | ❌ | `INFO` | Logging level |

## Logging

The application provides two levels of logging:

### Console Output (INFO level)
- Operation status and progress
- Summary information
- Critical errors

### File Output (DEBUG level)
- Detailed operation logs in `geometry_processor.log`
- Record-level details
- Complete error tracebacks
- Processing metrics

Example log entry:
```
2025-11-26 10:30:45 - INFO - Starting geometry processing
{
  "start_time": "2025-11-26T10:30:45.123456"
}
```

## Performance Considerations

- **Batch Processing**: Default batch size of 1000 records, adjustable via `BATCH_SIZE`
- **Spatial Indexes**: Verified before processing for optimal performance
- **Bulk Operations**: Used for efficient database interactions
- **Progress Tracking**: Real-time percentage progress for long operations

## Security Notes

⚠️ **Important Security Practices:**

1. **Never commit `.env` files** to version control
2. Store credentials securely (consider using secrets management)
3. Use read/write permissions only on required tables
4. Ensure spatial index access privileges are granted
5. Run with minimum required database privileges

## Troubleshooting

### Common Issues

**Database Connection Failed**
```
Check DB_USERNAME, DB_PASSWORD, DB_HOST, DB_PORT, and DB_SERVICE_NAME in .env
```

**Spatial Index Not Found**
```
Verify spatial indexes exist on all three tables using:
SELECT index_name, table_name FROM user_indexes WHERE index_type = 'DOMAIN';
```

**Oracle Client Error**
```
Set ORACLE_CLIENT_LIB_DIR to the correct path, or add Oracle client to system PATH
```

**No Records Processed**
```
Verify source table has records and user has SELECT permission
```

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## License

This project is licensed under the GNU General Public License v3.0 - see the [LICENSE](LICENSE) file for details.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for a list of changes and version history.

## Support

For issues, questions, or contributions:
- 📧 Email: barisariburnu@gmail.com
- 🐛 Issues: [GitHub Issues](https://github.com/barisariburnu/oracle-spatial-deduplicator/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/barisariburnu/oracle-spatial-deduplicator/discussions)

## Author

**Barış Arıburnu**
- GitHub: [@barisariburnu](https://github.com/barisariburnu)
- Email: barisariburnu@gmail.com

## Acknowledgments

- Oracle Spatial for powerful spatial operations
- The Python `oracledb` team for the excellent database driver
- All contributors who help improve this project

---

Made with ❤️ for better spatial data management