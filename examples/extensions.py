import logging

from pereval import Client, Request, Response, Sender, logging_logger, stdlib_transport


def custom(request: Request) -> Response:
    return stdlib_transport(request)


def identify(next_send: Sender) -> Sender:
    def send(request: Request) -> Response:
        request.headers["X-Client-Name"] = "example"
        return next_send(request)

    return send


def create_client(key: str) -> Client:
    return Client(
        key,
        transport=custom,
        middleware=[identify],
        logger=logging_logger(logging.getLogger("pereval")),
    )
