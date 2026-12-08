from athanor import config


def _load(tmp_path, monkeypatch, text):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    (tmp_path / "athanor").mkdir()
    (tmp_path / "athanor" / "athanor.toml").write_text(text)
    return config.load()


def test_terminal_font_defaults_to_tandy(tmp_path, monkeypatch):
    assert _load(tmp_path, monkeypatch, "").terminal_font == "tandy"


def test_terminal_font_is_read(tmp_path, monkeypatch):
    cfg = _load(tmp_path, monkeypatch, '[display]\nterminal_font = "Compaq"\n')
    assert cfg.terminal_font == "compaq"


def test_unknown_terminal_font_falls_back(tmp_path, monkeypatch):
    cfg = _load(tmp_path, monkeypatch, '[display]\nterminal_font = "comic sans"\n')
    assert cfg.terminal_font == "tandy"


def test_the_character_defaults_to_who_and_where_you_are(tmp_path, monkeypatch):
    cfg = _load(tmp_path, monkeypatch, "")
    assert (cfg.name, cfg.title, cfg.race) == ("", "the Wizard", "")


def test_the_character_can_be_named(tmp_path, monkeypatch):
    text = '[character]\nname = "Prospero"\ntitle = "the Magus"\nrace = "Arch Linux"\n'
    cfg = _load(tmp_path, monkeypatch, text)
    assert (cfg.name, cfg.title, cfg.race) == ("Prospero", "the Magus", "Arch Linux")


def test_the_character_is_one_short_line(tmp_path, monkeypatch):
    text = (
        '[character]\nname = "Pros\\npero\\r\\u0000\\u2028"\n'
        'title = "the\\tMagus"\nrace = "' + "x" * 200 + '"\n'
    )
    cfg = _load(tmp_path, monkeypatch, text)
    assert (cfg.name, cfg.title) == ("Prospero", "theMagus")
    assert cfg.race == "x" * config.CHARACTER_LEN


def test_autologin_is_off_unless_asked_for(tmp_path, monkeypatch):
    assert not _load(tmp_path, monkeypatch, "").boot_autologin


def test_autologin_can_be_asked_for(tmp_path, monkeypatch):
    assert _load(tmp_path, monkeypatch, "[boot]\nautologin = true\n").boot_autologin
