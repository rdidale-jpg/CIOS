"""Proposed exact successor proof; not registered in F2 until owner acceptance.

The historical guard, manifests and baseline remain untouched. This
verifier is not a runtime permission or release approval.
"""
import ast
from hashlib import sha256

PATH = 'cios/applications/flora/memory/service.py'
BEFORE = 'f13fad1f762162e564e98c1a0fc799ba2588498b94e0885857f5ef0a1bc3bb88'
AFTER = 'a8286aa7872c5b95d02f6bc8e45203871781466829ffee629a7d40adc53988f0'
IMPORT = ast.dump(ast.parse('from .financial_projection import typed_dot_projection').body[0], include_attributes=False)


def _without_extension(raw, *, successor):
    tree = ast.parse(raw)
    matching = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'ObservationMemoryService']
    assert len(matching) == 1
    cls = matching[0]
    methods = [node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == '_apply_observation']
    assert len(methods) == 1
    # Preserve method signature, decorators, position and every other AST node.
    methods[0].body = [ast.Pass()]
    imports = [node for node in tree.body if ast.dump(node, include_attributes=False) == IMPORT]
    assert len(imports) == int(successor)
    if successor:
        tree.body.remove(imports[0])
    return ast.dump(tree, include_attributes=False)


def verify_proposal(before, after):
    assert sha256(before).hexdigest() == BEFORE, 'Unreviewed historical memory owner'
    assert sha256(after).hexdigest() == AFTER, 'Unreviewed memory successor'
    assert _without_extension(before, successor=False) == _without_extension(after, successor=True), 'Change outside reviewed method/import'
