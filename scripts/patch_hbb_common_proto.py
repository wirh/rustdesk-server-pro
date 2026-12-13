#!/usr/bin/env python3
"""Idempotently inject RustDesk 1.5.5+ WebRTC & Trickle ICE protobuf fields into libs/hbb_common/protos/rendezvous.proto."""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTO_PATH = os.path.join(ROOT, "libs", "hbb_common", "protos", "rendezvous.proto")


def replace_once(text: str, old: str, new: str, label: str) -> str:
    cnt = text.count(old)
    if cnt != 1:
        raise RuntimeError(f"{label}: expected 1 occurrence, found {cnt}")
    return text.replace(old, new, 1)


def main() -> int:
    if not os.path.exists(PROTO_PATH):
        print(f"ERROR: proto file not found: {PROTO_PATH}", file=sys.stderr)
        return 1

    with open(PROTO_PATH, "r", encoding="utf-8") as f:
        proto = f.read()

    if "webrtc_sdp_offer" in proto and "IceCandidate" in proto:
        print("rendezvous.proto already patched; skipping.")
        return 0

    proto = replace_once(
        proto,
        "  bytes socket_addr_v6 = 10;\n  string switch_code = 11;\n}",
        "  bytes socket_addr_v6 = 10;\n  string switch_code = 11;\n  string webrtc_sdp_offer = 12;\n}",
        "proto PunchHoleRequest",
    )
    proto = replace_once(
        proto,
        "  ControlPermissions control_permissions = 8;\n  ControlledContext controlled_context = 9;\n}",
        "  ControlPermissions control_permissions = 8;\n  ControlledContext controlled_context = 9;\n  string webrtc_sdp_offer = 10;\n}",
        "proto PunchHole",
    )
    proto = replace_once(
        proto,
        "  int32 upnp_port = 6;\n  bytes socket_addr_v6 = 7;\n}",
        "  int32 upnp_port = 6;\n  bytes socket_addr_v6 = 7;\n  string webrtc_sdp_answer = 8;\n}",
        "proto PunchHoleSent",
    )
    proto = replace_once(
        proto,
        "  int32 upnp_port = 10;\n  bytes socket_addr_v6 = 11;\n}",
        "  int32 upnp_port = 10;\n  bytes socket_addr_v6 = 11;\n  string webrtc_sdp_answer = 12;\n}",
        "proto PunchHoleResponse",
    )
    proto = replace_once(
        proto,
        "  bytes socket_addr_v6 = 10;\n  int32 upnp_port = 11;\n}",
        "  bytes socket_addr_v6 = 10;\n  int32 upnp_port = 11;\n  string webrtc_sdp_answer = 12;\n}",
        "proto RelayResponse",
    )
    proto = replace_once(
        proto,
        "message RendezvousMessage {\n  oneof union {",
        """message IceCandidate {
  string id = 1;
  bytes socket_addr = 2;
  string session_key = 3;
  string candidate = 4;
}

message RendezvousMessage {
  oneof union {""",
        "proto IceCandidate msg",
    )
    proto = replace_once(
        proto,
        "    HttpProxyResponse http_proxy_response = 28;\n  }\n}",
        "    HttpProxyResponse http_proxy_response = 28;\n    IceCandidate ice_candidate = 29;\n  }\n}",
        "proto RendezvousMessage union",
    )

    with open(PROTO_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(proto)
    print("Patched libs/hbb_common/protos/rendezvous.proto successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
