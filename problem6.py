# Mud-weight window + safety evaluator (OOP). No external imports required.

class MudWindow:
    """Base class: store reservoir drilling inputs and provide conversions."""
    def __init__(self, tvd_ft, pore_grad_psi_per_ft, frac_grad_psi_per_ft, apl_psi=0.0):
        self._tvd = tvd_ft
        self._pore_grad = pore_grad_psi_per_ft
        self._frac_grad = frac_grad_psi_per_ft
        self._apl = apl_psi

    def grad_to_mw(self, grad_psi_per_ft):
        """Convert psi/ft gradient to ppg."""
        try:
            return grad_psi_per_ft / 0.052
        except Exception as e:
            raise RuntimeError(f"grad_to_mw error: {e}")

    def mw_to_grad(self, mw_ppg):
        """Convert ppg to psi/ft gradient."""
        try:
            return 0.052 * mw_ppg
        except Exception as e:
            raise RuntimeError(f"mw_to_grad error: {e}")

    def delta_mw_from_apl(self):
        """Convert annular pressure loss (APL) at TVD to equivalent ΔMW (ppg)."""
        try:
            if self._tvd <= 0:
                raise ValueError("TVD must be positive.")
            return self._apl / (0.052 * self._tvd)
        except Exception as e:
            raise RuntimeError(f"delta_mw_from_apl error: {e}")


class StaticWindow(MudWindow):
    """Calculates the static mud-weight window (min/max ppg)"""

    def calculate_min_mw(self):
        try:
            return self.grad_to_mw(self._pore_grad)
        except Exception as e:
            print("Error in calculate_min_mw:", e)
            return None

    def calculate_max_mw(self):
        try:
            return self.grad_to_mw(self._frac_grad)
        except Exception as e:
            print("Error in calculate_max_mw:", e)
            return None


class SafetyEvaluator(MudWindow):
    """
    Safety evaluator: given a chosen static MW and a desired safety margin (psi),
    compute ECD, bottom overbalance, and tell if margin & frac limits are respected.
    """

    def __init__(self, tvd_ft, pore_grad_psi_per_ft, frac_grad_psi_per_ft, apl_psi=0.0):
        super().__init__(tvd_ft, pore_grad_psi_per_ft, frac_grad_psi_per_ft, apl_psi)

    def evaluate(self, static_mw_ppg, required_margin_psi=0.0):
        """Return dict with ECD, overbalance_psi, meets_margin (bool), ecd_below_frac (bool)."""
        try:
            if static_mw_ppg <= 0:
                raise ValueError("static_mw_ppg must be positive.")
            mw_min = self.grad_to_mw(self._pore_grad)
            mw_max = self.grad_to_mw(self._frac_grad)
            delta_mw = self.delta_mw_from_apl()
            ecd = static_mw_ppg + delta_mw

            # bottom gradient from static MW
            bottom_grad = self.mw_to_grad(static_mw_ppg)
            bottom_grad_pore = self._pore_grad
            overbalance_per_ft = bottom_grad - bottom_grad_pore
            overbalance_psi = overbalance_per_ft * self._tvd

            meets_margin = (overbalance_psi >= required_margin_psi)
            ecd_below_frac = (ecd <= mw_max)

            return {
                "static_mw_ppg": static_mw_ppg,
                "mw_min_ppg": mw_min,
                "mw_max_ppg": mw_max,
                "delta_mw_apl_ppg": delta_mw,
                "ecd_ppg": ecd,
                "overbalance_psi": overbalance_psi,
                "meets_required_margin": meets_margin,
                "ecd_below_frac_limit": ecd_below_frac
            }
        except Exception as e:
            return {"error": f"evaluate failed: {e}"}


# ---------------- Example run ----------------
if __name__ == "__main__":
    try:
        TVD = 10_000
        PORE_GRAD = 0.77
        FRAC_GRAD = 0.90
        APL = 350
        REQUIRED_MARGIN_PSI = 300

        # compute static window
        window = StaticWindow(TVD, PORE_GRAD, FRAC_GRAD, APL)
        mw_min = window.calculate_min_mw()
        mw_max = window.calculate_max_mw()
        print(f"Static MW window: {mw_min:.6f} – {mw_max:.6f} ppg")

        # evaluate two static MW choices
        evaluator = SafetyEvaluator(TVD, PORE_GRAD, FRAC_GRAD, APL)
        for mw_choice in (15.0, 15.384615384615385):  # 15.3846 is chosen to meet 300 psi margin
            res = evaluator.evaluate(mw_choice, required_margin_psi=REQUIRED_MARGIN_PSI)
            if "error" in res:
                print(res["error"])
                continue
            print("\nChoice static MW:", res["static_mw_ppg"])
            print(f"  ΔMW from APL: {res['delta_mw_apl_ppg']:.6f} ppg")
            print(f"  ECD: {res['ecd_ppg']:.6f} ppg")
            print(f"  Overbalance at bottom: {res['overbalance_psi']:.1f} psi")
            print(f"  Meets required margin ({REQUIRED_MARGIN_PSI} psi)? {res['meets_required_margin']}")
            print(f"  ECD below fracture limit? {res['ecd_below_frac_limit']}")

    except Exception as e:
        print("Unexpected error in main:", e)
