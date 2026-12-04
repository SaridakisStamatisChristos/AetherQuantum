class QuantumError(Exception):
    code = "quantum_error"
    exit_code = 2

class ValidationError(QuantumError):
    code = "validation"

class UnsupportedOperation(QuantumError):
    code = "unsupported"
    exit_code = 3

class DependencyUnavailable(UnsupportedOperation):
    code = "dependency_unavailable"

class ResourceLimit(QuantumError):
    code = "resource_limit"
    exit_code = 4

class NumericalError(QuantumError):
    code = "numerical_error"
    exit_code = 5

class StorageError(QuantumError):
    code = "storage_error"
    exit_code = 6

class Cancelled(QuantumError):
    code = "cancelled"
    exit_code = 130
