"""Small fail-closed Kubernetes deployment policy check, not a scanner."""
import argparse
import json
import sys
from pathlib import Path

def violations(manifest):
    if manifest.get("kind") != "Deployment":
        return ["Only Deployment manifests are supported"]
    try:
        spec = manifest["spec"]["template"]["spec"]
        containers = spec["containers"]
    except (KeyError, TypeError):
        return ["Missing pod specification or containers"]
    errors = []
    security = spec.get("securityContext", {})
    if security.get("runAsNonRoot") is not True:
        errors.append("Pod must require non-root execution")
    if security.get("seccompProfile", {}).get("type") != "RuntimeDefault":
        errors.append("Pod must use RuntimeDefault seccomp")
    if any(spec.get(key) is True for key in ("hostNetwork", "hostPID", "hostIPC")):
        errors.append("Host namespaces are not allowed")
    if not isinstance(containers, list) or not containers:
        return errors + ["At least one container is required"]
    for c in containers + spec.get("initContainers", []):
        name = c.get("name", "<unnamed>")
        s = c.get("securityContext", {})
        if s.get("privileged") is True or s.get("allowPrivilegeEscalation") is not False:
            errors.append(f"{name}: privileged or privilege escalation enabled")
        if s.get("runAsUser") == 0 or s.get("runAsNonRoot") is False:
            errors.append(f"{name}: root execution explicitly configured")
        if s.get("readOnlyRootFilesystem") is not True:
            errors.append(f"{name}: root filesystem must be read-only")
        if "ALL" not in s.get("capabilities", {}).get("drop", []) or s.get("capabilities", {}).get("add"):
            errors.append(f"{name}: drop all capabilities and add none")
        for field in ("requests", "limits"):
            if not all(c.get("resources", {}).get(field, {}).get(key) for key in ("cpu", "memory")):
                errors.append(f"{name}: {field} must specify CPU and memory")
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        errors = violations(json.loads(args.manifest.read_text()))
    except (ValueError, TypeError, AttributeError, OSError) as exc:
        errors = [f"Unable to evaluate deployment: {exc}"]
    print(json.dumps({"passed": not errors, "violations": errors}, indent=2))
    return int(bool(errors))

if __name__ == "__main__":
    sys.exit(main())
