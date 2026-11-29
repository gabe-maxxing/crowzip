from crowzip import lossy

MSG = "BLOCKED T07 CC Ubuntu backend done+tested but run no push access to gabe-maxxing/stayawake #10"


def test_rate_zero_is_identity():
    for mode in lossy.MODES:
        assert lossy.degrade(MSG, 0.0, mode) == MSG


def test_protected_anchors_survive_any_rate():
    for mode in lossy.MODES:
        out = lossy.degrade(MSG, 1.0, mode, protect=True, seed=1)
        for a in ("BLOCKED", "T07", "CC", "gabe-maxxing/stayawake", "#10"):
            assert a in out, (mode, out)


def test_deterministic():
    assert lossy.degrade(MSG, 0.5, "typo", seed=7) == lossy.degrade(MSG, 0.5, "typo", seed=7)


def test_drop_shortens():
    assert len(lossy.degrade(MSG, 0.9, "drop", seed=3).split()) < len(MSG.split())
