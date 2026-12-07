"""Every frozen file present in the repository matches its recorded SHA-256 (final/FREEZE.md, FREEZE_HARNESS.md)."""
import repro_lib as R


def test_records_found():
    rec = R.freeze_records()
    assert sum(r[2] == "final/FREEZE.md" for r in rec) == 9
    assert sum(r[2] == "final/FREEZE_HARNESS.md" for r in rec) == 13


def test_every_frozen_file_matches():
    rows, ident = R.verify_freeze()
    bad = [(r["file"], r["status"]) for r in rows if r["status"] not in ("match", "withheld")]
    assert bad == []
    assert [r["file"] for r in rows if r["status"] == "withheld"] == list(R.WITHHELD)
    assert all(i["identical"] for i in ident)


def test_locked_guard_is_finished():
    assert (R.FINAL / "LOCKED_DONE.txt").exists()
    assert not (R.FINAL / "HUMAN_GO.txt").exists()
