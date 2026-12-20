# Runs one Python answer in its own process and turns the result into plain rows,
# so it can be fingerprinted the same way as an SQL result.
# Usage: python3 py_runner.py <setup_file> <code_file> <result_file>
import contextlib
import io
import json
import sys


def to_plain(value):
    # One value -> plain Python (numbers rounded to 2 places, missing -> None, dates -> text).
    try:
        import pandas as pd
        if value is pd.NaT:
            return None
        if isinstance(value, pd.Timestamp):
            if value == value.normalize():
                return value.strftime("%Y-%m-%d")
            return value.isoformat()
        if isinstance(value, pd.Timedelta):
            return value.days
        if not isinstance(value, (list, tuple, dict, set)):
            try:
                if pd.isna(value):
                    return None
            except (TypeError, ValueError):
                pass
    except ImportError:
        pass
    if hasattr(value, "item") and not isinstance(value, (list, tuple, dict, set, str)):
        try:
            value = value.item()
        except (ValueError, AttributeError):
            pass
    if isinstance(value, bool):
        return value
    if isinstance(value, float):
        if value != value:
            return None
        value = round(value, 2)
        if value.is_integer():
            return int(value)
    return value


def keep_index(index):
    # Keep a pandas index only when it means something (a name, or labels that aren't 0, 1, 2...).
    import pandas as pd
    if isinstance(index, pd.MultiIndex) or index.name is not None:
        return True
    return not pd.api.types.is_integer_dtype(index.dtype)


def to_rows(answer):
    try:
        import pandas as pd
        if isinstance(answer, pd.DataFrame):
            frame = answer.reset_index() if keep_index(answer.index) else answer
            return [[to_plain(v) for v in row] for row in frame.itertuples(index=False)]
        if isinstance(answer, pd.Series):
            if keep_index(answer.index):
                return [[to_plain(k) for k in (key if isinstance(key, tuple) else (key,))] + [to_plain(v)]
                        for key, v in answer.items()]
            return [[to_plain(v)] for v in answer.tolist()]
        if isinstance(answer, pd.Index):
            return [[to_plain(v)] for v in answer.tolist()]
    except ImportError:
        pass
    if hasattr(answer, "tolist") and not isinstance(answer, (str, bytes)):
        answer = answer.tolist()
    if isinstance(answer, dict):
        return sorted([[to_plain(k), to_plain(v)] for k, v in answer.items()], key=json.dumps)
    if isinstance(answer, set):
        answer = sorted(answer, key=json.dumps)
    if isinstance(answer, (list, tuple)):
        rows = []
        for item in answer:
            if isinstance(item, (list, tuple)):
                rows.append([to_plain(v) for v in item])
            else:
                rows.append([to_plain(item)])
        return rows
    return [[to_plain(answer)]]


def main():
    setup_file, code_file, result_file = sys.argv[1], sys.argv[2], sys.argv[3]
    namespace = {"__name__": "__main__"}
    output = io.StringIO()
    result = {"error": None, "stdout": "", "rows": None, "has_answer": False}
    try:
        exec(compile(open(setup_file).read(), "setup", "exec"), namespace)
        with contextlib.redirect_stdout(output):
            exec(compile(open(code_file).read(), "your code", "exec"), namespace)
    except Exception as e:
        result["error"] = type(e).__name__ + ": " + str(e)
    result["stdout"] = output.getvalue()
    if result["error"] is None and "answer" in namespace:
        result["has_answer"] = True
        try:
            result["rows"] = to_rows(namespace["answer"])
        except Exception as e:
            result["error"] = "Couldn't read your answer: " + type(e).__name__ + ": " + str(e)
    json.dump(result, open(result_file, "w"), default=str)


if __name__ == "__main__":
    main()
