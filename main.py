from aiohttp import web
import aiosqlite
from datetime import datetime
import os
DB = "ads.db"


async def init_db():
    async with aiosqlite.connect(DB) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT,
            owner TEXT,
            created_at TEXT
        )
        """)
        await db.commit()

BASE_DIR = os.path.dirname(__file__)
async def index(request):
    path = os.path.join(BASE_DIR, "templates", "index.html")
    return web.FileResponse(path)


async def create_ad(request):
    data = await request.json()

    async with aiosqlite.connect(DB) as db:
        cursor = await db.execute(
            """
            INSERT INTO ads (title, description, owner, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                data.get("title"),
                data.get("description"),
                data.get("owner"),
                datetime.now().isoformat()
            )
        )

        await db.commit()
        ad_id = cursor.lastrowid

    return web.json_response({"id": ad_id}, status=201)


async def get_ads(request):
    async with aiosqlite.connect(DB) as db:
        cursor = await db.execute("SELECT * FROM ads")
        rows = await cursor.fetchall()

    ads = [
        {
            "id": r[0],
            "title": r[1],
            "description": r[2],
            "owner": r[3],
            "created_at": r[4]
        }
        for r in rows
    ]

    return web.json_response(ads)


async def get_ad(request):
    ad_id = request.match_info["ad_id"]

    async with aiosqlite.connect(DB) as db:
        cursor = await db.execute("SELECT * FROM ads WHERE id=?", (ad_id,))
        row = await cursor.fetchone()

    if not row:
        return web.json_response({"error": "Объявление не найдено"}, status=404)

    ad = {
        "id": row[0],
        "title": row[1],
        "description": row[2],
        "owner": row[3],
        "created_at": row[4]
    }

    return web.json_response(ad)


async def update_ad(request):
    ad_id = request.match_info["ad_id"]
    data = await request.json()

    async with aiosqlite.connect(DB) as db:
        await db.execute(
            """
            UPDATE ads
            SET title=?, description=?, owner=?
            WHERE id=?
            """,
            (
                data.get("title"),
                data.get("description"),
                data.get("owner"),
                ad_id
            )
        )
        await db.commit()

    return web.json_response({"status": "updated"})


async def delete_ad(request):
    ad_id = request.match_info["ad_id"]

    async with aiosqlite.connect(DB) as db:
        await db.execute("DELETE FROM ads WHERE id=?", (ad_id,))
        await db.commit()

    return web.json_response({"status": "deleted"})


app = web.Application()

app.router.add_get("/", index)

app.router.add_post("/ads", create_ad)
app.router.add_get("/ads", get_ads)
app.router.add_get("/ads/{ad_id}", get_ad)
app.router.add_put("/ads/{ad_id}", update_ad)
app.router.add_delete("/ads/{ad_id}", delete_ad)


async def on_startup(app):
    await init_db()


app.on_startup.append(on_startup)


if __name__ == "__main__":
    web.run_app(app, host="0.0.0.0", port=5000)