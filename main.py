import asyncio
import aiohttp
from more_itertools import chunked
from models import Person, init_db, Db_Session, close_db

max_size_chunk = 5

async def get_all_person_ids(http_session) -> list[int]:
    ids = []
    url = f"https://www.swapi.tech/api/people"
    params = {"page": 1, "limit": 100}

    while url:
        resp = await http_session.get(url, params=params)
        data = await resp.json()
        for item in data["results"]:
            ids.append(int(item["uid"]))
        url = data.get("next")
        params = None
    return ids

async def get_person(person_id, http_session) -> dict:
    responce = await http_session.get(f'https://www.swapi.tech/api/people/{person_id}')
    json_data = await responce.json()
    print(person_id)
    print(json_data)
    props = json_data["result"]["properties"]
    return {
        "id": person_id,
        "birth_year": props["birth_year"],
        "eye_color": props["eye_color"],
        "gender": props["gender"],
        "hair_color": props["hair_color"],
        "homeworld": props["homeworld"],
        "mass": props["mass"],
        "name": props["name"],
        "skin_color": props["skin_color"]
    }


async def insert_persons(list_persons_json):
    async with Db_Session() as db_session:
        persons = [Person(**peron_json) for peron_json in list_persons_json]
        db_session.add_all(persons)
        await db_session.commit()


async def main():
    await init_db()
    async with aiohttp.ClientSession() as http_session:
        ids = await get_all_person_ids(http_session)
        for person_chunk in chunked(ids, max_size_chunk):
            coros = [get_person(i, http_session) for i in person_chunk]
            persons = await asyncio.gather(*coros)
            await insert_persons(persons)

    await close_db()

if __name__ == "__main__":
    asyncio.run(main())

