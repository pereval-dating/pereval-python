import os

from pereval import Client

with Client(os.environ["PEREVAL_API_KEY"]) as client:
    caps = client.capabilities.get()
    if caps["mode"] != "sandbox":
        raise RuntimeError("Expected sandbox mode")
    print("Sandbox protocol", caps["protocol_version"])
