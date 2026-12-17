"""Compare the project's adopted rules with upstream metadata, read-only."""
import argparse
from http.client import HTTPException
import json
from pathlib import Path
import re
from urllib.request import HTTPRedirectHandler, build_opener

UPSTREAM = "https://raw.githubusercontent.com/tanzercakir-commits/agent-governance/main/GOVERNANCE.json"
LIMIT = 32768


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


def read_manifest(stream):
    raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("oversized manifest")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys)
    if (not isinstance(data, dict) or set(data) != {"schema", "version", "rules_sha256", "sections"}
            or data["schema"] != "agent-governance/v1"
            or not isinstance(data["version"], str)
            or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[a-z0-9.]+)?", data["version"])):
        raise ValueError("invalid schema or version")
    sections = data["sections"]
    if (not isinstance(sections, dict) or not sections
            or not all(re.fullmatch(r"[1-9][0-9]*[A-Z]?", key) for key in sections)):
        raise ValueError("invalid sections")
    for digest in (data["rules_sha256"], *sections.values()):
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("invalid digest")
    return data


def compare(adopted, candidate):
    before, after = adopted["sections"], candidate["sections"]
    return {
        "status": "MATCH" if adopted == candidate else "REVIEW",
        "adopted_version": adopted["version"],
        "candidate_version": candidate["version"],
        "rules_changed": adopted["rules_sha256"] != candidate["rules_sha256"],
        "candidate_rules_sha256": candidate["rules_sha256"],
        "added": [key for key in after if key not in before],
        "changed": [key for key in after if key in before and after[key] != before[key]],
        "removed": [key for key in before if key not in after],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=Path(".governance/agent-governance.json"))
    parser.add_argument("--against", type=Path, help="Compare a supplied snapshot without network access")
    args = parser.parse_args(argv)
    stage = "baseline"
    try:
        with args.baseline.open("rb") as stream:
            adopted = read_manifest(stream)
        if args.against is not None:
            stage = "snapshot"
            with args.against.open("rb") as stream:
                candidate = read_manifest(stream)
        else:
            stage = "main"
            with build_opener(NoRedirect).open(UPSTREAM, timeout=5) as response:
                if response.status != 200:
                    raise ValueError("unexpected response")
                candidate = read_manifest(response)
    except (OSError, ValueError, HTTPException, RecursionError) as error:
        print(json.dumps({"status": "UNKNOWN", "stage": stage, "error": type(error).__name__}))
        return 2
    result = compare(adopted, candidate)
    print(json.dumps({"source": stage, **result}))
    return 0 if result["status"] == "MATCH" else 1


if __name__ == "__main__":
    raise SystemExit(main())
