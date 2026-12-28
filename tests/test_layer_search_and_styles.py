from serpentine3d.core.history import History
from serpentine3d.core.scene import Scene
from serpentine3d.ui.layers_panel import LayersPanel


def test_search_keeps_matching_layers_and_parent_paths(_qapp):
    scene = Scene()
    parent = scene.layers.create("Structure")
    beams = scene.layers.create("Beams", parent=parent.id)
    roof = scene.layers.create("Roof")
    panel = LayersPanel(scene, History(scene))

    panel.search.setText("BEAMS")
    rows = panel._all_rows()
    assert not rows[beams.id].isHidden()
    assert rows[parent.id].isExpanded() and not rows[parent.id].isHidden()
    assert rows[roof.id].isHidden()

    panel.search.clear()
    assert not rows[roof.id].isHidden()


def test_style_columns_read_document_layer_defaults(_qapp):
    scene = Scene()
    layer = scene.layers.current
    scene.layers.set_linetype(layer.id, "Dashed")
    scene.layers.set_print_width(layer.id, 0.35)
    scene.layers.set_lineweight(layer.id, 2.5)
    scene.layers.set_cut_line_width(layer.id, 0.6)
    scene.layers.set_hatch(layer.id, "cross")
    panel = LayersPanel(scene, History(scene))

    panel.styles.click()
    assert not panel.tree.isHeaderHidden()
    assert panel.tree.columnWidth(0) == 124
    row = panel._all_rows()[layer.id]
    assert row.text(4) == "Dashed"
    assert row.text(5) == "0.35 mm"
    assert row.text(6) == "2.5 px"
    assert row.text(7) == "0.6 mm · ink"
    assert "cross" in row.text(8).casefold()
