from src.analysis.model_builder import ModelBuilder
from src.analysis.solvers.gravity_solver import GravitySolver
from src.analysis.solvers.pushover_solver import PushoverSolver
import openseespy.opensees as ops

class OpenSeesTranslator:
    """
    Facade class that orchestrates the Model Building and Analysis execution.
    Delegates complex logic to specialized solvers.
    Keeps the same public API as before to avoid breaking UI.
    """
    def __init__(self):
        self.builder = ModelBuilder()
        self.gravity_solver = GravitySolver(self.builder)
        self.pushover_solver = PushoverSolver(self.builder)

    def build_model(self):
        """Delegates model construction to ModelBuilder."""
        return self.builder.build_model()
        
    def run_gravity_analysis(self):
        """Delegates gravity analysis to GravitySolver."""
        return self.gravity_solver.run()
        
    def get_analysis_results(self):
        """Delegates result extraction to GravitySolver."""
        return self.gravity_solver.get_results()
        
    def _prepare_pushover_model(self):
        """
        Rebuild the OpenSees domain and apply gravity before a pushover, so a run never
        starts from the state left by a previous analysis (deformed shape, ghost nodes,
        freeze patterns, open recorders).
        """
        self.build_model()
        if not self.run_gravity_analysis():
            raise RuntimeError("Gravity analysis failed; the pushover cannot start.")
        self.builder.manager.pushover_loads.clear()

    def run_pushover_analysis(self, control_node_tag, max_disp, n_steps, load_pattern_type, defined_pattern_tag=None, progress_callback=None):
        """Delegates pushover analysis to PushoverSolver."""
        self._prepare_pushover_model()
        return self.pushover_solver.run_pushover(control_node_tag, max_disp, n_steps, load_pattern_type, defined_pattern_tag=defined_pattern_tag, progress_callback=progress_callback)
        
    def run_modal_analysis(self, n_modes):
        """Builds the model, applies gravity and runs the modal analysis (PushoverSolver)."""
        self.build_model()
        if not self.run_gravity_analysis():
            raise RuntimeError("Gravity analysis failed; the modal analysis cannot start.")
        return self.pushover_solver.run_modal_analysis(n_modes)
        
    def dump_model_to_file(self, filename="model_dump.out"):
        """Direct OpenSees dump."""
        ops.printModel('-file', filename)
        print(f"[OpenSees] Modelo volcado en: {filename}")

    def run_adaptive_pushover(self, control_node_tag, max_disp, steps, load_pattern_type, sensitivity=None, max_drift=None, freeze_method="spring", defined_pattern_tag=None, progress_callback=None, cross_beams=False, cross_columns=False):
        self._prepare_pushover_model()
        return self.pushover_solver.run_adaptative_pushover(control_node_tag, max_disp, steps, load_pattern_type, sensitivity, freeze_method, max_drift=max_drift, defined_pattern_tag=defined_pattern_tag, progress_callback=progress_callback, cross_beams=cross_beams, cross_columns=cross_columns)
