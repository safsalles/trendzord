from radar import base


def test_grava_e_le(tmp_path):
    assert base.ler(tmp_path, "2026-12-23") == {}
    base.gravar(tmp_path / "nova", "2026-12-23", {"a": "ção"})
    assert base.ler(tmp_path / "nova", "2026-12-23") == {"a": "ção"}
    assert [p.name for p in (tmp_path / "nova").iterdir()] == ["2026-12-23.json"]
