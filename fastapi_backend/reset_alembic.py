"""
Script to reset Alembic migration state.
This will clear the alembic_version table so you can create fresh migrations.
"""
from sqlalchemy import create_engine, text
from core.config import settings

def reset_alembic():
    """Clear the alembic_version table."""
    engine = create_engine(settings.DATABASE_URL)
    
    try:
        with engine.connect() as conn:
            # Check if alembic_version table exists
            result = conn.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'alembic_version'
                );
            """))
            table_exists = result.scalar()
            
            if table_exists:
                # Get current revision
                result = conn.execute(text("SELECT version_num FROM alembic_version"))
                row = result.fetchone()
                if row:
                    print(f"Current revision in database: {row[0]}")
                
                # Clear the table
                conn.execute(text("DELETE FROM alembic_version"))
                conn.commit()
                print("✅ Cleared alembic_version table")
            else:
                print("ℹ️  alembic_version table does not exist (this is fine for a fresh start)")
            
            print("\n✅ Alembic state reset. You can now run:")
            print("   alembic revision --autogenerate -m 'initial commit'")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        raise
    finally:
        engine.dispose()

if __name__ == "__main__":
    reset_alembic()

