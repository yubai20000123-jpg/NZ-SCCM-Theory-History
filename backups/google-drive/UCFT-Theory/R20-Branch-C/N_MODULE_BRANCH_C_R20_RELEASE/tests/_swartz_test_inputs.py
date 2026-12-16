def explicit_nonproduction_test_inputs(panel):
    """Explicit ft used only to exercise code paths; never production closure."""
    return {"tensile_strength_mpa": 0.1 * panel.analysis_strength_mpa}
