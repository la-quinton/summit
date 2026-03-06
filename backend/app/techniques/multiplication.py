from .operation import OperationTechnique


class TwoByOneMultiplication(OperationTechnique):
    def __init__(self) -> None:
        super().__init__(a_min=10, a_max=99, b_min=2, b_max=12, operator="x")


class TwoByTwoMultipliation(OperationTechnique):
    def __init__(self) -> None:
        super().__init__(a_min=10, a_max=99, b_min=10, b_max=99, operator="x")


class ThreeByOneMultiplication(OperationTechnique):
    def __init__(self) -> None:
        super().__init__(a_min=100, a_max=999, b_min=2, b_max=12, operator="x")
