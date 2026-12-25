"""
Convert LaTeX into readable, single-line Unicode mathematics.

pylatexenc does most of the work. This module covers the places where
its output would change or lose the meaning of a formula.
"""

import re

from pylatexenc.latex2text import (
    LatexNodes2Text,
    MacroTextSpec,
    get_default_latex_context_db,
)


# Temporary markers, resolved by _tidy() once the neighbours are known.
FUNCTION = "\x00"
FRACTION_START = "\x01"
FRACTION_END = "\x02"

FUNCTIONS = (
    "sin", "cos", "tan", "sec", "cosec", "csc", "cot",
    "arcsin", "arccos", "arctan", "sinh", "cosh", "tanh",
    "ln", "log", "exp",
)

SYMBOLS = {
    "ne": "≠",
    "iff": " ⇔ ",
}

# A number or letter, optionally with simple powers or subscripts.
ATOM = re.compile(r"(\d+(\.\d+)?|[^\W\d_])([_^]\w)*")

SUPERSCRIPTS = str.maketrans("0123456789n", "⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ")


def _is_bracketed(text: str) -> bool:
    """Check that one pair of brackets (or a root) encloses the text."""
    text = re.sub(r"^[⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ]*√", "", text)

    if not text.startswith("("):
        return False

    depth = 0

    for index, character in enumerate(text):
        depth += {"(": 1, ")": -1}.get(character, 0)

        if depth == 0:
            return index == len(text) - 1

    return False


def _is_atom(text: str) -> bool:
    return bool(ATOM.fullmatch(text)) or _is_bracketed(text)


def _has_loose_operator(text: str) -> bool:
    """Check for spaces or +, -, = and so on outside any brackets."""
    depth = 0

    for character in text:
        depth += {"(": 1, ")": -1}.get(character, 0)

        if depth == 0 and character in " +-±∓=×÷·/":
            return True

    return False


def _tidy(text: str) -> str:
    """Space function names and bracket fractions that are multiplied."""
    # A fraction as a function's argument: "sin(π/6)".
    text = re.sub(
        r"\x00(\w+)\x00\x01([^\x01\x02]*)\x02",
        "\x00\\1\x00(\\2)",
        text,
    )

    # "tanAtanB" becomes "tan A tan B", but "sin(x)" and "sin^2" stay.
    text = re.sub(rf"(?<=[^\s(\[{{^_\-+=/\x00\x01]){FUNCTION}(?=[^\W_])", " ", text)
    text = re.sub(rf"{FUNCTION}(\w+){FUNCTION}(?=[^\W_]|\x00)", r"\1 ", text)
    text = text.replace(FUNCTION, "")

    # "1/2r" would be ambiguous, so write "(1/2)r".
    pattern = re.compile(r"\x01([^\x01\x02]*)\x02(?=([\w(√]?))")

    while pattern.search(text):
        text = pattern.sub(
            lambda m: f"({m[1]})" if m[2] else m[1],
            text,
        )

    return text


def _argument(node, index: int, converter: LatexNodes2Text) -> str:
    argument = node.nodeargd.argnlist[index]

    return _tidy(converter.nodelist_to_text([argument])).strip()


def _fraction(node, l2tobj: LatexNodes2Text) -> str:
    top = _argument(node, 0, l2tobj)
    bottom = _argument(node, 1, l2tobj)

    if not _is_atom(top) and _has_loose_operator(top):
        top = f"({top})"

    # A single word such as \text{hyp} needs no brackets.
    is_word = r"\text{" in node.nodeargd.argnlist[1].latex_verbatim()

    if not _is_atom(bottom) and (not is_word or _has_loose_operator(bottom)):
        bottom = f"({bottom})"

    return f"{FRACTION_START}{top}/{bottom}{FRACTION_END}"


def _root(node, l2tobj: LatexNodes2Text) -> str:
    radicand = _argument(node, 1, l2tobj)

    if node.nodeargd.argnlist[0] is None:
        return f"√({radicand})"

    index = _argument(node, 0, l2tobj).strip("[]")

    if all(character in "0123456789n" for character in index):
        return f"{index.translate(SUPERSCRIPTS)}√({radicand})"

    return f"root[{index}]({radicand})"


def _vector(node, l2tobj: LatexNodes2Text) -> str:
    # A combining arrow over every letter, e.g. A⃗B⃗.
    return "".join(f"{c}\u20d7" for c in _argument(node, 0, l2tobj))


def _create_converter() -> LatexNodes2Text:
    context = get_default_latex_context_db()

    context.add_context_category(
        "member",
        prepend=True,
        macros=[
            MacroTextSpec("frac", simplify_repl=_fraction),
            MacroTextSpec("sqrt", simplify_repl=_root),
            MacroTextSpec("overrightarrow", simplify_repl=_vector),
            *(
                MacroTextSpec(name, f"{FUNCTION}{name}{FUNCTION}")
                for name in FUNCTIONS
            ),
            *(MacroTextSpec(name, text) for name, text in SYMBOLS.items()),
        ],
    )

    return LatexNodes2Text(math_mode="text", latex_context=context)


CONVERTER = _create_converter()


def _closing_brace(formula: str, start: int) -> int | None:
    depth = 0

    for index in range(start, len(formula)):
        depth += {"{": 1, "}": -1}.get(formula[index], 0)

        if depth == 0:
            return index

    return None


def _bracket_scripts(formula: str) -> str:
    """Keep the grouping of a^{m+n}, which would otherwise read a^m+n."""
    match = re.search(r"(?<!\\)[\^_]\{", formula)

    if not match:
        return formula

    start = match.end() - 1
    end = _closing_brace(formula, start)

    if end is None:
        return formula

    inner = _bracket_scripts(formula[start + 1:end])
    text = _tidy(CONVERTER.latex_to_text(f"${inner}$")).strip()

    if not _is_atom(text):
        inner = f"({inner})"

    return (
        formula[:start]
        + "{" + inner + "}"
        + _bracket_scripts(formula[end + 1:])
    )


def convert_latex(formula: str) -> str:
    """Convert LaTeX into readable Unicode mathematics."""
    try:
        # \tfrac and \dfrac only differ from \frac in their size.
        source = re.sub(r"\\[td]frac(?![a-zA-Z])", r"\\frac", formula)
        source = re.sub(r"\\[td]frac(\d)(\d)", r"\\frac{\1}{\2}", source)
        source = re.sub(r"\\frac\s*(\d)\s*(\d)", r"\\frac{\1}{\2}", source)
        source = re.sub(r"\\[lr]vert(?![a-zA-Z])\s*", "|", source)
        source = re.sub(r"\^\s*(\{\\circ\}|\\circ(?![a-zA-Z]))", "°", source)
        # Treat \operatorname{cosec} like the built-in \sec and \cot.
        source = re.sub(
            r"\\operatorname\*?\{(\w+)\}",
            lambda m: f"\\{m[1]}{{}}" if m[1] in FUNCTIONS else m[1],
            source,
        )
        source = _bracket_scripts(source)

        return _tidy(CONVERTER.latex_to_text(f"${source}$")).strip()
    except Exception:
        return formula
