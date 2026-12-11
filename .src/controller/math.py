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
            "mode": ""
        }
        self.MachineIN = MachineIN.copy() if MachineIN is not None else Template
        self.Pollu25 = float(self.MachineIN.get("PM25", 0) or 0)
        self.Pollu10 = self.MachineIN.get("PM10", 0)
    def RequestUpdate(self, ResultType: str, Value):
        result = {
            "AQI": 0,
            "Speed": 0,
            "LED": "?"
        }
        if ResultType == "AQI":
            result.update({"AQI": Value})
        if ResultType == "Speed":
            result.update({"Speed": Value})
    def ema(self):
        AlphaUP = 0.3
        AlphaDOWN = 0.1
        Pollu25 = self.Pollu25
        Pollu10 = self.Pollu10
        if not hasattr(self, "Before25"):
            self.Before25 = Pollu25
            self.Before10 = Pollu10
            return
        if Pollu25 > self.Before25:
            self.Pollu25 = AlphaUP * Pollu25 + (1 - AlphaUP) * self.Before25
        else:
            self.Pollu25 = AlphaDOWN * Pollu25 + (1 - AlphaDOWN) * self.Before25
        self.Before25 = self.Pollu25
        if Pollu10 > self.Before10:
            self.Pollu10 = AlphaUP * Pollu10 + (1 - AlphaUP) * self.Before10
        else:
            self.Pollu10 = AlphaDOWN * Pollu10 + (1 - AlphaDOWN) * self.Before10
        self.Before10 = self.Pollu10
    def epa(self):
        Pollu25 = self.Pollu25
        Pollu10 = self.Pollu10
        Hi25 = 0
        Lo25 = 0
        ILo25 = 0
        IHi25 = 0
        Hi10 = 0
        Lo10 = 0
        ILo10 = 0
        IHi10 = 0

        if 0.0 <= Pollu25 and Pollu25 <= 15.0:
            Lo25, Hi25, ILo25, IHi25 = 0.0, 15.0, 0, 25
        elif 15.1 <= Pollu25 and Pollu25 <= 25.0:
            Lo25, Hi25, ILo25, IHi25 = 15.1, 25.0, 26, 50
        elif 25.1 <= Pollu25 and Pollu25 <= 37.5:
            Lo25, Hi25, ILo25, IHi25 = 25.1, 37.5, 51, 100
        elif 37.6 <= Pollu25 and Pollu25 <= 75.0:
            Lo25, Hi25, ILo25, IHi25 = 37.6, 75.0, 101, 200
        elif 75.1 <= Pollu25 and Pollu25 <= 188.0:
            Lo25, Hi25, ILo25, IHi25 = 75.1, 188.0, 201, 500

        if 0 <= Pollu10 and Pollu10 <= 50:
            Lo10, Hi10, ILo10, IHi10 = 0, 50, 0, 25
        elif 51 <= Pollu10 and Pollu10 <= 80:
            Lo10, Hi10, ILo10, IHi10 = 51, 80, 26, 50
        elif 81 <= Pollu10 and Pollu10 <= 120:
            Lo10, Hi10, ILo10, IHi10 = 81, 120, 51, 100
        elif 121 <= Pollu10 and Pollu10 <= 180:
            Lo10, Hi10, ILo10, IHi10 = 121, 180, 101, 200
        elif 181 <= Pollu10 and Pollu10 <= 357:
            Lo10, Hi10, ILo10, IHi10 = 181, 357, 201, 500

        AQI25 = round((IHi25 - ILo25) / (Hi25 - Lo25) * (Pollu25 - Lo25) + ILo25)
        AQI10 = round((IHi10 - ILo10) / (Hi10 - Lo10) * (Pollu10 - Lo10) + ILo10)
        return(self.RequestUpdate(ResultType = "AQI", Value = max(AQI10, AQI25)))
    def LinearRange(self):
        Clamp = min(max(self.Pollu25, 12), 150)
        CalcSpeed = 20 + (((Clamp - 12) * (100 - 20)) / (150 - 12))
        FanSpeed = round(CalcSpeed)
        return(self.RequestUpdate(ResultType = "Speed", Value = FanSpeed))
    def Hysteresis(self):
        if not hasattr(self, "BeforeStatus"):
            self.Status = "Green"
        Status = self.Status
        if Status == "Green":
            if self.Before25 > 40:
                Status = "Red"
            elif self.Before25 > 27:
                Status = "Yellow"
        elif Status == "Yellow":
            if self.Before25 > 40:
                Status = "Red"
            elif self.Before25 < 23:
                Status = "Green"
        else:
            if self.Before25 < 23:
                Status = "Green"
            elif self.Before25 < 35:
                Status = "Yellow"
        self.Status = Status
        return self.RequestUpdate(ResultType = "LED", Value = Status)