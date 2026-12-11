"""
Regression tests for the bugs fixed on fix/known-bugs (odd/tasks/known-bugs.md).
"""

import pytest

from src.analysis.materials import (
    Concrete01, Steel01, Steel02, Elastic, ElasticPPGap,
)


# --- S1: limit-state strain getters accept a curvature sign -----------------

NON_HYSTERETIC_MATERIALS = [
    Concrete01(1, "C", -30e6, -0.002, -20e6, -0.0035),
    Steel01(2, "S1", 500e6, 200e9, 0.01),
    Steel02(3, "S2", 500e6, 200e9, 0.01),
    Elastic(4, "E", 30e9),
    ElasticPPGap(5, "G", 200e9, 500e6, 0.0),
]


@pytest.mark.parametrize("mat", NON_HYSTERETIC_MATERIALS, ids=lambda m: type(m).__name__)
@pytest.mark.parametrize("sign", [1, -1])
def test_strain_getters_accept_sign(mat, sign):
    """The aggregator limit-state path calls get_*_strain(sign) on any Mz material."""
    assert mat.get_yield_strain(sign) == mat.get_yield_strain()
    assert mat.get_sl_strain(sign) == mat.get_sl_strain()
    assert mat.get_nc_strain(sign) == mat.get_nc_strain()


# --- S2: every pushover run starts from a clean, gravity-loaded model -------

def _build_cantilever_column(pm):
    from src.analysis.node import Node
    from src.analysis.materials import Elastic
    from src.analysis.sections import FiberSection, RectPatch
    from src.analysis.element import ForceBeamColumn
    from src.analysis.loads import LoadPattern, NodalLoad

    L, E, b, h = 3.0, 2.0e11, 0.2, 0.2
    pm.add_node(Node(tag=1, x=0.0, y=0.0, fixity=[1, 1, 1]))
    pm.add_node(Node(tag=2, x=0.0, y=L, fixity=[0, 0, 0]))
    pm.add_material(Elastic(tag=1, name="SteelElastic", E=E))
    sec = FiberSection(tag=1, name="SquareSec")
    sec.add_rect_patch(RectPatch(material_tag=1, yI=-h/2, zI=-b/2, yJ=h/2, zJ=b/2, nIy=6, nIz=6))
    pm.add_section(sec)
    pm.add_element(ForceBeamColumn(tag=1, node_i=1, node_j=2, section_tag=1,
                                   transf_tag=1, integration_points=5))
    pat = LoadPattern(tag=1, name="Lateral")
    pat.add_load(NodalLoad(tag=1, node_tag=2, fx=1000.0, fy=0.0, mz=0.0))
    pm.add_pattern(pat)


def _run_pushover_like_dialog():
    """Mimics PushoverDialog.run_pushover: a fresh translator per click."""
    from src.analysis.opensees_translator import OpenSeesTranslator
    return OpenSeesTranslator().run_pushover_analysis(
        2, 0.01, 10, "Patrón Definido", defined_pattern_tag=1)


def test_repeated_pushover_gives_identical_results(reset_project_manager):
    from src.analysis.opensees_translator import OpenSeesTranslator
    pm = reset_project_manager
    _build_cantilever_column(pm)

    # User flow: gravity from the Analyze menu, then pushover twice.
    t = OpenSeesTranslator()
    t.build_model()
    assert t.run_gravity_analysis()

    first = _run_pushover_like_dialog()
    second = _run_pushover_like_dialog()

    assert first and second
    assert second["roof_disp"] == pytest.approx(first["roof_disp"])
    assert second["base_shear"] == pytest.approx(first["base_shear"])
    # Display loads are not duplicated across runs (one lateral load on node 2).
    assert len(pm.pushover_loads) == 1


def test_pushover_without_prior_gravity_builds_model(reset_project_manager):
    """A pushover must not depend on whatever domain a previous action left behind."""
    pm = reset_project_manager
    _build_cantilever_column(pm)
    res = _run_pushover_like_dialog()
    assert res and len(res["roof_disp"]) > 1
    # 10 steps of 0.001 on top of the gravity state.
    assert res["roof_disp"][-1] - res["roof_disp"][0] == pytest.approx(0.009, rel=1e-6)


# --- S3: freeze_floor rejects unsupported methods ---------------------------

def test_freeze_floor_rejects_unknown_method(reset_project_manager):
    from src.analysis.model_builder import ModelBuilder
    pm = reset_project_manager
    _build_cantilever_column(pm)
    builder = ModelBuilder()
    state = {"top": [{"real_node_tag": 2, "def_x": 0.0, "def_y": 3.0}], "bot": []}
    with pytest.raises(ValueError, match="load"):
        builder.freeze_floor(state, method="load")


def test_freeze_floor_empty_state_returns_empty_pairs(reset_project_manager):
    from src.analysis.model_builder import ModelBuilder
    created, pairs = ModelBuilder().freeze_floor({}, method="spring")
    assert created == [] and pairs == []


def test_pushover_dialog_offers_only_implemented_freeze_methods(qapp_session):
    from src.ui.dialogs.pushover_dialog import PushoverDialog
    dlg = PushoverDialog()
    combo = dlg.freeze_method_combo
    methods = [combo.itemData(i) for i in range(combo.count())]
    assert methods == ["crosses", "spring", "fix"]
