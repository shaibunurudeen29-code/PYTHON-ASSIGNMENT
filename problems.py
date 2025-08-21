class Reservoir:
    def __init__(self, pressures, p_wf):
        self._pressures = pressures    
        self._p_wf = p_wf

    def calculate_rate(self):
        """Abstract method"""
        raise NotImplementedError("Subclasses must override calculate_rate()")

    def display(self, rates):
        """Common method for displaying results"""
        print("Reservoir Pressure (psi) | Production Rate (stb/d)")
        print("-" * 45)
        for p, q in zip(self._pressures, rates):
            print(f"{p:24} | {q:24}")

class PIModel(Reservoir):
    def __init__(self, pressures, p_wf, J):
        super().__init__(pressures, p_wf)
        self.J = J

    def calculate_rate(self):
        try:
            return [max(self.J * (p - self._p_wf), 0) for p in self._pressures]
        except Exception as e:
            print("Error in PIModel:", e)
            return []

class ExponentialModel(Reservoir):
    def __init__(self, pressures, p_wf, qi, D):
        super().__init__(pressures, p_wf)
        self.qi = qi
        self.D = D

    def calculate_rate(self):
        try:
            return [max(self.qi * ((1 - self.D) ** i), 0) for i in range(len(self._pressures))]
        except Exception as e:
            print("Error in ExponentialModel:", e)
            return []

if __name__ == "__main__":
    try:
        pressures = [3000, 2500, 2000, 1500, 1200]
        p_wf = 1000

        pi = PIModel(pressures, p_wf, J=2)
        pi_rates = pi.calculate_rate()
        print("\n--- Productivity Index Model ---")
        pi.display(pi_rates)

        exp = ExponentialModel(pressures, p_wf, qi=4000, D=0.1)
        exp_rates = exp.calculate_rate()
        print("\n--- Exponential Decline Model ---")
        exp.display(exp_rates)

    except Exception as e:
        print("Unexpected error:", e)


