import os

from pereval import Client

origin = os.environ["PEREVAL_ORIGIN"]
local_id = os.environ["PEREVAL_LOCAL_ID"]
with Client(os.environ["PEREVAL_API_KEY"], origin=origin) as client:
    caps = client.capabilities.get()
    if caps["mode"] != "sandbox" or not caps.get("profile_attributes"):
        raise RuntimeError("sandbox / profile_attributes")
    catalog = client.attributes.get_catalog()
    page = client.attributes.feed(local_id, {"locale": "en"})
    print(catalog["revision"], len(page["items"]))
