# Simple OOP sand-production screening model
class SandModel:
    """Abstract base class for sand-failure screening models."""
    def calculate_allowable_drawdown(self):
        raise NotImplementedError("Subclasses must implement this method")

    def assess(self, p_res, p_wf):
        """Return (drawdown, allowable, risk_str)."""
        try:
            draw = p_res - p_wf
            allow = self.calculate_allowable_drawdown()
            if allow is None:
                return (draw, None, "Calculation error")
            if draw > allow:
                return (draw, allow, "HIGH sand risk")
            elif draw > 0.75 * allow:
                return (draw, allow, "MODERATE sand risk")
            else:
                return (draw, allow, "LOW sand risk")
        except Exception as e:
            return (None, None, f"Error in assess: {e}")


class StrengthScreeningModel(SandModel):
    """
    Simple model using a fraction f of effective horizontal stress as allowable drawdown:
      allow = f * (K * sigma_v - p_p)
    where sigma_v = ov_grad * depth, p_p = pore_grad * depth.
    """
    def __init__(self, depth_ft, ov_grad_psi_per_ft=1.0, pore_grad_psi_per_ft=0.465,
                 K=0.6, f=0.25):
        # encapsulated attributes
        self._depth = depth_ft
        self._ov_grad = ov_grad_psi_per_ft
        self._pore_grad = pore_grad_psi_per_ft
        self._K = K
        self._f = f

    def calculate_allowable_drawdown(self):
        try:
            if self._depth <= 0:
                raise ValueError("Depth must be positive.")
            sigma_v = self._ov_grad * self._depth
            sigma_h = self._K * sigma_v
            p_p = self._pore_grad * self._depth
            sigma_eff = sigma_h - p_p
            if sigma_eff <= 0:
                # unphysical for screening model
                return 0.0
            allowable = self._f * sigma_eff
            return allowable
        except Exception as e:
            print("Error in calculate_allowable_drawdown:", e)
            return None


# ---------------- Example runs ----------------
if __name__ == "__main__":
    try:
        # example inputs
        depth = 8000          # ft
        ov_grad = 1.0         # psi/ft (overburden)
        pore_grad = 0.465     # psi/ft (pore pressure)
        K = 0.6               # lateral stress factor
        f = 0.25              # fraction for allowable drawdown

        # instantiate model
        model = StrengthScreeningModel(depth, ov_grad, pore_grad, K, f)

        # reservoir pressure (assume at pore pressure here)
        p_res = pore_grad * depth

        # test cases: two target bottomhole pressures
        for p_wf in (3400, 3500):
            draw, allow, risk = model.assess(p_res, p_wf)
            print(f"\nCase p_wf={p_wf} psi:")
            print(f"  Drawdown (p_res-p_wf): {draw:.1f} psi")
            print(f"  Allowable drawdown (screening): {allow:.1f} psi")
            print(f"  Risk assessment: {risk}")

    except Exception as e:
        print("Unexpected error in main driver:", e)
