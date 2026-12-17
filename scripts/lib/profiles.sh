#!/usr/bin/env bash
# Verification profiles (quick, standard, complete) over the existing selection.
# Contract: sdd/workflow.md#verificação. Data: .selection.profiles/.surface_paths.
# Git is only called with positive pathspecs from the catalog (never the whole tree).
# shellcheck disable=SC2034,SC2154 # automate.sh owns selection state; registry.sh owns the catalog.

# Paths of one surface (or of every mapped surface) as positive Git pathspecs.
surface_pathspecs() {
    local surface=$1
    catalog_load
    if [[ ${surface} == '*' ]]; then
        jq -r '.selection.surface_paths[][]' <<<"${AUTOMATION_JSON}"
    else
        # shellcheck disable=SC2016 # jq variables belong to the quoted program.
        jq -r --arg s "${surface}" '.selection.surface_paths[$s][]' <<<"${AUTOMATION_JSON}"
    fi
}

# Top-level regular files by name only (current and in HEAD, so deletions count);
# directories are never descended here.
top_level_files() {
    {
        # shellcheck disable=SC2153 # ROOT is initialized by common.sh; root in logs.sh is a local.
        find "${ROOT}" -mindepth 1 -maxdepth 1 -type f -printf '%f\n' || exit 1
        # Rows are "<mode> <type> <object>\t<name>": one call supplies names and types.
        git -C "${ROOT}" ls-tree HEAD 2>/dev/null |
            awk -F '\t' '{split($1, row, " "); if (row[2]=="blob") print $2}'
    } | LC_ALL=C sort -u
}

# Every other directory where a change could live, as literal names: top-level
# directories except .git, the runner's own outputs and tools/. Inside tools/ only the
# entries the catalog declares (selection.surface_paths) are used, so tools/ is never
# listed and the auditor kit is never enumerated or read (POL-11).
top_level_dirs() {
    local name
    local -a own=()
    # The runner's own outputs (.paths: .local, .cache) are never inputs of a change.
    capture_lines own jq -r '[.paths[]|split("/")[0]]|unique[]' <<<"${AUTOMATION_JSON}" || return 1
    {
        find "${ROOT}" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' || exit 1
        git -C "${ROOT}" ls-tree -d --name-only HEAD 2>/dev/null || true
    } | LC_ALL=C sort -u | while IFS= read -r name; do
        [[ " ${own[*]} " != *" ${name} "* ]] || continue
        case ${name} in
            .git|tools) ;;
            *) printf '%s\n' "${name}";;
        esac
    done || return 1
    jq -r '[.selection.surface_paths[][]|select(startswith("tools/"))]|unique[]' <<<"${AUTOMATION_JSON}"
}

# Surfaces with staged, unstaged or untracked changes under the catalog paths.
changed_surfaces() {
    local -a specs=() tops=() paths=() changed=() literal=() mapped=()
    local entry path row surface prefix matched name
    catalog_load
    capture_lines specs top_level_dirs || return 1
    capture_lines tops top_level_files || return 1
    for name in "${specs[@]}" "${tops[@]}"; do literal+=(":(literal)${name}"); done
    ((${#literal[@]})) || return 0
    capture_nul paths git -C "${ROOT}" status --porcelain=v1 -z --untracked-files=all \
        --no-renames -- "${literal[@]}" || return 1
    capture_lines mapped jq -r '.selection.surface_paths|to_entries[]|[.key]+(.value[]|[.])|@tsv' \
        <<<"${AUTOMATION_JSON}" || return 1
    for entry in "${paths[@]}"; do
        path=${entry:3}
        matched=false
        for row in "${mapped[@]}"; do
            surface=${row%%$'\t'*}; prefix=${row#*$'\t'}
            if [[ ${path} == "${prefix}" || ${path} == "${prefix}/"* ]]; then
                changed+=("${surface}"); matched=true
            fi
        done
        if ! ${matched}; then
            if [[ ${path} != */* && ${path} == *.md ]]; then changed+=(docs)
            else
                local -a fallback=()
                capture_lines fallback jq -r '.selection.unmapped_surfaces[]' <<<"${AUTOMATION_JSON}" || return 1
                changed+=("${fallback[@]}")
            fi
        fi
    done
    ((${#changed[@]})) || return 0
    printf '%s\n' "${changed[@]}" | LC_ALL=C sort -u
}

# Whether a .py file changed (staged, unstaged, untracked or deleted) under the catalog's
# selection.python_paths, seen only through those positive literal pathspecs.
# Returns 0 when one changed, 1 when none did and 2 when Git could not answer.
python_changed() {
    local -a specs=() paths=()
    local entry
    capture_lines specs jq -r '.selection.python_paths[]?|":(literal)"+.' <<<"${AUTOMATION_JSON}" || return 2
    ((${#specs[@]})) || return 1
    capture_nul paths git -C "${ROOT}" status --porcelain=v1 -z --untracked-files=all \
        --no-renames -- "${specs[@]}" || return 2
    for entry in "${paths[@]}"; do
        [[ ${entry:3} != *.py ]] || return 0
    done
    return 1
}

# Python changed under selection.python_paths adds the profile's python_checks, although
# those paths belong to a surface without Python checks (docs). Only for detected changes
# without --check; profile_filter still applies executor exclusions afterwards, so a check
# outside the profile is recorded in profile_omitted and never counts as passed.
profile_python_checks() {
    local -a extra=()
    local wanted rc=0
    if [[ ${PROFILE_SURFACE_SOURCE} != changed ]] || ((${#requested[@]})); then return 0; fi
    capture_lines extra jq -r '.python_checks[]?' <<<"${PROFILE_JSON}" || return 1
    ((${#extra[@]})) || return 0
    # shellcheck disable=SC2310 # Status predicate: 1 means unchanged, 2 is propagated.
    python_changed || rc=$?
    ((rc != 2)) || die 'Changed Python files unavailable'
    ((rc == 0)) || return 0
    wanted=$(json_args "${selected[@]}" "${extra[@]}") || return 1
    # Catalog order, without duplicates.
    # shellcheck disable=SC2016 # jq variables belong to the quoted program.
    capture_lines selected jq -r --argjson want "${wanted}" '
      reduce [.selection.surfaces[][]][] as $c ([];
        if ($want|index($c))!=null and index($c)==null then .+[$c] else . end)|.[]
    ' <<<"${AUTOMATION_JSON}" || return 1
}

# Identity of the material inputs of a run: bytes of every tracked and untracked file
# under the permitted top-level paths (staged and unstaged as observed), every file of
# scripts/ and the tool versions. Cross-surface dependencies are uncertain (governance
# tests read application/, scripts tests read sdd/tasks/), so the whole permitted tree
# counts: any change invalidates reuse (sdd/workflow.md#evidência-e-retomada). Every
# producer is checked: an incomplete digest must never become a reusable identity.
input_identity() {
    local -a specs=() tops=() literal=() files=() regular=()
    local name tree='' runner python_version cargo_version
    capture_lines specs top_level_dirs || return 1
    capture_lines tops top_level_files || return 1
    for name in "${specs[@]}" "${tops[@]}"; do literal+=(":(literal)${name}"); done
    capture_nul files git -C "${ROOT}" ls-files -z --cached --others --exclude-standard -- "${literal[@]}" || return 1
    for name in "${files[@]}"; do
        [[ ! -f ${ROOT}/${name} || -L ${ROOT}/${name} ]] || regular+=("${name}")
    done
    if ((${#regular[@]})); then
        tree=$(cd -- "${ROOT}" && printf '%s\0' "${regular[@]}" | LC_ALL=C sort -z | xargs -0 -r sha256sum) || return 1
    fi
    runner=$(cd -- "${SCRIPTS_DIR}" && find . -type f ! -path '*/__pycache__/*' -print0 | LC_ALL=C sort -z |
        xargs -0 -r sha256sum) || return 1
    python_version=$(python3 --version 2>&1) || return 1
    # An absent toolchain is part of the identity, not a failure: docs need no Cargo.
    cargo_version=$(cd -- "${ROOT}/application" 2>/dev/null && "${CARGO:-cargo}" --version 2>&1) ||
        cargo_version+='cargo unavailable'
    {
        printf '%s\n' "${files[@]}" | LC_ALL=C sort || exit 1
        [[ -z ${tree} ]] || printf '%s\n' "${tree}"
        printf '%s\ntool  %s\ntool  %s\n' "${runner}" "${python_version}" "${cargo_version}"
    } | sha256sum | cut -c1-64
}

# Surface owning a check (first match in catalog order).
check_surface() {
    # shellcheck disable=SC2016 # jq variables belong to the quoted program.
    jq -r --arg c "$1" '[.selection.surfaces|to_entries[]|select(.value|index($c))|.key][0] // ""' <<<"${AUTOMATION_JSON}"
}

# Resolve the profile into requested_surfaces/scope, then filter the selection.
profile_prepare() {
    local name=$1 mode
    catalog_load
    jq -e '.selection.profiles|type=="object"' <<<"${AUTOMATION_JSON}" >/dev/null || die 'Catalog without profiles'
    jq -e --arg p "${name}" '.selection.profiles|has($p)' <<<"${AUTOMATION_JSON}" >/dev/null || die "Unknown profile: ${name}"
    PROFILE_JSON=$(jq -c --arg p "${name}" '.selection.profiles[$p]' <<<"${AUTOMATION_JSON}")
    mode=$(jq -r .surfaces <<<"${PROFILE_JSON}")
    capture_lines GOVERNANCE_SUITES jq -r '.governance_tests[]' <<<"${PROFILE_JSON}" || return 1
    if [[ ${mode} == all ]]; then
        ((${#requested[@]} + ${#requested_surfaces[@]} == 0)) || die "Profile ${name} cannot be combined with --surface or --check"
        scope=complete
        return 0
    fi
    if ((${#requested_surfaces[@]} == 0)); then
        capture_lines requested_surfaces changed_surfaces || die 'Changed surfaces unavailable'
        PROFILE_SURFACE_SOURCE=changed
    else
        PROFILE_SURFACE_SOURCE=explicit
    fi
    local -a extra=()
    capture_lines extra jq -r '.add_surfaces[]' <<<"${PROFILE_JSON}" || return 1
    requested_surfaces+=("${extra[@]}")
    # The mandatory surface keeps governance checks even without changed files.
    if ((${#requested_surfaces[@]} == 0)); then
        capture_lines requested_surfaces jq -r '.selection.mandatory[]' <<<"${AUTOMATION_JSON}" || return 1
    fi
    local -a unique=()
    capture_lines unique bash -c 'printf "%s\n" "$@" | LC_ALL=C sort -u' _ "${requested_surfaces[@]}" || return 1
    requested_surfaces=("${unique[@]}")
}

# Drop checks excluded by the profile; record why, for results.json.
profile_filter() {
    local name executor reason
    local -a kept=()
    PROFILE_OMITTED='[]'
    for name in "${selected[@]}"; do
        # shellcheck disable=SC2016 # jq variables belong to the quoted program.
        reason=$(jq -r --arg c "${name}" '.exclude[$c] // ""' <<<"${PROFILE_JSON}")
        executor=$(jq -r --arg c "${name}" '.checks[$c].executor // "native"' <<<"${AUTOMATION_JSON}")
        if [[ -z ${reason} ]] && jq -e --arg e "${executor}" '.exclude_executors|index($e)!=null' <<<"${PROFILE_JSON}" >/dev/null; then
            reason="${executor} executor (Docker) is outside this profile"
        fi
        if [[ -n ${reason} ]]; then
            # shellcheck disable=SC2016 # jq variables belong to the quoted program.
            PROFILE_OMITTED=$(jq -c --arg c "${name}" --arg r "${reason}" '.+[{check:$c,reason:$r}]' <<<"${PROFILE_OMITTED}")
        else
            kept+=("${name}")
        fi
    done
    selected=("${kept[@]}")
}

# One identity for the whole run, computed before execution and shared by every check.
profile_identities() {
    local name identity
    declare -gA CHECK_IDENTITY=()
    # shellcheck disable=SC2310 # input_identity returns the status of every step explicitly.
    identity=$(input_identity) || die 'Input identity unavailable'
    for name in "${selected[@]}"; do CHECK_IDENTITY[${name}]=${identity}; done
}

# A previous passed result with the same check and identity is reused, never re-dated.
# Checks backed by vulnerability/advisory bases or by the toolbox are never reused (their
# bases age independently of the inputs), and results older than the limit are refused.
reuse_result() {
    local name=$1 directory=$2 previous generated max_hours now
    [[ -n ${REUSE_FROM:-} && -n ${CHECK_IDENTITY[${name}]:-} ]] || return 1
    jq -e --arg c "${name}" '(.checks[$c].dataset // "") == "" and (.checks[$c].executor // "native") != "toolbox"' \
        <<<"${AUTOMATION_JSON}" >/dev/null || return 1
    max_hours=$(jq -r '.selection.reuse_max_age_hours // 24' <<<"${AUTOMATION_JSON}")
    generated=$(jq -r '.generated_epoch // empty' "${REUSE_FROM}") || return 1
    now=$(date +%s)
    [[ ${generated} =~ ^[0-9]+$ ]] && ((now - generated <= max_hours * 3600 && generated <= now)) || return 1
    # shellcheck disable=SC2016 # jq variables belong to the quoted program.
    previous=$(jq -c --arg c "${name}" --arg id "${CHECK_IDENTITY[${name}]}" '
      [.results[]|select(.check==$c and .state=="passed" and .exit_code==0 and .inputs_sha256==$id
                         and (.reused // false)==false)][0] // empty
    ' "${REUSE_FROM}") || return 1
    [[ -n ${previous} ]] || return 1
    mkdir -- "${directory}"
    # shellcheck disable=SC2016 # jq variables belong to the quoted program.
    jq -n --argjson p "${previous}" --arg from "${REUSE_FROM}" \
      '{argv_recorded:false,exit_code:0,state:"passed",reused:true,reused_from:$from,duration_ms:0,
        original_duration_ms:($p.duration_ms // null)}' >"${directory}/process.json"
}

# One line per check on stdout: state, duration, check, retained reference.
compact_summary() {
    local results=$1 published=$2 run_name=$3 rel row state duration check acceptance
    local -a rows=()
    # shellcheck source=logs.sh
    source "${LIB_DIR}/logs.sh" || return 2
    # Read everything before the first line: invalid results never print a partial summary.
    capture_lines rows jq -r '.results[]|[
        (if .reused==true then "reused" elif (.truncated==true) then "truncated" else .state end),
        (if .duration_ms==null then "?" else ((.duration_ms/1000*10|floor)/10|tostring)+"s" end),
        .check]|@tsv' "${results}" || return 2
    acceptance=$(jq -r .product_acceptance "${results}") || return 2
    for row in "${rows[@]}"; do
        IFS=$'\t' read -r state duration check <<<"${row}" || return 2
        # shellcheck disable=SC2310 # log_name only expands parameters; its status is checked.
        rel=$(log_name "${check}/result.json") || return 2
        printf '%s %s %s %s\n' "${state}" "${duration}" "${check}" "${published}/${run_name}--${rel}.log"
    done
    jq -r '.profile_omitted[]?|"omitted - \(.check) \(.reason)"' "${results}" || return 2
    printf 'results %s product_acceptance=%s\n' "${results}" "${acceptance}"
}
