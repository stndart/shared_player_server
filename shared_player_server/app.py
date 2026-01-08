import time
from uuid import UUID, uuid4

from flask import Flask, abort, request
import pydantic

from shared_player_server.sync import Instance, Update

app = Flask(__name__)
all_tokens: dict[UUID, Instance] = dict()


@app.route("/")
def display_help():
    return "<p>This is shared_player server!</p><p>More at <a href=https://github.com/stndart/synchall>synchall github page</a></p>"


@app.route("/host/create")
def create_host():
    new_token = uuid4()
    expires_at = time.time() + 24 * 3600  # plus one day
    all_tokens[new_token] = Instance.new(uid=new_token, expiry=expires_at)
    return {"token": new_token, "expires": expires_at}


@app.route("/host/share/<token>")
def share_page(token: str):
    return f"synchall://{token}"


@app.route("/host/update/<token>", methods=["POST"])
def update_host(token: str):
    uid = UUID(token)
    if uid not in all_tokens:
        print(f"{uid} not in {list(all_tokens.keys())}")
        abort(404)

    try:
        update = Update.model_validate(request.form)
        all_tokens[uid].track = update.track
        all_tokens[uid].playback = update.playback
        all_tokens[uid].host_recv_ts = time.time()
    except pydantic.ValidationError:
        return {"success": False, "reason": "Update structure validation error"}
    finally:
        return {"success": True}


@app.route("/update/<token>")
def get_update(token: str):
    uid = UUID(token)
    if uid not in all_tokens:
        abort(404)

    return all_tokens[uid].model_dump_json()


def main():
    """Entry point for the serve command."""
    app.run(host="0.0.0.0", port=5400)


if __name__ == "__main__":
    main()
