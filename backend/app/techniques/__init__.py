from .addition import ThreeDigitAddition, TwoDigitAddition
from .division import OneDigitDivision, TwoDigitDivision
from .miscellaneous import CubeNumber, ThreeDigitSquares, TwoDigitSquares
from .multiplication import ThreeByOneMultiplication, TwoByOneMultiplication, TwoByTwoMultipliation
from .subtraction import ThreeDigitSubtraction, TwoDigitSubtraction

techniques_registry = {
    "2-digit Addition": TwoDigitAddition,
    "3-digit Addition": ThreeDigitAddition,
    "2-digit Subtraction": TwoDigitSubtraction,
    "3-digit Subtraction": ThreeDigitSubtraction,
    "2-by-1 Multiplication": TwoByOneMultiplication,
    "2-by-2 Multiplication": TwoByTwoMultipliation,
    "3-by-1 Multiplication": ThreeByOneMultiplication,
    "1-digit Division": OneDigitDivision,
    "2-digit Division": TwoDigitDivision,
    "2-digit Squares": TwoDigitSquares,
    "3-digit Squares": ThreeDigitSquares,
    "Cube Numbers": CubeNumber,
}
