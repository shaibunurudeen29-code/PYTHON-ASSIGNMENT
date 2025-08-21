class DrillingModel:
    """Base abstract class"""
    def calculate(self):
        raise NotImplementedError("Subclasses must override calculate()")
class PorePressureMW(DrillingModel):
    def __init__(self, pore_grad):
        self._pore_grad = pore_grad  # psi/ft

    def calculate(self):
        try:
            if self._pore_grad <= 0:
                raise ValueError("Pore gradient must be positive.")
            return self._pore_grad / 0.052
        except Exception as e:
            print("Error in PorePressureMW:", e)
            return None
class FractureMW(DrillingModel):
    def __init__(self, frac_grad):
        self._frac_grad = frac_grad  # psi/ft

    def calculate(self):
        try:
            if self._frac_grad <= 0:
                raise ValueError("Fracture gradient must be positive.")
            return self._frac_grad / 0.052
        except Exception as e:
            print("Error in FractureMW:", e)
            return None
class ECDCalculator(DrillingModel):
    def __init__(self, static_mw, apl, tvd):
        self._static_mw = static_mw
        self._apl = apl
        self._tvd = tvd

    def calculate(self):
        try:
            if self._tvd <= 0:
                raise ValueError("TVD must be positive.")
            delta_mw = self._apl / (0.052 * self._tvd)
            return self._static_mw + delta_mw
        except Exception as e:
            print("Error in ECDCalculator:", e)
            return None
class RiskAssessment(DrillingModel):
    def __init__(self, static_mw, pore_grad, frac_grad, tvd, apl):
        self._static_mw = static_mw
        self._pore_grad = pore_grad
        self._frac_grad = frac_grad
        self._tvd = tvd
        self._apl = apl

    def calculate(self):
        try:
            mw_min = PorePressureMW(self._pore_grad).calculate()
            mw_max = FractureMW(self._frac_grad).calculate()
            ecd = ECDCalculator(self._static_mw, self._apl, self._tvd).calculate()

            risks = []
            if self._static_mw < mw_min:
                risks.append("Kick risk (static MW too low).")
            if ecd > mw_max:
                risks.append("Loss/fracture risk (ECD too high).")
            if not risks:
                risks.append("Safe: within pore-frac window.")
            return risks
        except Exception as e:
            print("Error in RiskAssessment:", e)
            return ["Calculation failed."]
if __name__ == "__main__":
    try:
        TVD = 10_000      # ft
        PORE_GRAD = 0.77  # psi/ft
        FRAC_GRAD = 0.90  # psi/ft
        APL = 350         # psi
        mw_min = PorePressureMW(PORE_GRAD).calculate()
        mw_max = FractureMW(FRAC_GRAD).calculate()
        print(f"Safe Mud-Weight Window: {mw_min:.2f} – {mw_max:.2f} ppg\n")
        for mw in [15.0, 14.5]:
            ecd = ECDCalculator(mw, APL, TVD).calculate()
            risks = RiskAssessment(mw, PORE_GRAD, FRAC_GRAD, TVD, APL).calculate()
            print(f"--- Case: Static MW = {mw:.2f} ppg ---")
            print(f"ECD = {ecd:.2f} ppg")
            print("Risk Assessment:", "; ".join(risks))
            print()

    except Exception as e:
        print("Unexpected error in main program:", e)
