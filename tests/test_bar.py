from athanor import bar, palette, render, transmute


def _tree(tmp_path, font):
    scheme = palette.load("umber")
    toks = transmute.tokens(scheme, (1920, 1080), None, tmp_path / "s.png", "x", bar_font=font)
    render.render_tree(tmp_path, toks)
    return (tmp_path / "waybar/style.css").read_text(), (
        tmp_path / "waybar/config.jsonc"
    ).read_text()


def test_vellum_keeps_its_widths_and_its_own_figures(tmp_path):
    css, conf = _tree(tmp_path, "vellum")
    assert 'font-family: "Vellum", ' in css
    assert "#custom-rogue { min-width: 660px; }" in css
    assert "#custom-sky { min-width: 1038px; }" in css
    assert "</span> {volume}%" in conf
    assert bar.figures("Hp:7(31)", bar.BAR_FONTS["vellum"]) == "Hp:7(31)"


def test_dosage_sets_numbers_in_even_figures(tmp_path):
    css, conf = _tree(tmp_path, "dosage")
    assert 'font-family: "Dosage Humanist", "Vellum", ' in css
    assert "<span face='Dosage Mono'>{volume}</span>%" in conf
    got = bar.figures('<span foreground="#d25f42">T:12&#39;</span>', bar.BAR_FONTS["dosage"])
    assert got == ("<span foreground=\"#d25f42\">T:<span face='Dosage Mono'>12</span>&#39;</span>")


def test_the_narrower_side_widens_to_match_the_other():
    font = bar.BAR_FONTS["vellum"]
    assert font.sides() == (660, 1038)
    assert font._replace(sky=1138).sides() == (760, 1138)


def test_the_wells_cells_come_from_the_bars_font():
    assert bar.cells("<b>▰▰▱</b>", bar.BAR_FONTS["vellum"]) == "<b>▰▰▱</b>"
    assert bar.cells("<b>▰▰▱</b>", bar.BAR_FONTS["dosage"]) == "<b>▮▮▯</b>"
