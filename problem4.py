import math
class ProjectEconomics:
    """Abstract base class for oil & gas project economics"""
    def __init__(self, capex, prod_rate_bpd, price, opex, years, discount_rate):
        self._capex = capex
        self._prod_rate_bpd = prod_rate_bpd
        self._price = price
        self._opex = opex
        self._years = years
        self._r = discount_rate

    def annual_production(self):
        return self._prod_rate_bpd * 365

    def calculate_cashflow(self):
        raise NotImplementedError("Subclass must implement calculate_cashflow()")

    def calculate_npv(self):
        try:
            cashflow = self.calculate_cashflow()
            pv_factor = (1 - (1 + self._r) ** (-self._years)) / self._r
            pv_cashflows = cashflow * pv_factor
            npv = pv_cashflows - self._capex
            return npv
        except Exception as e:
            print("Error in NPV calculation:", e)
            return None

    def payback(self):
        try:
            cashflow = self.calculate_cashflow()
            return self._capex / cashflow
        except Exception as e:
            print("Error in Payback calculation:", e)
            return None
class BaselineProject(ProjectEconomics):
    """Economics without carbon tax"""
    def calculate_cashflow(self):
        try:
            revenue = self.annual_production() * self._price
            return revenue - self._opex
        except Exception as e:
            print("Error in BaselineProject:", e)
            return None
class CarbonTaxProject(ProjectEconomics):
    """Economics with carbon tax applied"""
    def __init__(self, capex, prod_rate_bpd, price, opex, years, discount_rate,
                 carbon_intensity, carbon_tax):
        super().__init__(capex, prod_rate_bpd, price, opex, years, discount_rate)
        self._carbon_intensity = carbon_intensity   # tCO2e/bbl
        self._carbon_tax = carbon_tax               # $/tCO2e

    def calculate_cashflow(self):
        try:
            revenue = self.annual_production() * self._price
            base_cashflow = revenue - self._opex
            carbon_cost = self.annual_production() * self._carbon_intensity * self._carbon_tax
            return base_cashflow - carbon_cost
        except Exception as e:
            print("Error in CarbonTaxProject:", e)
            return None
if __name__ == "__main__":
    try:
        capex = 500e6
        prod_rate_bpd = 10000
        price = 70
        opex = 30e6
        years = 10
        discount_rate = 0.08
        carbon_intensity = 0.43   # tCO2e/bbl
        carbon_tax = 50           # $/tCO2e
        baseline = BaselineProject(capex, prod_rate_bpd, price, opex, years, discount_rate)
        carbon_case = CarbonTaxProject(capex, prod_rate_bpd, price, opex, years, discount_rate,
                                       carbon_intensity, carbon_tax)
        projects = [baseline, carbon_case]

        for project in projects:
            print(f"\n--- {project.__class__.__name__} ---")
            npv = project.calculate_npv()
            payback = project.payback()
            if npv is not None and payback is not None:
                print(f"NPV: ${npv:,.2f}")
                print(f"Payback Period: {payback:.2f} years")

    except Exception as e:
        print("Unexpected error in main program:", e)
