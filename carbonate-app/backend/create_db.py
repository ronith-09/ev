"""
create_db.py
─────────────────────────────────────────────────────────────────
One-shot setup script:
  1. Connects to PostgreSQL as superuser (postgres)
  2. Creates role  carbonate_user
  3. Creates database carbonate_db
  4. Grants all privileges
  5. Calls init_db to create all 6 tables + seed admin

Usage:
    python create_db.py [--pg-password YOUR_POSTGRES_PASSWORD]

Default postgres password tried: "postgres"  (change with --pg-password)
"""
import argparse
import asyncio
import logging
import sys

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
logger = logging.getLogger(__name__)


def create_pg_role_and_db(pg_password: str) -> None:
    """Connect as postgres superuser → create user + DB."""
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password=pg_password,
            dbname="postgres",
            connect_timeout=5,
        )
    except psycopg2.OperationalError as exc:
        logger.error(f"❌  Cannot connect to PostgreSQL: {exc}")
        logger.error("    → Make sure PostgreSQL is running and the password is correct.")
        sys.exit(1)

    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()

    # Create user
    try:
        cur.execute("CREATE USER carbonate_user WITH PASSWORD 'carbonate_pass';")
        logger.info("✅  Role  carbonate_user  created")
    except psycopg2.errors.DuplicateObject:
        logger.info("ℹ️   Role  carbonate_user  already exists")

    # Create database
    try:
        cur.execute("CREATE DATABASE carbonate_db OWNER carbonate_user;")
        logger.info("✅  Database  carbonate_db  created")
    except psycopg2.errors.DuplicateDatabase:
        logger.info("ℹ️   Database  carbonate_db  already exists")

    # Grant privileges
    cur.execute("GRANT ALL PRIVILEGES ON DATABASE carbonate_db TO carbonate_user;")
    logger.info("✅  Privileges granted to carbonate_user")

    cur.close()
    conn.close()


async def run_init_db() -> None:
    """Create tables and seed admin user."""
    from app.db.init_db import main as init_main
    await init_main()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--pg-password", default="postgres",
        help="Password for the 'postgres' superuser (default: 'postgres')"
    )
    args = parser.parse_args()

    logger.info("═" * 55)
    logger.info("  Carbonate DB Setup")
    logger.info("═" * 55)

    # Step 1: create role + database
    create_pg_role_and_db(args.pg_password)

    # Step 2: create tables + seed admin
    logger.info("\nCreating tables and seeding admin …")
    asyncio.run(run_init_db())

    logger.info("\n✅  Setup complete!")
    logger.info("   DB  : carbonate_db")
    logger.info("   User: carbonate_user / carbonate_pass")
    logger.info("   Admin login: admin / admin123")
