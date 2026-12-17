
import ast
import operator


# Only these operations are supported by the prototype evaluator.
BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}

UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
    ast.Not: operator.not_,
}

ALLOWED_FUNCTIONS = {
    "sum": sum,
    "len": len,
    "min": min,
    "max": max,
    "abs": abs,
    "all": all,
    "any": any,
}


class EvaluationError(Exception):
    """Raised when code uses unsupported syntax."""


def evaluate_expression(node, environment):
    """Evaluate only explicitly supported expression nodes."""

    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float, bool, str, type(None))):
            return node.value
        raise EvaluationError("Unsupported constant.")

    if isinstance(node, ast.Name):
        if node.id in environment:
            return environment[node.id]
        raise EvaluationError(f"Unknown name: {node.id}")

    if isinstance(node, ast.List):
        return [
            evaluate_expression(item, environment)
            for item in node.elts
        ]

    if isinstance(node, ast.Tuple):
        return tuple(
            evaluate_expression(item, environment)
            for item in node.elts
        )

    if isinstance(node, ast.Dict):
        return {
            evaluate_expression(key, environment):
            evaluate_expression(value, environment)
            for key, value in zip(node.keys, node.values)
        }

    if isinstance(node, ast.BinOp):
        operation = BINARY_OPERATORS.get(type(node.op))

        if operation is None:
            raise EvaluationError("Unsupported arithmetic operator.")

        left = evaluate_expression(node.left, environment)
        right = evaluate_expression(node.right, environment)

        # Prevent huge integer results in this prototype.
        if isinstance(left, int) and left.bit_length() > 4096:
            raise EvaluationError("Integer result is too large.")

        if isinstance(right, int) and right.bit_length() > 4096:
            raise EvaluationError("Integer operand is too large.")

        result = operation(left, right)

        if isinstance(result, int) and result.bit_length() > 4096:
            raise EvaluationError("Integer result is too large.")

        return result

    if isinstance(node, ast.UnaryOp):
        operation = UNARY_OPERATORS.get(type(node.op))

        if operation is None:
            raise EvaluationError("Unsupported unary operator.")

        value = evaluate_expression(node.operand, environment)
        return operation(value)

    if isinstance(node, ast.Call):
        # Only direct calls to approved built-in functions are allowed.
        if not isinstance(node.func, ast.Name):
            raise EvaluationError("Unsupported function call.")

        function = ALLOWED_FUNCTIONS.get(node.func.id)

        if function is None:
            raise EvaluationError(
                f"Function '{node.func.id}' is not supported."
            )

        if node.keywords:
            raise EvaluationError("Keyword arguments are unsupported.")

        arguments = [
            evaluate_expression(argument, environment)
            for argument in node.args
        ]

        return function(*arguments)

    if isinstance(node, ast.IfExp):
        condition = evaluate_expression(node.test, environment)

        branch = node.body if condition else node.orelse
        return evaluate_expression(branch, environment)

    if isinstance(node, ast.Compare):
        left = evaluate_expression(node.left, environment)

        comparison_operators = {
            ast.Eq: operator.eq,
            ast.NotEq: operator.ne,
            ast.Lt: operator.lt,
            ast.LtE: operator.le,
            ast.Gt: operator.gt,
            ast.GtE: operator.ge,
        }

        for operation_node, comparator in zip(
            node.ops, node.comparators
        ):
            operation = comparison_operators.get(type(operation_node))

            if operation is None:
                raise EvaluationError("Unsupported comparison.")

            right = evaluate_expression(comparator, environment)

            if not operation(left, right):
                return False

            left = right

        return True

    raise EvaluationError(
        f"Unsupported Python syntax: {type(node).__name__}"
    )


def run_function_challenge(
    source,
    function_name,
    test_cases,
):
    """
    Evaluate a limited function format without executing source code.

    Supported format:
        def function_name(parameter):
            return supported_expression

    This is intentionally not a complete Python interpreter.
    """

    if len(source) > 10000:
        raise EvaluationError("Submitted code is too long.")

    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        raise EvaluationError(
            f"Syntax error on line {exc.lineno}: {exc.msg}"
        ) from exc

    if len(tree.body) != 1:
        raise EvaluationError(
            "Submit exactly one function definition."
        )

    function_node = tree.body[0]

    if not isinstance(function_node, ast.FunctionDef):
        raise EvaluationError(
            "Your submission must define a function."
        )

    if function_node.name != function_name:
        raise EvaluationError(
            f"Define a function named {function_name}."
        )

    if function_node.decorator_list:
        raise EvaluationError("Decorators are not supported.")

    if function_node.args.vararg or function_node.args.kwarg:
        raise EvaluationError("Variable arguments are unsupported.")

    if function_node.args.kwonlyargs or function_node.args.defaults:
        raise EvaluationError(
            "Keyword-only arguments and default values are unsupported."
        )

    if function_node.args.posonlyargs:
        raise EvaluationError(
            "Positional-only arguments are unsupported."
        )

    if len(function_node.args.args) != 1:
        raise EvaluationError(
            "This challenge requires exactly one parameter."
        )

    # Only a single return expression is supported.
    if (
        len(function_node.body) != 1
        or not isinstance(function_node.body[0], ast.Return)
        or function_node.body[0].value is None
    ):
        raise EvaluationError(
            "Use one return statement with a supported expression."
        )

    parameter_name = function_node.args.args[0].arg
    return_expression = function_node.body[0].value

    results = []
    passed = 0

    for index, test_case in enumerate(test_cases, start=1):
        try:
            actual = evaluate_expression(
                return_expression,
                {parameter_name: test_case["input"]},
            )

            expected = test_case["expected"]
            success = (
                type(actual) is type(expected)
                and actual == expected
            )

            if success:
                passed += 1

            results.append({
                "test_case": index,
                "passed": success,
                "expected": expected,
                "actual": actual,
            })

        except Exception as exc:
            results.append({
                "test_case": index,
                "passed": False,
                "expected": test_case["expected"],
                "error": str(exc),
            })

    total = len(test_cases)

    return {
        "test_cases_passed": passed,
        "test_cases_total": total,
        "score": round(passed / total * 100) if total else 0,
        "results": results,
    }
