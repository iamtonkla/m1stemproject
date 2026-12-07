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
    def RequestUpdate(self, ResultType: str, Value: int):
        result = {
            "AQI": 0
        }
        if ResultType == "AQI":
            result.update({"AQI": Value})
    def epa(self):
        Pollu25 = float(self.MachineIN.get("PM25", 0) or 0)
        Pollu10 = self.MachineIN.get("PM10", 0)
        Hi25 = 0
        Lo25 = 0
        ILo25 = 0
        IHi25 = 0
        Hi10 = 0
        Lo10 = 0
        ILo10 = 0
        IHi10 = 0
        if 0.0 <= Pollu25 and Pollu25 <= 9.0:
            Lo25, Hi25, ILo25, IHi25 = 0.0, 9.0, 0, 50
        elif 9.1 <= Pollu25 and Pollu25 <= 35.4:
            Lo25, Hi25, ILo25, IHi25 = 9.1, 35.4, 51, 100
        elif 35.5 <= Pollu25 and Pollu25 <= 55.4:
            Lo25, Hi25, ILo25, IHi25 = 9.1, 35.4, 101, 150
        elif 55.5 <= Pollu25 and Pollu25 <= 125.4:
            Lo25, Hi25, ILo25, IHi25 = 55.5, 125.4, 151, 200
        elif 125.5 <= Pollu25 and Pollu25 <= 225.4:
            Lo25, Hi25, ILo25, IHi25 = 125.5, 225.4, 201, 300
        elif Pollu25 >= 225.5 and Pollu25 <= 325.4:
            #Note: Due to Pollu25 <= 325.4; epa will not be able to calculate AQI for PM2.5 > 325.4 circumstance
            Lo25, Hi25, ILo25, IHi25 = 225.5, 325.4, 301, 500

        if 0 <= Pollu10 and Pollu10 <= 54:
            Lo10, Hi10, ILo10, IHi10 = 0, 54, 0, 50
        elif 55 <= Pollu10 and Pollu10 <= 154:
            Lo10, Hi10, ILo10, IHi10 = 55, 154, 51, 100
        elif 155 <= Pollu10 and Pollu10 <= 254:
            Lo10, Hi10, ILo10, IHi10 = 155, 254, 101, 150
        elif 255 <= Pollu10 and Pollu10 <= 354:
            Lo10, Hi10, ILo10, IHi10 = 255, 354, 151, 200
        elif 355 <= Pollu10 and Pollu10 <= 424:
            Lo10, Hi10, ILo10, IHi10 = 355, 424, 201, 300
        elif Pollu10 >= 425:
            #Note: Due to Pollu10 <= 425; epa will not be able to calculate AQI for PM10 > 425 circumstance
            Lo10, Hi10, ILo10, IHi10 = 425, 604, 301, 500

        AQI25 = round((IHi25 - ILo25) / (Hi25 - Lo25) * (Pollu25 - Lo25) + ILo25)
        AQI10 = round((IHi10 - ILo10) / (Hi10 - Lo10) * (Pollu10 - Lo10) + ILo10)
        return(self.RequestUpdate(ResultType = "AQI", Value = max(AQI10, AQI25)))