# Shared env-spec enumeration for autolaunch.sh and env-prebuild.sh.
#
# Default: every spec in the checkout — envs/*.yaml, envs/*.yml, pixi.toml,
# and per-module pixi manifests envs/*/pixi.toml (the engine names the
# manifest FILE via `pixi = "envs/<module>/pixi.toml"`). Optional operator
# allowlist at
# $BENCH_HOME/etc/profiles/<repo>.envs — one repo-relative spec path per line
# (blank lines and # comments ignored) — scopes readiness/builds to the specs
# a repo's live profile actually uses. Some workflow repos ship off-path env
# specs behind when-gated rules that are unresolvable on a bench host; the
# allowlist keeps them from blocking the default live run.
#
# Fail closed: an allowlist that is not a regular file, has no entries, or
# names a malformed/missing path returns 1 with no output, so callers never
# treat a typo as "all specs staged" or silently widen to every spec.

env_spec_list() {  # <bench_home> <repo> <repo_dir>
  local bench="$1" repo="$2" dest="$3"
  local allow="$bench/etc/profiles/$repo.envs"
  local rel count=0 spec
  if [ -e "$allow" ]; then
    [ -f "$allow" ] || return 1
    while IFS= read -r rel || [ -n "$rel" ]; do
      rel="${rel%%#*}"
      rel="$(printf '%s' "$rel" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')"
      [ -n "$rel" ] || continue
      case "$rel" in
        /*|*..*|*[[:space:]]*|*\\*) return 1 ;;
        envs/*.yaml|envs/*.yml|pixi.toml|envs/*/pixi.toml) ;;
        *) return 1 ;;
      esac
      [ -f "$dest/$rel" ] || return 1
      printf '%s\n' "$rel"
      count=$((count + 1))
    done < "$allow"
    [ "$count" -gt 0 ] || return 1
    return 0
  fi
  for spec in "$dest"/envs/*.yaml "$dest"/envs/*.yml \
              "$dest"/pixi.toml "$dest"/envs/*/pixi.toml; do
    [ -f "$spec" ] || continue
    printf '%s\n' "${spec#"$dest"/}"
  done
  return 0
}
