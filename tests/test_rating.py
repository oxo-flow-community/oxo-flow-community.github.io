from __future__ import annotations

import pytest

from scripts.fleet.rating import RATINGS, RatingInputs, derive_rating


@pytest.mark.parametrize("inputs,expected", [
    (RatingInputs("failing", "verified", "port", "community-team",
                  "fidelity", True, True), "community"),
    (RatingInputs("unknown", "verified", "port", "community-team",
                  "fidelity", True, True), "verified"),
    (RatingInputs("ok", "verified", "port", "community-team",
                  "fidelity", True, True), "live-verified"),
    (RatingInputs("ok", "verified", "port", "community-team",
                  "fidelity", True, False), "verified"),
    (RatingInputs("ok", "verified", "port", "community-team",
                  None, False, False), "dry-run-verified"),
    (RatingInputs("ok", "community", "original", "author",
                  None, False, False), "community"),
    # a port with only a maintainer review is not verified
    (RatingInputs("ok", "verified", "port", "community-team",
                  "maintainer", True, False), "dry-run-verified"),
    # an original may use maintainer review
    (RatingInputs("ok", "verified", "original", "community-team",
                  "maintainer", True, False), "verified"),
    # surface-bound live evidence renews live-verified without a manual
    # attestation hash refresh when the maintainer/review role is recorded
    (RatingInputs("ok", "verified", "port", "community-team",
                  "fidelity", False, True), "live-verified"),
    # a stale attestation still cannot reach Verified without live evidence
    (RatingInputs("ok", "verified", "port", "community-team",
                  "fidelity", False, False), "dry-run-verified"),
    # no attestation role at all never awards live-verified
    (RatingInputs("ok", "verified", "port", None, None, False, True),
     "community"),
])
def test_derive_rating(inputs, expected):
    assert derive_rating(inputs).value == expected


def test_reason_is_never_empty():
    result = derive_rating(RatingInputs("ok", "community", "original", "author",
                                        None, False, False))
    assert result.reason
    assert set(RATINGS) == {"live-verified", "verified", "dry-run-verified", "community"}
