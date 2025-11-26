# Quick Start Guide

This guide will help you get started with Oracle Spatial Geometry Deduplicator in just a few minutes.

## Prerequisites Checklist

- [ ] Python 3.8 or higher installed
- [ ] Oracle Instant Client installed
- [ ] Oracle database with Spatial features
- [ ] Database connection details ready

## 5-Minute Setup

### Step 1: Clone the Repository (1 min)

```bash
git clone https://github.com/barisariburnu/oracle-spatial-deduplicator.git
cd oracle-spatial-deduplicator
```

### Step 2: Install Dependencies (1 min)

```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment (2 min)

1. Copy the example configuration:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your details:
   ```ini
   # Minimum required configuration
   DB_USERNAME=your_username
   DB_PASSWORD=your_password
   DB_HOST=your_host
   DB_SERVICE_NAME=your_service
   DB_SCHEMA=your_schema
   
   # Optional: Only if Oracle client is not in PATH
   ORACLE_CLIENT_LIB_DIR=D:\instantclient_23_5
   ```

### Step 4: Run the Application (1 min)

```bash
python app.py
```

That's it! 🎉

## What Happens Next?

The application will:

1. ✅ Connect to your Oracle database
2. ✅ Verify spatial indexes exist
3. ✅ Process records in batches
4. ✅ Identify duplicate geometries
5. ✅ Organize records by data completeness
6. ✅ Generate detailed logs

## Expected Output

```
2025-11-26 10:30:00 - INFO - Attempting database connection
2025-11-26 10:30:01 - INFO - Database connection successful
2025-11-26 10:30:01 - INFO - Spatial configuration status
2025-11-26 10:30:01 - INFO - Total record count retrieved
2025-11-26 10:30:02 - INFO - Batch processing complete
2025-11-26 10:30:05 - INFO - Geometry processing complete
```

## Verify Results

Check your tables:

```sql
-- Check primary table
SELECT COUNT(*) FROM your_schema.B_ICMESUYU_HAT;

-- Check archive table
SELECT COUNT(*) FROM your_schema.B_ICMESUYU_HAT_DEL;

-- View duplicates with their primary record
SELECT 
    ID,
    KESISEN_HAT_ID as PRIMARY_ID,
    SILINME_NEDENI as REASON
FROM your_schema.B_ICMESUYU_HAT_DEL;
```

## Customize Configuration

Want to customize? Edit `.env`:

```ini
# Change table names
SOURCE_TABLE=YOUR_SOURCE_TABLE
PRIMARY_TABLE=YOUR_PRIMARY_TABLE
ARCHIVE_TABLE=YOUR_ARCHIVE_TABLE

# Adjust processing
BATCH_SIZE=500        # Process 500 records at a time
LOG_LEVEL=DEBUG       # More detailed logging
```

## Troubleshooting

**Connection Failed?**
- Check your database credentials
- Verify network connectivity
- Ensure Oracle service is running

**No Spatial Indexes Found?**
- Run: `SELECT * FROM user_sdo_geom_metadata;`
- Verify spatial indexes exist on all tables

**Oracle Client Error?**
- Set `ORACLE_CLIENT_LIB_DIR` in `.env`
- Download Oracle Instant Client if not installed

## Next Steps

- 📖 Read the full [README](README.md) for detailed documentation
- 🤝 Check [CONTRIBUTING](CONTRIBUTING.md) to contribute
- 📋 Review [CHANGELOG](CHANGELOG.md) for version history
- 🐛 Report issues on [GitHub](https://github.com/barisariburnu/oracle-spatial-deduplicator/issues)

## Need Help?

- 📧 Email: barisariburnu@gmail.com
- 💬 GitHub Discussions: [Ask Questions](https://github.com/barisariburnu/oracle-spatial-deduplicator/discussions)
- 🐛 Bug Reports: [Create Issue](https://github.com/barisariburnu/oracle-spatial-deduplicator/issues/new/choose)

---

**Happy Deduplicating!** 🚀
