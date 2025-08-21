import math
class ConingModel:
    """Abstract base class for coning calculations"""
    def __init__(self, k_md, h_ft, mu_cp, B, re_ft, rw_ft, s, H_ft):
        self._k = k_md
        self._h = h_ft
        self._mu = mu_cp
        self._B = B
        self._re = re_ft
        self._rw = rw_ft
        self._s = s
        self._H = H_ft

    def calculate(self):
        raise NotImplementedError("Subclass must implement calculate()")

class WaterConing(ConingModel):
    """Critical oil rate to avoid water coning"""
    def __init__(self, k_md, h_ft, mu_cp, B, re_ft, rw_ft, s, H_ft, mw_o_ppg, mw_w_ppg):
        super().__init__(k_md, h_ft, mu_cp, B, re_ft, rw_ft, s, H_ft)
        self._mw_o = mw_o_ppg
        self._mw_w = mw_w_ppg

    def calculate(self):
        try:
            delta_p = (self._mw_w - self._mw_o) * 0.052 * self._H  # psi
            T = 0.00708 * self._k * self._h / (self._mu * self._B)
            denom = math.log(self._re / self._rw) + self._s
            qcrit = T * delta_p / denom
            return max(qcrit, 0.0)
        except Exception as e:
            print("Error in WaterConing:", e)
            return None

class GasConing(ConingModel):
    """Critical oil rate to avoid gas coning"""
    def __init__(self, k_md, h_ft, mu_cp, B, re_ft, rw_ft, s, H_ft, rho_o_lbft3, rho_g_lbft3):
        super().__init__(k_md, h_ft, mu_cp, B, re_ft, rw_ft, s, H_ft)
        self._rho_o = rho_o_lbft3
        self._rho_g = rho_g_lbft3

    def calculate(self):
        try:
            g_const = 0.433  # psi/ft per lb/gal approx
            delta_rho = (self._rho_o - self._rho_g) / 8.34  # convert to ppg equivalent
            delta_p = delta_rho * 0.052 * self._H
            T = 0.00708 * self._k * self._h / (self._mu * self._B)
            denom = math.log(self._re / self._rw) + self._s
            qcrit = T * delta_p / denom
            return max(qcrit, 0.0)
        except Exception as e:
            print("Error in GasConing:", e)
            return None

if __name__ == "__main__":
    try:
        k = 100      # md
        h = 20       # ft
        mu = 1.0     # cP
        B = 1.0      # RB/STB
        re = 1000    # ft
        rw = 0.25    # ft
        s = 0
        H = 50       # ft
        water_model = WaterConing(k, h, mu, B, re, rw, s, H,
                                  mw_o_ppg=7.20, mw_w_ppg=8.34)
        qcrit_water = water_model.calculate()
        print(f"Critical rate for Water Coning: {qcrit_water:.2f} STB/day")
        
        gas_model = GasConing(k, h, mu, B, re, rw, s, H,
                              rho_o_lbft3=53, rho_g_lbft3=0.06)
        qcrit_gas = gas_model.calculate()
        print(f"Critical rate for Gas Coning: {qcrit_gas:.2f} STB/day")

    except Exception as e:
        print("Unexpected error in main program:", e)
