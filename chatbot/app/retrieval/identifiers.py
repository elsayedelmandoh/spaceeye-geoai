"""One written form for a compound code.

A compound code is stored twice: in the metadata written when a chunk is
indexed, and in the code the retriever puts on each result. When the two
disagree, a record can be handed to the answer as another compound's record.
Every read of a code goes through here, and a chunk whose own code does not
match the requested one is dropped instead of relabelled.
"""

import re

CODE_PATTERN = re.compile(r"^C(\d{1,2})$")


def canonical_code(value: object) -> str | None:
    """Return the code as Cnn ("C3" and "c03" both become "C03"), or None."""

    if not isinstance(value, str):
        return None

    match = CODE_PATTERN.match(value.strip().upper())

    if not match:
        return None

    return f"C{int(match.group(1)):02d}"


def chunk_code(chunk: dict) -> str | None:
    """The code a retrieved chunk carries, from either metadata key."""

    metadata = chunk.get("metadata") or {}

    return canonical_code(
        metadata.get("compound") or metadata.get("compound_code")
    )


def split_by_code(
    chunks: list[dict],
    code: str,
) -> tuple[list[dict], list[dict]]:
    """Split chunks into the ones carrying `code` and the ones that do not."""

    wanted = canonical_code(code)

    kept = []
    dropped = []

    for chunk in chunks:
        if wanted is not None and chunk_code(chunk) == wanted:
            kept.append(chunk)
        else:
            dropped.append(chunk)

    return kept, dropped
