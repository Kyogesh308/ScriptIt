from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any


def canonical_json(obj: Any) -> str:
    """Level A deterministic JSON: UTF-8, sorted keys, no insignificant whitespace, LF terminated."""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"


def sha256_canonical(obj: Any) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def compute_node_hash(
    kind: str,
    input_hashes: list[str],
    params: dict[str, Any],
    schema_version: str,
    toolchain_fingerprint: str = "phase0-v1",
) -> str:
    payload = {
        "kind": kind,
        "inputs": sorted(input_hashes),
        "params": params,
        "schema_version": schema_version,
        "toolchain": toolchain_fingerprint,
    }
    return sha256_canonical(payload)


@dataclass
class BuildNode:
    hash: str
    kind: str
    inputs: list[str]
    stale: bool = False


@dataclass
class BuildGraph:
    nodes: dict[str, BuildNode] = field(default_factory=dict)  # node_id -> BuildNode
    cache: set[str] = field(default_factory=set)

    def upsert(self, node_id: str, node: BuildNode) -> bool:
        """Insert or update a node. Returns True if cache hit (hash unchanged)."""
        prev = self.nodes.get(node_id)
        if prev and prev.hash == node.hash and not prev.stale:
            return True
        self.nodes[node_id] = node
        self.cache.add(node.hash)
        return False

    def mark_stale_from(self, changed_hashes: set[str]) -> list[str]:
        staled: list[str] = []
        dirty = set(changed_hashes)
        changed = True
        while changed:
            changed = False
            for nid, node in self.nodes.items():
                if not node.stale and any(ih in dirty for ih in node.inputs):
                    node.stale = True
                    dirty.add(node.hash)
                    staled.append(nid)
                    changed = True
        return staled
