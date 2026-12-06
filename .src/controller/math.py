#TODO: Exponential Moving Average (EMA)
#TODO: US EPA AQI Breakpoint Equation
#TODO: Min-Max Linear Range Mapping with Boundary Clamping
#TODO: Hysteresis Thresholding (Schmitt Trigger Deadband)
#TODO: First-Order Difference / Rate-of-Change
#TODO: Discrete-Time Numerical Integration
#TODO: Exponential Decay Model & Linear Extrapolation
#TODO: Cumulative Moving Average (CMA)
class Math:
    def __init__(self, MachineIN: dict):
        self.MachineIN = MachineIN
        MachineIN = {
            "PM25": int,
            "PM10": int,
            "speed": int,
            "mode": str
        }
    