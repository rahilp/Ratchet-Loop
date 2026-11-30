#!/usr/bin/env python3
"""Doctor must not claim a Claude Code or Codex plugin is loaded unless it can see one.

    python3 tests/test_doctor_plugin.py

The old doctor line always appended "(or installed as a plugin — hooks/hooks.json)" for claude and
codex. These checks use a temp HOME and never read the real user's Claude or Codex config.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import _tmp

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "skills" / "ratchet-orchestrator" / "scripts" / "ratchet.py"
PASS = FAIL = 0
SCRUB = ("RATCHET_ROLE", "RATCHET_HUMAN_OVERRIDE", "RATCHET_ROOT", "RATCHET_HOST_PROVIDER", "CLAUDECODE",
         "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_PLUGIN_ROOT", "CLAUDE_CODE_PLUGIN_DIRS", "CLAUDE_CODE_PLUGIN_CACHE_DIR",
         "CODEX_SANDBOX", "CODEX_THREAD_ID", "CODEX_SANDBOX_NETWORK_DISABLED", "GEMINI_CLI", "COPILOT_CLI",
         "GITHUB_COPILOT_CLI", "CODEX_HOME", "COPILOT_HOME")
HOOKS = {
    "hooks": {
        "Stop": [{"hooks": [{"type": "command", "command":
                             "python3 \"${CLAUDE_PLUGIN_ROOT}/skills/ratchet-orchestrator/scripts/ratchet.py\" hook stop --host auto"}]}]
    }
}


def check(name, cond, detail=""):
    global PASS, FAIL
    PASS, FAIL = (PASS + 1, FAIL) if cond else (PASS, FAIL + 1)
    print(f"  {'✓' if cond else '✗'} {name}" + ("" if cond else f"   {str(detail)[:400]}"))


def make_env(host="claude", **extra):
    home = Path(_tmp.mkdtemp(prefix="ratchet-docplug-home-"))
    env = {k: v for k, v in os.environ.items() if k not in SCRUB}
    env.update(HOME=str(home), RATCHET_HOME=str(home / "rh"), CODEX_HOME=str(home / "codexhome"),
               COPILOT_HOME=str(home / "copilothome"), RATCHET_HOST_PROVIDER={"claude": "anthropic", "codex": "openai"}[host])
    env.update(extra)
    return env, home


def project():
    d = Path(_tmp.mkdtemp(prefix="ratchet-docplug-p-"))
    subprocess.run(["git", "init", "-q"], cwd=d, capture_output=True, text=True)
    return d


def run(d, env, *args):
    return subprocess.run([sys.executable, str(LAUNCHER), *args], cwd=d, capture_output=True, text=True, env=env)


def host_line(text, host):
    prefix = f"  {host:<8} "
    for line in text.splitlines():
        if line.startswith(prefix):
            return line
    return ""


def plugin_tree(path: Path, name="ratchet-loop", command="ratchet.py"):
    path.mkdir(parents=True, exist_ok=True)
    (path / ".claude-plugin").mkdir(exist_ok=True)
    (path / ".codex-plugin").mkdir(exist_ok=True)
    (path / "hooks").mkdir(exist_ok=True)
    (path / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": name, "version": "1.14.0"}))
    (path / ".codex-plugin" / "plugin.json").write_text(json.dumps({
        "name": name, "version": "1.14.0", "hooks": "./hooks/hooks.json", "skills": "./skills/"}))
    body = json.loads(json.dumps(HOOKS))
    body["hooks"]["Stop"][0]["hooks"][0]["command"] = body["hooks"]["Stop"][0]["hooks"][0]["command"].replace(
        "ratchet.py", command)
    (path / "hooks" / "hooks.json").write_text(json.dumps(body))
    return path


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))


def claude_install(home: Path, plugin: Path, plugin_id="ratchet-loop@local", scope="user", project_path=None):
    entry = {"scope": scope, "installPath": str(plugin), "version": "1.14.0"}
    if project_path is not None:
        entry["projectPath"] = str(project_path)
    write_json(home / ".claude" / "plugins" / "installed_plugins.json",
               {"version": 2, "plugins": {plugin_id: [entry]}})


def main():
    print("Manifests")
    claude = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    codex = json.loads((ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    hooks = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    check("Claude plugin.json does not set hooks, so default hooks/hooks.json is the only plugin registration",
          "hooks" not in claude, sorted(claude))
    check("Codex plugin.json hooks and skills paths stay ./hooks/hooks.json and ./skills/",
          codex.get("hooks") == "./hooks/hooks.json" and codex.get("skills") == "./skills/", codex)
    check("hooks.json still registers Stop, UserPromptSubmit, and PreToolUse",
          set((hooks.get("hooks") or {})) == {"Stop", "UserPromptSubmit", "PreToolUse"}, hooks)
    check("no marketplace.json was added",
          not (ROOT / ".claude-plugin" / "marketplace.json").exists()
          and not (ROOT / ".agents" / "plugins" / "marketplace.json").exists())

    print("No unverified plugin claim")
    env, home = make_env()
    d = project()
    r = run(d, env, "doctor")
    cl, cx, cp = host_line(r.stdout, "claude"), host_line(r.stdout, "codex"), host_line(r.stdout, "copilot")
    check("bare doctor exits 0 and does not claim a plugin",
          r.returncode == 0 and "installed as a plugin" not in r.stdout and "Traceback" not in r.stderr
          and "not installed" in cl and "not installed" in cx and "not installed" in cp
          and "plugin directory" not in r.stdout, r.stdout[-400:] + r.stderr[-200:])
    (d / "hooks").mkdir()
    (d / "hooks" / "hooks.json").write_text(json.dumps(HOOKS))
    r = run(d, env, "doctor")
    check("a hooks.json in the project is not treated as a loaded plugin",
          "not installed" in host_line(r.stdout, "claude") and "plugin directory" not in r.stdout, r.stdout)

    print("Claude install record")
    env, home = make_env()
    d = project()
    plug = plugin_tree(home / "plug")
    claude_install(home, plug)
    write_json(home / ".claude" / "settings.json", {"enabledPlugins": {"ratchet-loop@local": True}})
    r = run(d, env, "doctor")
    line = host_line(r.stdout, "claude")
    j = json.loads(run(d, env, "doctor", "--json").stdout)
    check("enabled install record names the plugin directory and does not say the session loaded it",
          r.returncode == 0 and str(plug) in line and "session load is unchecked" in line
          and "installed as a plugin" not in r.stdout and "not installed" not in line, line)
    check("doctor --json counts that directory as installed for claude, without a new key",
          j.get("hooks") == {"host": "claude", "installed": True, "heartbeat_seen": False, "fresh": False,
                             "enforcing": False, "prompt_hook": False, "missing": False}, j)
    check("copilot stays install-hooks only while a Claude plugin is present",
          "not installed" in host_line(r.stdout, "copilot") and "plugin" not in host_line(r.stdout, "copilot"),
          host_line(r.stdout, "copilot"))

    write_json(d / ".claude" / "settings.local.json", {"enabledPlugins": {"ratchet-loop@local": False}})
    r = run(d, env, "doctor")
    j = json.loads(run(d, env, "doctor", "--json").stdout)
    check("project-local enabledPlugins false overrides a user true",
          "plugin directory" not in host_line(r.stdout, "claude") and j["hooks"]["installed"] is False,
          host_line(r.stdout, "claude"))
    (d / ".claude" / "settings.local.json").unlink()

    write_json(home / ".claude" / "settings.json", {"enabledPlugins": {"ratchet-loop@local": False}})
    r = run(d, env, "doctor")
    j = json.loads(run(d, env, "doctor", "--json").stdout)
    check("enabledPlugins false is not reported as a plugin directory",
          "not installed" in host_line(r.stdout, "claude") and "plugin directory" not in r.stdout
          and j["hooks"]["installed"] is False, host_line(r.stdout, "claude"))

    write_json(home / ".claude" / "settings.json", {"enabledPlugins": {"ratchet-loop@local": True}})
    write_json(home / ".claude" / "plugins" / "installed_plugins.json", {"version": 2, "plugins": {
        "ratchet-loop@local": [{"scope": "project", "projectPath": str(home / "elsewhere"), "installPath": str(plug),
                                "version": "1.14.0"}]}})
    r = run(d, env, "doctor")
    check("a project install for another directory is not this project's plugin",
          "not installed" in host_line(r.stdout, "claude") and str(plug) not in host_line(r.stdout, "claude"),
          host_line(r.stdout, "claude"))

    write_json(home / ".claude" / "settings.json", {"enabledPlugins": {"ratchet-loop@local": True}})
    write_json(home / ".claude" / "plugins" / "installed_plugins.json", "{not json")
    r = run(d, env, "doctor")
    check("a corrupt install record exits 0 and does not claim a directory",
          r.returncode == 0 and "Traceback" not in r.stderr and "plugin directory" not in host_line(r.stdout, "claude")
          and "no Ratchet Loop plugin copy was found" in host_line(r.stdout, "claude"),
          (r.returncode, host_line(r.stdout, "claude"), r.stderr[-200:]))

    other = plugin_tree(home / "other", name="not-ratchet")
    claude_install(home, other)
    r = run(d, env, "doctor")
    check("a directory whose manifest name is not ratchet-loop does not count",
          str(other) not in r.stdout and "plugin directory" not in host_line(r.stdout, "claude"), r.stdout)

    env, home = make_env()
    d = project()
    plug = plugin_tree(home / "plug-default")
    claude_install(home, plug)
    r = run(d, env, "doctor")
    check("an install record with no enabledPlugins entry follows Claude's default of on",
          str(plug) in host_line(r.stdout, "claude") and "default for an unset plugin is on" in host_line(r.stdout, "claude"),
          host_line(r.stdout, "claude"))

    env, home = make_env()
    d = project()
    plug = plugin_tree(home / ".claude" / "skills" / "ratchet-loop")
    r = run(d, env, "doctor")
    check("a skills-directory plugin is reported from the directory itself",
          str(plug) in host_line(r.stdout, "claude") and "skills directory" in host_line(r.stdout, "claude"),
          host_line(r.stdout, "claude"))

    print("Both sources")
    env, home = make_env()
    d = project()
    plug = plugin_tree(home / "plug")
    claude_install(home, plug)
    write_json(home / ".claude" / "settings.json", {"enabledPlugins": {"ratchet-loop@local": True}})
    inst = run(d, env, "install-hooks", "--host", "claude", "--scope", "project")
    r = run(d, env, "doctor")
    check("install-hooks still writes the project settings path",
          inst.returncode == 0 and (d / ".claude" / "settings.json").exists(), inst.stderr[-200:])
    check("doctor warns when the CLI config and a plugin directory are both present",
          "project:" in host_line(r.stdout, "claude") and str(plug) in host_line(r.stdout, "claude")
          and any(line.startswith("  ! claude:") and "both can run" in line and str(plug) in line
                  for line in r.stdout.splitlines()), r.stdout)

    print("Codex cache")
    env, home = make_env("codex")
    d = project()
    plug = plugin_tree(home / "codexhome" / "plugins" / "cache" / "local" / "ratchet-loop" / "1.14.0")
    (home / "codexhome" / "config.toml").write_text('[plugins."ratchet-loop@local"]\nenabled = true\n')
    r = run(d, env, "doctor")
    line = host_line(r.stdout, "codex")
    j = json.loads(run(d, env, "doctor", "--json").stdout)
    check("an enabled Codex cache copy is named, with trust and session load unchecked",
          str(plug) in line and "hook trust is unchecked" in line and "session load is unchecked" in line
          and "installed as a plugin" not in r.stdout and j["hooks"]["host"] == "codex" and j["hooks"]["installed"] is True,
          (line, j))

    (home / "codexhome" / "config.toml").write_text('[plugins."ratchet-loop@local"]\nenabled = true\n')
    plug.rename(home / "codexhome" / "not-the-cache")
    r = run(d, env, "doctor")
    j = json.loads(run(d, env, "doctor", "--json").stdout)
    check("Codex enabled with no cache copy is not installed",
          j["hooks"]["installed"] is False and "no plugin copy was found" in host_line(r.stdout, "codex")
          and "plugin directory" not in host_line(r.stdout, "codex"), host_line(r.stdout, "codex"))

    plug = plugin_tree(home / "codexhome" / "plugins" / "cache" / "local" / "ratchet-loop" / "1.14.0")
    (home / "codexhome" / "config.toml").write_text('[plugins."ratchet-loop@local"]\nenabled = false\n')
    r = run(d, env, "doctor")
    check("Codex enabled = false does not report the cache copy",
          "not installed" in host_line(r.stdout, "codex") and str(plug) not in r.stdout, host_line(r.stdout, "codex"))

    (home / "codexhome" / "config.toml").write_text('[plugins."ratchet-loop@local"]\n')
    plug = plugin_tree(home / "codexhome" / "plugins" / "cache" / "local" / "ratchet-loop" / "1.14.0")
    r = run(d, env, "doctor")
    check("Codex omits enabled, which Codex treats as on",
          str(plug) in host_line(r.stdout, "codex") and "treats as on" in host_line(r.stdout, "codex"),
          host_line(r.stdout, "codex"))

    print("This process's plugin directory variable")
    env, home = make_env()
    d = project()
    plug = plugin_tree(home / "inline")
    env["CLAUDE_CODE_PLUGIN_DIRS"] = str(plug)
    r = run(d, env, "doctor")
    line = host_line(r.stdout, "claude")
    check("CLAUDE_CODE_PLUGIN_DIRS is reported as this process's variable, not as a loaded session",
          str(plug) in line and "CLAUDE_CODE_PLUGIN_DIRS" in line and "session load is unchecked" in line, line)

    env, home = make_env()
    d = project()
    plug = plugin_tree(home / "from-root")
    env["CLAUDE_PLUGIN_ROOT"] = str(plug)
    r = run(d, env, "doctor")
    line = host_line(r.stdout, "claude")
    check("CLAUDE_PLUGIN_ROOT on this process is reported without calling the session loaded",
          str(plug) in line and "CLAUDE_PLUGIN_ROOT" in line and "session load is unchecked" in line, line)

    print(f"\n{PASS} passed, {FAIL} failed")
    return FAIL


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
