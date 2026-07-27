#!/usr/bin/env python3
import argparse
import ast
import csv
import json
import math
import re
import statistics
import sys
import time
from pathlib import Path


class PlanError(Exception):
    pass


def load_yaml(path):
    try:
        import yaml
    except ImportError as exc:
        raise PlanError("missing dependency: PyYAML. Install with: python -m pip install pyyaml") from exc
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise PlanError("plan must be a YAML mapping")
    return data


def require_path(data, path):
    cur = data
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur or cur[key] in (None, ""):
            raise PlanError(f"missing required field: {path}")
        cur = cur[key]
    return cur


def as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def validate_plan(plan, mode="quick"):
    common_required = [
        "version",
        "transport.type",
        "transport.port",
        "transport.baud",
        "protocol.commands.set",
        "protocol.commands.telemetry",
        "protocol.telemetry.format",
        "parameters",
        "safety",
    ]
    strict_required = [
        "strategy.goal",
        "strategy.tune_order",
        "strategy.baseline.sample_s",
        "strategy.trial.sample_s",
        "strategy.score",
    ]
    required = common_required + (strict_required if mode == "strict" else [])
    for item in required:
        require_path(plan, item)
    if plan["transport"]["type"] != "serial":
        raise PlanError("only transport.type=serial is implemented")
    if not isinstance(plan["parameters"], list) or not plan["parameters"]:
        raise PlanError("parameters must be a non-empty list")
    names = set()
    for idx, param in enumerate(plan["parameters"]):
        param_required = ("name", "min", "max", "step", "initial") if mode == "strict" else ("name", "min", "max")
        for key in param_required:
            if key not in param:
                raise PlanError(f"parameters[{idx}] missing {key}")
        names.add(str(param["name"]))
    group_names = set()
    strategy = plan.get("strategy", {}) or {}
    for idx, group in enumerate(strategy.get("parameter_groups", []) or []):
        if "name" not in group or "members" not in group:
            raise PlanError(f"strategy.parameter_groups[{idx}] requires name and members")
        group_names.add(str(group["name"]))
        for member in group["members"]:
            if str(member) not in names:
                raise PlanError(f"parameter group {group['name']} references unknown parameter: {member}")
    for name in strategy.get("tune_order", []):
        if str(name) not in names and str(name) not in group_names:
            raise PlanError(f"strategy.tune_order references unknown parameter or group: {name}")
    return True


def render(template, **values):
    try:
        return str(template).format(**values)
    except KeyError as exc:
        raise PlanError(f"command template missing placeholder value: {exc}") from exc


def parse_line(line, telemetry):
    fmt = telemetry.get("format", "key_value")
    line = line.strip()
    if not line:
        return None
    if fmt == "json":
        obj = json.loads(line)
        return obj if isinstance(obj, dict) else None
    if fmt == "csv":
        fields = telemetry.get("fields")
        if not fields:
            raise PlanError("csv telemetry requires protocol.telemetry.fields")
        row = next(csv.reader([line]))
        return {fields[i]: coerce(row[i]) for i in range(min(len(fields), len(row)))}
    if fmt == "regex":
        pattern = telemetry.get("pattern")
        if not pattern:
            raise PlanError("regex telemetry requires protocol.telemetry.pattern")
        match = re.search(pattern, line)
        return {k: coerce(v) for k, v in match.groupdict().items()} if match else None
    if fmt == "key_value":
        pairs = re.findall(r"([A-Za-z_][A-Za-z0-9_]*)=([^\s]+)", line)
        if not pairs:
            return None
        parsed = {}
        for key, value in pairs:
            parsed[key] = coerce(value)
            if "," in value:
                for idx, part in enumerate(value.split(",")):
                    parsed[f"{key}_{idx}"] = coerce(part)
        return parsed
    raise PlanError(f"unsupported telemetry format: {fmt}")


def coerce(value):
    text = str(value).strip()
    try:
        if re.fullmatch(r"[-+]?\d+", text):
            return int(text)
        if re.fullmatch(r"[-+]?(\d+\.\d*|\d*\.\d+)([eE][-+]?\d+)?", text):
            return float(text)
    except ValueError:
        pass
    return text


def summarize(samples):
    if not samples:
        return {}
    keys = set().union(*(s.keys() for s in samples))
    out = {"samples": len(samples)}
    for key in sorted(keys):
        values = [s[key] for s in samples if key in s]
        nums = [float(v) for v in values if isinstance(v, (int, float)) and math.isfinite(float(v))]
        if nums:
            out[f"{key}_avg"] = sum(nums) / len(nums)
            out[f"{key}_min"] = min(nums)
            out[f"{key}_max"] = max(nums)
            out[f"{key}_pp"] = max(nums) - min(nums)
            out[f"{key}_stdev"] = statistics.pstdev(nums) if len(nums) > 1 else 0.0
        if values:
            out[f"{key}_last"] = values[-1]
            out[key] = values[-1]
    return out


ALLOWED_AST = {
    ast.Expression, ast.BoolOp, ast.BinOp, ast.UnaryOp, ast.Compare, ast.Name, ast.Load,
    ast.Constant, ast.And, ast.Or, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Pow,
    ast.USub, ast.UAdd, ast.Not, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE,
    ast.Call,
}
SAFE_FUNCS = {"abs": abs, "min": min, "max": max, "round": round}


def safe_eval(expr, namespace):
    tree = ast.parse(str(expr), mode="eval")
    for node in ast.walk(tree):
        if type(node) not in ALLOWED_AST:
            raise PlanError(f"unsafe expression: {expr}")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in SAFE_FUNCS or node.keywords:
                raise PlanError(f"unsafe expression: {expr}")
    return eval(compile(tree, "<expr>", "eval"), {"__builtins__": {}}, {**SAFE_FUNCS, **dict(namespace)})


def term_score(term, summary):
    if isinstance(term, str):
        field, weight = term, 1.0
    elif isinstance(term, dict):
        field = term.get("field")
        weight = float(term.get("weight", 1.0))
    else:
        raise PlanError(f"invalid score term: {term}")
    if field not in summary:
        raise PlanError(f"score field not found in telemetry summary: {field}")
    value = summary[field]
    if not isinstance(value, (int, float)):
        raise PlanError(f"score field is not numeric: {field}")
    return float(value) * weight


def score_summary(summary, score_cfg):
    total = 0.0
    for term in score_cfg.get("maximize", []) or []:
        total += term_score(term, summary)
    for term in score_cfg.get("minimize", []) or []:
        total -= term_score(term, summary)
    return total


def constraints_ok(summary, constraints):
    failed = []
    for expr in constraints or []:
        try:
            if not bool(safe_eval(expr, summary)):
                failed.append(str(expr))
        except Exception as exc:
            failed.append(f"{expr} ({exc})")
    return failed


def hard_failures(summary, constraints=None, abort_if=None):
    failed = constraints_ok(summary, constraints)
    for expr in abort_if or []:
        try:
            if bool(safe_eval(expr, summary)):
                failed.append(f"abort_if: {expr}")
        except Exception as exc:
            failed.append(f"abort_if: {expr} ({exc})")
    return failed


class SerialSession:
    def __init__(self, plan):
        try:
            import serial
        except ImportError as exc:
            raise PlanError("missing dependency: pyserial. Install with: python -m pip install pyserial") from exc
        t = plan["transport"]
        self.serial_mod = serial
        self.port = t["port"]
        self.baud = int(t["baud"])
        self.timeout = float(t.get("timeout_s", 1.0))
        self.eol = t.get("line_ending", "\r\n").encode("utf-8").decode("unicode_escape")
        self.ser = None

    def __enter__(self):
        self.ser = self.serial_mod.Serial(self.port, self.baud, timeout=self.timeout)
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.ser:
            self.ser.close()

    def send(self, command):
        self.ser.write((command + self.eol).encode("utf-8"))
        self.ser.flush()

    def readline(self):
        return self.ser.readline().decode("utf-8", errors="replace").strip()


def render_context(plan, extra=None):
    project = plan.get("project", {}) or {}
    context = {
        "project_root": project.get("root", ""),
    }
    if extra:
        context.update(extra)
    return context


def run_commands(session, commands, context=None):
    replies = []
    for command in as_list(commands):
        if not command:
            continue
        text = render(command, **(context or {}))
        session.send(text)
        replies.append({"command": text, "reply": session.readline()})
    return replies


def ensure_operator_checks(checks, confirmed=False, label="operator_checks"):
    pending = []
    for item in as_list(checks):
        if isinstance(item, dict):
            required = item.get("required", True)
            ok = item.get("confirmed", False)
            text = item.get("prompt") or item.get("name") or str(item)
        else:
            required = True
            ok = False
            text = str(item)
        if required and not (ok or confirmed):
            pending.append(text)
    if pending:
        raise PlanError(f"{label} require operator confirmation: {pending}")


def wait_for_steady(session, plan):
    cfg = plan.get("strategy", {}).get("steady_when", {}) or {}
    conditions = cfg.get("conditions", []) or []
    max_wait_s = float(cfg.get("max_wait_s", 0) or 0)
    if not conditions or max_wait_s <= 0:
        return None
    sample_s = float(cfg.get("sample_s", 2) or 2)
    deadline = time.time() + max_wait_s
    last_summary = None
    while time.time() < deadline:
        summary = collect_window(session, plan, sample_s, cfg.get("settle_s", 0))
        last_summary = summary
        if not constraints_ok(summary, conditions):
            return summary
    raise PlanError(f"steady_when not reached before timeout: {last_summary}")


def collect_window(session, plan, seconds, settle_s=0):
    protocol = plan["protocol"]
    command = protocol["commands"]["telemetry"]
    telemetry = protocol["telemetry"]
    required = telemetry.get("required_fields", []) or []
    if settle_s:
        time.sleep(float(settle_s))
    deadline = time.time() + float(seconds)
    samples = []
    while time.time() < deadline:
        session.send(command)
        line = session.readline()
        parsed = parse_line(line, telemetry)
        if parsed is None:
            continue
        missing = [f for f in required if f not in parsed]
        if missing:
            raise PlanError(f"telemetry missing required fields {missing}: {line}")
        samples.append(parsed)
    if not samples:
        raise PlanError("no telemetry samples collected")
    return summarize(samples)


def set_param(session, plan, name, value):
    command = render(plan["protocol"]["commands"]["set"], name=name, key=name, value=value)
    session.send(command)
    return session.readline()


def readback_params(session, plan, names):
    template = (plan.get("protocol", {}).get("commands", {}) or {}).get("get")
    if not template:
        return []
    replies = []
    for name in names:
        command = render(template, name=name, key=name)
        session.send(command)
        replies.append({"name": name, "command": command, "reply": session.readline()})
    return replies


def evaluation_contexts(plan, operator_confirmed=False):
    strategy = plan.get("strategy", {}) or {}
    stages = strategy.get("stages") or [{"name": "default"}]
    points = strategy.get("operating_points") or [{"name": "default"}]
    contexts = []
    for stage in stages:
        ensure_operator_checks(stage.get("operator_checks", []), operator_confirmed, f"stage {stage.get('name', 'unnamed')}")
        for point in points:
            ensure_operator_checks(point.get("operator_checks", []), operator_confirmed, f"operating point {point.get('name', 'unnamed')}")
            contexts.append((stage, point))
    return contexts


def collect_evaluation(session, plan, window_cfg, operator_confirmed=False):
    strategy = plan.get("strategy", {}) or {}
    score_cfg = strategy.get("score", {}) or {}
    safety = plan.get("safety", {}) or {}
    windows = []
    scores = []
    command_log = []
    for stage, point in evaluation_contexts(plan, operator_confirmed):
        context = render_context(plan, {"stage": stage.get("name", "default"), "operating_point": point.get("name", "default")})
        command_log.extend(run_commands(session, stage.get("pre_commands", []), context))
        command_log.extend(run_commands(session, point.get("pre_commands", []), context))
        steady = wait_for_steady(session, plan)
        summary = collect_window(session, plan, window_cfg.get("sample_s", 5), window_cfg.get("settle_s", 0))
        summary["stage"] = stage.get("name", "default")
        summary["operating_point"] = point.get("name", "default")
        constraints = []
        constraints.extend(score_cfg.get("constraints", []) or [])
        constraints.extend(stage.get("constraints", []) or [])
        constraints.extend(point.get("constraints", []) or [])
        failed = hard_failures(summary, constraints, safety.get("abort_if", []) or [])
        item = {"stage": summary["stage"], "operating_point": summary["operating_point"], "summary": summary}
        if steady:
            item["steady"] = steady
        if failed:
            item["failed"] = failed
            return {"score": None, "failed": failed, "windows": windows + [item], "command_log": command_log}
        item_score = score_summary(summary, score_cfg)
        item["score"] = item_score
        windows.append(item)
        scores.append(item_score)
    score = sum(scores) / len(scores) if scores else None
    return {"score": score, "failed": [], "windows": windows, "command_log": command_log}


def parameter_groups(plan):
    groups = {}
    params = {str(p["name"]): dict(p) for p in plan["parameters"]}
    for group in plan.get("strategy", {}).get("parameter_groups", []) or []:
        groups[str(group["name"])] = [str(member) for member in group["members"]]
    return params, groups


def candidate_values(params, current, item_name, direction, groups):
    members = groups.get(item_name, [item_name])
    values = {}
    for member in members:
        p = params[member]
        value = current[member] + direction * p["step"]
        if value < p["min"] or value > p["max"]:
            return None
        values[member] = value
    return values


def apply_values(session, plan, values):
    replies = []
    for name, value in values.items():
        replies.append({"name": name, "value": value, "reply": set_param(session, plan, name, value)})
    return replies


def verify_rollback(session, plan, operator_confirmed=False):
    sample_s = (plan.get("strategy", {}).get("rollback", {}) or {}).get("verify_sample_s")
    if not sample_s:
        return None
    result = collect_evaluation(session, plan, {"sample_s": sample_s, "settle_s": 0}, operator_confirmed)
    if result.get("failed"):
        raise PlanError(f"rollback verification failed: {result['failed']}")
    return result


def run_quick_probe(plan):
    validate_plan(plan, mode="quick")
    sample_s = float((plan.get("quick", {}) or {}).get("sample_s", 3))
    settle_s = float((plan.get("quick", {}) or {}).get("settle_s", 0))
    with SerialSession(plan) as session:
        summary = collect_window(session, plan, sample_s, settle_s)
    return {"mode": "quick", "summary": summary}


def run_plan(plan, operator_confirmed=False):
    validate_plan(plan, mode="strict")
    params, groups = parameter_groups(plan)
    tune_order = [str(p) for p in plan["strategy"].get("tune_order", [])]
    forbidden = set(str(p) for p in plan.get("safety", {}).get("forbidden_parameters", []) or [])
    trial_cfg = plan["strategy"].get("trial", {})
    baseline_cfg = plan["strategy"].get("baseline", {})
    telemetry_control = plan["strategy"].get("telemetry_control", {}) or {}
    max_steps = int(trial_cfg.get("max_steps", 1))
    current = {name: params[name]["initial"] for name in params}
    accepted = []
    rejected = []
    command_log = []
    readback = []
    baseline = None
    with SerialSession(plan) as session:
        try:
            ensure_operator_checks(plan.get("safety", {}).get("operator_checks", []), operator_confirmed, "safety")
            command_log.extend(run_commands(session, telemetry_control.get("pre_run_commands", []), render_context(plan)))
            readback = readback_params(session, plan, current.keys())
            baseline = collect_evaluation(session, plan, baseline_cfg, operator_confirmed)
            if baseline.get("failed"):
                raise PlanError(f"baseline violates constraints: {baseline['failed']}")
            best_score = baseline["score"]
            for _ in range(max_steps):
                improved = False
                for item_name in tune_order:
                    members = groups.get(item_name, [item_name])
                    if any(member in forbidden for member in members):
                        continue
                    for direction in (1, -1):
                        values = candidate_values(params, current, item_name, direction, groups)
                        if values is None:
                            continue
                        old_values = {name: current[name] for name in values}
                        context = render_context(plan, {"parameter": item_name, "direction": direction})
                        command_log.extend(run_commands(session, telemetry_control.get("pre_trial_commands", []), context))
                        set_replies = apply_values(session, plan, values)
                        result = collect_evaluation(session, plan, trial_cfg, operator_confirmed)
                        if not result.get("failed") and result["score"] > best_score:
                            current.update(values)
                            best_score = result["score"]
                            improved = True
                            accepted.append({
                                "name": item_name,
                                "values": values,
                                "score": result["score"],
                                "windows": result["windows"],
                                "set_replies": set_replies,
                            })
                        else:
                            rollback_replies = apply_values(session, plan, old_values)
                            rollback_verify = verify_rollback(session, plan, operator_confirmed)
                            rejected.append({
                                "name": item_name,
                                "values": values,
                                "score": result.get("score"),
                                "failed": result.get("failed", []),
                                "rollback_replies": rollback_replies,
                                "rollback_verify": rollback_verify,
                            })
                        command_log.extend(result.get("command_log", []))
                        command_log.extend(run_commands(session, telemetry_control.get("post_trial_commands", []), context))
                if not improved:
                    break
        finally:
            command_log.extend(run_commands(session, telemetry_control.get("post_run_commands", []), render_context(plan)))
    return {
        "best_score": best_score,
        "current": current,
        "baseline": baseline,
        "readback": readback,
        "accepted": accepted,
        "rejected": rejected,
        "command_log": command_log,
    }


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    parser.add_argument("--mode", choices=("quick", "strict"), default="quick")
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--confirm-operator-checks", action="store_true")
    args = parser.parse_args(argv)
    try:
        plan = load_yaml(args.plan)
        validate_plan(plan, mode=args.mode)
        if args.validate or not args.run:
            print(f"OK plan validated mode={args.mode}")
            return 0
        if args.mode == "quick":
            result = run_quick_probe(plan)
        else:
            result = run_plan(plan, operator_confirmed=args.confirm_operator_checks)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except PlanError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
