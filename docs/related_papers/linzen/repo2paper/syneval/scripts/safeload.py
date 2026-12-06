"""Safe unpickler: refuses any global lookup, so only builtin containers/str are allowed."""
import pickle, io

class SafeUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        raise pickle.UnpicklingError(f"global {module}.{name} forbidden")

def load(path):
    with open(path, 'rb') as f:
        return SafeUnpickler(f).load()
