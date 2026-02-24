import asyncio
import os
import time
import sys
import uvicorn

# ensure project root is on sys.path when running inside docker
sys.path.insert(0, os.getcwd())

try:
    import services.catalog.db as db
except ModuleNotFoundError:
    # fallback: load module directly from file path when package imports fail inside container
    import importlib.util
    possible = [
        os.path.join(os.getcwd(), "services", "catalog", "db.py"),
        os.path.join(os.getcwd(), "db.py"),
    ]
    spec = None
    for db_path in possible:
        if os.path.exists(db_path):
            spec = importlib.util.spec_from_file_location("services.catalog.db", db_path)
            break
    if spec is None:
        raise
    db = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(db)


async def wait_for_db(retries: int = 30, delay: float = 1.0):
    last_exc = None
    for _ in range(retries):
        try:
            from sqlalchemy import text
            # ensure engine has been created
            db._ensure_engine()
            async with db.engine.connect() as conn:
                await conn.execute(text("select 1"))
            return
        except Exception as e:
            last_exc = e
            await asyncio.sleep(delay)
    raise last_exc


async def run_startup_tasks():
    # wait for DB to be ready
    await wait_for_db()
    # init schema
    await db.init_db()
    # import seed here to avoid cyclic imports at module load
    try:
        try:
            from services.catalog.seed_db import seed
        except Exception:
            # fallback paths when code is copied into /app during image build
            import importlib.util
            possible_seed = [
                os.path.join(os.getcwd(), "services", "catalog", "seed_db.py"),
                os.path.join(os.getcwd(), "seed_db.py"),
            ]
            spec = None
            for p in possible_seed:
                if os.path.exists(p):
                    spec = importlib.util.spec_from_file_location("services.catalog.seed_db", p)
                    break
            if spec is None:
                raise
            seed_mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(seed_mod)
            seed = seed_mod.seed

        await seed()
    except Exception:
        # seeding is best-effort
        pass


def main():
    asyncio.run(run_startup_tasks())
    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", 8000)))


if __name__ == "__main__":
    main()
