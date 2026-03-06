from .operation import OperationTechnique


class TwoDigitSubtraction(OperationTechnique):
    def __init__(self) -> None:
        super().__init__(a_min=10, a_max=99, b_min=10, b_max=99, operator="-")


class ThreeDigitSubtraction(OperationTechnique):
    def __init__(self) -> None:
        super().__init__(a_min=100, a_max=999, b_min=100, b_max=999, operator="-")
