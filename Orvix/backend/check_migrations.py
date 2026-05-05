import sys
from alembic.config import Config
from alembic import script, migration
from sqlalchemy import create_engine
from config import settings

def main():
    try:
        # Require synchronous engine for Alembic API
        sync_url = settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")
        engine = create_engine(sync_url)
        
        alembic_cfg = Config("alembic.ini")
        script_ = script.ScriptDirectory.from_config(alembic_cfg)
        
        with engine.begin() as conn:
            context = migration.MigrationContext.configure(conn)
            current_rev = context.get_current_revision()
            head_rev = script_.get_current_head()
            
            if current_rev != head_rev:
                print(f"❌ ERROR: Database is not fully migrated! Current: {current_rev}, Head: {head_rev}")
                print("Run 'alembic upgrade head' before starting the application.")
                sys.exit(1)
            else:
                print(f"✅ Database is fully migrated to head revision: {head_rev}")
                sys.exit(0)
    except Exception as e:
        print(f"❌ ERROR: Failed to check database migrations: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
