"""
SPL (Special Programming Language) Interpreter
ACOL226 Assignment 1

A recursive descent interpreter for a prefix-notation language.
All expressions return float values.
"""

import math

# Global variables
variables = {'a': 0.0, 'b': 0.0, 'c': 0.0, 'x': 0.0}
functions = {'f': None, 'g': None}

def tokenize(expression):
    """Split expression into tokens (space-separated)."""
    return expression.strip().split()

def skip_expression(tokens):
    """
    Skip exactly one prefix expression without evaluating it.
    Returns the remaining tokens after that expression.
    """
    if not tokens:
        return []

    token = tokens[0]
    rest = tokens[1:]

    # Binary operators
    if token in ['+', '-', '*', '/', '^',
                 '==', '!=', '<', '>', '<=', '>=']:
        rest = skip_expression(rest)
        rest = skip_expression(rest)
        return rest

    # Unary operators/functions
    elif token in ['sin', 'cos', 'exp', 'log', 'sqrt', 'isint',
                   'a=', 'b=', 'c=', 'f', 'g']:
        return skip_expression(rest)

    # Conditional
    elif token == 'if':
        rest = skip_expression(rest)   # condition
        rest = skip_expression(rest)   # true branch
        rest = skip_expression(rest)   # false branch
        return rest

    # Block
    elif token == 'block':
        if not rest:
            return []
        n, rest = evaluate(rest)
        for _ in range(int(n)):
            rest = skip_expression(rest)
        return rest

    # Curly-brace block
    elif token == '{':
        while rest and rest[0] != '}':
            rest = skip_expression(rest)
        if rest and rest[0] == '}':
            rest = rest[1:]
        return rest

    # Literals, variables, constants, function definitions
    else:
        return rest

def evaluate(tokens):
    """
    Recursively evaluate prefix notation expression.
    Returns (result, remaining_tokens)
    """
    if not tokens:
        return float('nan'), []
    
    token = tokens[0]
    rest = tokens[1:]

    # Integer check operator
    if token == 'isint':
        arg, rest = evaluate(rest)
        return (1.0 if float(arg).is_integer() else 0.0), rest
    
    # Exit command
    if token == 'exit':
        return 'EXIT', rest
    
    # Mathematical operators
    if token == '+':
        arg1, rest = evaluate(rest)
        arg2, rest = evaluate(rest)
        return arg1 + arg2, rest
    elif token == '-':
        arg1, rest = evaluate(rest)
        arg2, rest = evaluate(rest)
        return arg1 - arg2, rest
    elif token == '*':
        arg1, rest = evaluate(rest)
        arg2, rest = evaluate(rest)
        return arg1 * arg2, rest
    elif token == '/':
        arg1, rest = evaluate(rest)
        arg2, rest = evaluate(rest)
        if arg2 == 0:
            return float('nan'), rest
        return arg1 / arg2, rest
    elif token == '^':
        arg1, rest = evaluate(rest)
        arg2, rest = evaluate(rest)
        return math.pow(arg1, arg2), rest

    # Functions
    elif token == 'sin':
        arg, rest = evaluate(rest)
        return math.sin(arg), rest
    elif token == 'cos':
        arg, rest = evaluate(rest)
        return math.cos(arg), rest
    elif token == 'exp':
        arg, rest = evaluate(rest)
        return math.exp(arg), rest
    elif token == 'log':
        arg, rest = evaluate(rest)
        return math.log(arg), rest
    elif token == 'sqrt':
        arg, rest = evaluate(rest)
        return math.sqrt(arg), rest

    # Constants
    elif token == 'pi':
        return math.pi, rest
    
    # Step 2: Variable read operations
    elif token == 'a':
        return variables['a'], rest
    elif token == 'b':
        return variables['b'], rest
    elif token == 'c':
        return variables['c'], rest
    elif token == 'x':
        return variables['x'], rest
    
    # Step 2: Variable write operations
    elif token == 'a=':
        val, rest = evaluate(rest)
        variables['a'] = val
        return val, rest
    
    elif token == 'b=':
        val, rest = evaluate(rest)
        variables['b'] = val
        return val, rest
    
    elif token == 'c=':
        val, rest = evaluate(rest)
        variables['c'] = val
        return val, rest
    
    # Step 3: If-then-else expression
    elif token == 'if':
        condition, rest = evaluate(rest)

        if condition != 0:
            true_val, rest = evaluate(rest)
            rest = skip_expression(rest)   # skip false branch
            return true_val, rest
        else:
            rest = skip_expression(rest)   # skip true branch
            false_val, rest = evaluate(rest)
            return false_val, rest
    
    # Step 3: Logical operators (return 1 for true, 0 for false)
    elif token == '==':
        arg1, rest = evaluate(rest)
        arg2, rest = evaluate(rest)
        return 1.0 if arg1 == arg2 else 0.0, rest
    
    elif token == '!=':
        arg1, rest = evaluate(rest)
        arg2, rest = evaluate(rest)
        return 1.0 if arg1 != arg2 else 0.0, rest
    
    elif token == '<':
        arg1, rest = evaluate(rest)
        arg2, rest = evaluate(rest)
        return 1.0 if arg1 < arg2 else 0.0, rest
    
    elif token == '>':
        arg1, rest = evaluate(rest)
        arg2, rest = evaluate(rest)
        return 1.0 if arg1 > arg2 else 0.0, rest
    
    elif token == '<=':
        arg1, rest = evaluate(rest)
        arg2, rest = evaluate(rest)
        return 1.0 if arg1 <= arg2 else 0.0, rest
    
    elif token == '>=':
        arg1, rest = evaluate(rest)
        arg2, rest = evaluate(rest)
        return 1.0 if arg1 >= arg2 else 0.0, rest
    
    # Step 4: Function definition (f= and g=)
    elif token == 'f=':
        # Store the expression string (not evaluated)
        functions['f'] = ' '.join(rest)
        return 0.0, []  # Return 0 as per spec
    
    elif token == 'g=':
        functions['g'] = ' '.join(rest)
        return 0.0, []
    
    # Step 4: Function call (f and g)
    elif token == 'f':
        arg, rest = evaluate(rest)
        if functions['f'] is None:
            return float('nan'), rest
        # Save previous x value for recursion
        prev_x = variables['x']
        variables['x'] = arg
        func_expr = functions['f']
        result, _ = evaluate(tokenize(func_expr))
        variables['x'] = prev_x
        return result, rest
    elif token == 'g':
        arg, rest = evaluate(rest)
        if functions['g'] is None:
            return float('nan'), rest
        prev_x = variables['x']
        variables['x'] = arg
        func_expr = functions['g']
        result, _ = evaluate(tokenize(func_expr))
        variables['x'] = prev_x
        return result, rest
    
    # Step 5: Block expression
    elif token == 'block':
        # Execute multiple expressions, return last result, but if any is nan, return nan
        result = 0.0
        num_exprs, rest = evaluate(rest)  # Number of expressions in block
        num_exprs = int(num_exprs)
        for _ in range(num_exprs):
            result, rest = evaluate(rest)
            if math.isnan(result):
                return float('nan'), rest
        return result, rest

    # Step 5b: Curly brace block expression
    elif token == '{':
        # Evaluate expressions until matching '}'
        result = 0.0
        inner = rest
        while inner and inner[0] != '}':
            result, inner = evaluate(inner)
            if math.isnan(result):
                # If any expression is nan, return nan for the whole block
                # Find the closing '}' to skip the rest
                while inner and inner[0] != '}':
                    _, inner = evaluate(inner)
                if inner and inner[0] == '}':
                    inner = inner[1:]
                return float('nan'), inner
        if inner and inner[0] == '}':
            inner = inner[1:]  # skip the closing brace
        return result, inner
    
    # Numeric literal
    else:
        try:
            return float(token), rest
        except ValueError:
            print(f"Error: unknown token '{token}'")
            return float('nan'), rest

def format_result(value):
    """Format result for display - show integers without decimal if whole number."""
    if value == 'EXIT':
        return None
    if math.isnan(value):
        return 'nan'
    if value == int(value):
        return str(int(value))
    return str(value)

def main():
    """Main interpreter loop."""
    print("SPL Interpreter (type 'exit' to quit)")
    
    while True:
        try:
            user_input = input("spl> ").strip()
            if not user_input:
                continue

            tokens = tokenize(user_input)
            remaining = tokens
            while remaining:
                result, remaining = evaluate(remaining)
                if result == 'EXIT':
                    print("bye!")
                    return
                output = format_result(result)
                if output is not None:
                    print(output)
        except EOFError:
            print("\nbye!")
            break
        except KeyboardInterrupt:
            print("\nbye!")
            break

if __name__ == "__main__":
    main()