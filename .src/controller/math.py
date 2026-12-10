#TODO: Exponential Moving Average (EMA)
#TODO: US EPA AQI Breakpoint Equation
#TODO: Min-Max Linear Range Mapping with Boundary Clamping
#TODO: Hysteresis Thresholding (Schmitt Trigger Deadband)
#TODO: First-Order Difference / Rate-of-Change
#TODO: Discrete-Time Numerical Integration
#TODO: Exponential Decay Model & Linear Extrapolation
#TODO: Cumulative Moving Average (CMA)
class Math:
    def __init__(self, MachineIN: dict | None = None):
        Template = {
            "PM25": 0,
            "PM10": 0,
            "speed": 0,
            "mode": "AUTO"
        }
        self.MachineIN = MachineIN.copy() if MachineIN is not None else Template
        self.Pollu25 = float(self.MachineIN.get("PM25", 0) or 0)
        self.Pollu10 = self.MachineIN.get("PM10", 0)
    def RequestUpdate(self, ResultType: str, Value: int):
        result = {
            "AQI": 0
        }
        if ResultType == "AQI":
            result.update({"AQI": Value})
    def epa(self):
        Hi25 = 0
        Lo25 = 0
        ILo25 = 0
        IHi25 = 0
        Hi10 = 0
        Lo10 = 0
        ILo10 = 0
        IHi10 = 0

        if 0.0 <= self.Pollu25 and self.Pollu25 <= 15.0:
            Lo25, Hi25, ILo25, IHi25 = 0.0, 15.0, 0, 25
        elif 15.1 <= self.Pollu25 and self.Pollu25 <= 25.0:
            Lo25, Hi25, ILo25, IHi25 = 15.1, 25.0, 26, 50
        elif 25.1 <= self.Pollu25 and self.Pollu25 <= 37.5:
            Lo25, Hi25, ILo25, IHi25 = 25.1, 37.5, 51, 100
        elif 37.6 <= self.Pollu25 and self.Pollu25 <= 75.0:
            Lo25, Hi25, ILo25, IHi25 = 37.6, 75.0, 101, 200
        elif 75.1 <= self.Pollu25 and self.Pollu25 <= 188.0:
            Lo25, Hi25, ILo25, IHi25 = 75.1, 188.0, 201, 500

        if 0 <= self.Pollu10 and self.Pollu10 <= 50:
            Lo10, Hi10, ILo10, IHi10 = 0, 50, 0, 25
        elif 51 <= self.Pollu10 and self.Pollu10 <= 80:
            Lo10, Hi10, ILo10, IHi10 = 51, 80, 26, 50
        elif 81 <= self.Pollu10 and self.Pollu10 <= 120:
            Lo10, Hi10, ILo10, IHi10 = 81, 120, 51, 100
        elif 121 <= self.Pollu10 and self.Pollu10 <= 180:
            Lo10, Hi10, ILo10, IHi10 = 121, 180, 101, 200
        elif 181 <= self.Pollu10 and self.Pollu10 <= 357:
            Lo10, Hi10, ILo10, IHi10 = 181, 357, 201, 500

        AQI25 = round((IHi25 - ILo25) / (Hi25 - Lo25) * (self.Pollu25 - Lo25) + ILo25)
        AQI10 = round((IHi10 - ILo10) / (Hi10 - Lo10) * (self.Pollu10 - Lo10) + ILo10)
        return(self.RequestUpdate(ResultType = "AQI", Value = max(AQI10, AQI25)))