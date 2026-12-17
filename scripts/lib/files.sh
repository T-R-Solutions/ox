#!/usr/bin/env bash
# shellcheck disable=SC2154 # ROOT is initialized by common.sh; AUTOMATION_JSON is supplied by registry.sh.
# File trees use NUL-delimited paths and JSON manifests, never newline lists.
tree_manifest() {
    local path=$1 item
    [[ -d ${path} && ! -L ${path} ]] || return 1
    local -a entries=() files=()
    capture_nul entries find "${path}" -mindepth 1 -print0 || return 1
    for item in "${entries[@]}"; do
        if [[ -L ${item} || (! -f ${item} && ! -d ${item}) ]]; then
            printf 'Nonregular/symlinked entry: %s\n' "${item}" >&2
            return 1
        fi
        [[ ! -f ${item} ]] || files+=("${item}")
    done
    ((${#files[@]})) || return 0
    # GNU -z preserves newlines/backslashes verbatim; xargs batches by ARG_MAX.
    # pipefail propagates a failed hash producer instead of accepting partial rows.
    # shellcheck disable=SC2312 # xargs aggregates child failure statuses and pipefail propagates them.
    printf '%s\0' "${files[@]}" | xargs -0 -r sha256sum -z -- |
        jq -Rsc --arg prefix "${path}/" '
          split("\u0000")[:-1][] |
          if .[0:64]|test("^[a-f0-9]{64}$") then . else error("invalid digest") end |
          if .[64:66]=="  " and (.[66:]|startswith($prefix)) then
            {key:(.[66:]|ltrimstr($prefix)),value:.[0:64]}
          else error("invalid hash record") end'
}
tree_identity() {
    local path=$1 rows
    [[ ! -L ${path} ]] || return 1
    if [[ -f ${path} ]]; then hash_file "${path}"; return; fi
    rows=$(tree_manifest "${path}") || return
    [[ -n ${rows} ]] || return 1
    # Python's historical json.dumps(sort_keys=True) escaped non-ASCII. jq -a
    # preserves that digest format, without a trailing newline in hashed bytes.
    local canonical digest
    canonical=$(printf '%s' "${rows}" | jq -acSs 'from_entries') || return 1
    digest=$(printf '%s' "${canonical}" | sha256sum) || return 1
    printf '%s' "${digest:0:64}"
}
# Assign paths into the caller's variable: command substitution would strip a filename's
# trailing newline. Unlike operator configuration, source names may contain it.
source_input_path() {
    local destination=$1 base=$2 relative=$3 part remaining=$3 current=$2
    [[ -n ${relative} && ${relative} != /* ]] || return 1
    if [[ -L ${base} ]]; then
        printf 'Unscanned source symlink: %s\n' "${base}" >&2
        return 1
    fi
    [[ -d ${base} ]] || { printf 'Invalid source root: %s\n' "${base}" >&2; return 1; }
    while [[ ${remaining} == */* ]]; do
        part=${remaining%%/*}; remaining=${remaining#*/}
        [[ -n ${part} && ${part} != . && ${part} != .. ]] || return 1
        current+=/${part}
        if [[ -L ${current} ]]; then
            printf 'Unscanned source symlink: %s\n' "${current}" >&2
            return 1
        fi
    done
    [[ -n ${remaining} && ${remaining} != . && ${remaining} != .. ]] || return 1
    current+=/${remaining}
    if [[ -L ${current} ]]; then
        printf 'Unscanned source symlink: %s\n' "${current}" >&2
        return 1
    fi
    printf -v "${destination}" '%s' "${current}"
}
# One selector for the initial copy and all subsequent inventories. A failed find
# is captured before its partial NUL stream can become a successful selection.
source_selection() (
    local base=$1 mode=$2 item rel name value matched start=. minimum_depth=1
    local -a prune=() roots=() patterns=() selection_fields=() entries=()
    if [[ -L ${base} ]]; then
        printf 'Unscanned source symlink: %s\n' "${base}" >&2
        return 1
    fi
    [[ -d ${base} ]] || { printf 'Invalid source root: %s\n' "${base}" >&2; return 1; }
    catalog_load || return 1
    capture_lines selection_fields jq -r '.inputs.exclude_names[]' <<<"${AUTOMATION_JSON}" || return 1
    for value in "${selection_fields[@]}"; do prune+=(-name "${value}" -o); done
    capture_lines selection_fields jq -r '.inputs.exclude_paths[]' <<<"${AUTOMATION_JSON}" || return 1
    for value in "${selection_fields[@]}"; do prune+=(-path "./${value}" -o); done
    if ((${#prune[@]})); then
        unset 'prune[-1]'
        prune=(\( "${prune[@]}" \) -prune -o)
    fi
    if [[ ${mode} == application ]]; then
        start=./application; minimum_depth=0; roots=(application)
    else
        capture_lines roots jq -r '.inputs.roots[]' <<<"${AUTOMATION_JSON}" || return 1
        capture_lines patterns jq -r '.inputs.root_patterns[]' <<<"${AUTOMATION_JSON}" || return 1
    fi
    cd -- "${base}" || return 1
    capture_nul entries find "${start}" -mindepth "${minimum_depth}" "${prune[@]}" -print0 || return 1
    for item in "${entries[@]}"; do
        rel=${item#./}; name=${rel##*/}; matched=false
        for value in "${roots[@]}"; do
            if [[ ${rel} == "${value}" || ${rel} == "${value}/"* ]]; then matched=true; break; fi
        done
        if ! ${matched} && [[ ${rel} != */* ]]; then
            for value in "${patterns[@]}"; do
                # shellcheck disable=SC2053 # Intentional catalog glob, never evaluated as code.
                if [[ ${name} == ${value} ]]; then matched=true; break; fi
            done
        fi
        ${matched} || continue
        printf '%s\0' "${rel}" || return 1
    done
)
# No copying here: compare path/type/mode/hash, including empty directories.
source_inventory() (
    local base=$1 mode=$2 output=$3 rel file file_mode kind sha rows
    local -a entries=()
    rows=$(mktemp) || return 1
    trap 'rm -f -- "${rows}"' EXIT
    capture_nul entries source_selection "${base}" "${mode}" || return 1
    for rel in "${entries[@]}"; do
        source_input_path file "${base}" "${rel}" || return 1
        sha=''
        if [[ -d ${file} ]]; then kind='directory'
        elif [[ -f ${file} ]]; then
            case ${rel##*/} in .gitleaksignore|.semgrepignore) printf 'Source ignore requires review: %s\n' "${rel}" >&2; return 1;; *) :;; esac
            if [[ ${mode} == code && ${rel} != *.rs && ${rel} != *.py ]]; then continue; fi
            kind='file'
            sha=$(hash_file "${file}") || return 1
            [[ ${sha} =~ ^[a-f0-9]{64}$ ]] || return 1
        else printf 'Nonregular source: %s\n' "${rel}" >&2; return 1; fi
        file_mode=$(stat -c %a -- "${file}") || return 1
        [[ ${file_mode} =~ ^[0-7]+$ ]] || return 1
        jq -cn --arg path "${rel}" --arg type "${kind}" --arg mode "${file_mode}" --arg sha "${sha}" \
            '{path:$path,type:$type,mode:$mode,sha256:$sha}' >>"${rows}" || return 1
    done
    jq -s 'sort_by(.path)' "${rows}" >"${output}" || return 1
)
source_snapshot() {
    local output=$1 mode=$2 rel kind file_mode expected file dest dest_sha current_sha observed_mode
    mkdir -- "${output}/source" || return 1
    source_inventory "${ROOT}" "${mode}" "${output}/selected-inputs.json" || return 1
    jq -j '.[] | .path,"\u0000",.type,"\u0000",.mode,"\u0000",.sha256,"\u0000"' \
        "${output}/selected-inputs.json" >"${output}/source-paths.nul" || return 1
    while IFS= read -r -d '' rel && IFS= read -r -d '' kind && IFS= read -r -d '' file_mode && IFS= read -r -d '' expected; do
        source_input_path file "${ROOT}" "${rel}" || return 1
        dest=${output}/source/${rel}
        if [[ ${kind} == directory ]]; then
            [[ -d ${file} ]] || return 1
            mkdir -p -- "${dest}" || return 1
            chmod --reference="${file}" -- "${dest}" || return 1
        else
            [[ -f ${file} ]] || return 1
            mkdir -p -- "${dest%/*}" || return 1
            cp -p -- "${file}" "${dest}" || return 1
            dest_sha=$(hash_file "${dest}") || return 1
            current_sha=$(hash_file "${file}") || return 1
            [[ ${dest_sha} == "${expected}" && ${current_sha} == "${expected}" ]] || return 1
        fi
        observed_mode=$(stat -c %a -- "${file}") || return 1
        [[ ${observed_mode} == "${file_mode}" ]] || return 1
    done <"${output}/source-paths.nul"
    jq 'map({key:.path,value:.mode})|from_entries' "${output}/selected-inputs.json" >"${output}/input_modes.json" || return 1
    jq 'map(select(.type=="file")|{key:.path,value:.sha256})|from_entries' "${output}/selected-inputs.json" >"${output}/inputs.json" || return 1
    jq -e 'length>0' "${output}/inputs.json" >/dev/null
}
verify_source_inventory() {
    local output=$1 mode=$2 origin
    for origin in "${ROOT}" "${output}/source"; do
        source_inventory "${origin}" "${mode}" "${output}/inventory-current.json" || return 1
        cmp -s -- "${output}/selected-inputs.json" "${output}/inventory-current.json" || return 1
    done
}
input_add() {
    local output=$1 rel=$2 path path_sha
    path=$(contained "${rel}") && [[ -f ${path} ]] || return 1
    path_sha=$(hash_file "${path}") || return 1
    jq --arg path "${rel}" --arg sha "${path_sha}" '. + {($path):$sha}' "${output}/inputs.json" >"${output}/inputs.next" || return 1
    mv -- "${output}/inputs.next" "${output}/inputs.json" || return 1
}
verify_inputs() {
    local output=$1 rel expected file observed snapshot_mode mode
    local -A input_modes=()
    if [[ -f ${output}/input_modes.json ]]; then
        jq -j 'to_entries[] | .key,"\u0000",.value,"\u0000"' "${output}/input_modes.json" >"${output}/.modes.nul" || return 1
        while IFS= read -r -d '' rel && IFS= read -r -d '' expected; do
            input_modes["${rel}"]=${expected}
            source_input_path file "${ROOT}" "${rel}" || return 1
            observed=$(stat -c %a -- "${file}") || return 1
            snapshot_mode=$(stat -c %a -- "${output}/source/${rel}") || return 1
            [[ ${observed} == "${expected}" && ! -L ${output}/source/${rel} && ${snapshot_mode} == "${expected}" ]] || return 1
        done <"${output}/.modes.nul"
    fi
    jq -j 'to_entries[] | .key,"\u0000",.value,"\u0000"' "${output}/inputs.json" >"${output}/.inputs.nul" || return 1
    while IFS= read -r -d '' rel && IFS= read -r -d '' expected; do
        source_input_path file "${ROOT}" "${rel}" || return 1
        [[ -f ${file} ]] || return 1
        observed=$(hash_file "${file}") || return 1
        [[ ${observed} == "${expected}" ]] || return 1
        mode=${input_modes[${rel}]-}
        if [[ -n ${mode} ]]; then
            observed=$(stat -c %a -- "${file}") || return 1
            [[ ${observed} == "${mode}" ]] || return 1
        fi
        file=${output}/source/${rel}
        [[ ! -L ${file} ]] || return 1
        if [[ -f ${file} ]]; then
            observed=$(stat -c %a -- "${file}") || return 1
            [[ -z ${mode} || ${observed} == "${mode}" ]] || return 1
            observed=$(hash_file "${file}") || return 1
            [[ ${observed} == "${expected}" ]] || return 1
        fi
    done <"${output}/.inputs.nul"
}
reviewed_dataset() {
    local name=$1 output=$2 registry row relative expiry today observed checked_expiry expected_sha registry_sha copied_sha
    registry=$(local_path datasets)/datasets.json && [[ -f ${registry} ]] || return 1
    strict_json "${registry}" || return
    row=$(jq -ce --arg name "${name}" '.[$name] | select(type=="object" and (keys==["license","path","sha256","source","valid_until"]) and all(.[]; type=="string" and test("\\S")))' "${registry}") || return
    relative=$(jq -r .path <<<"${row}") || return 1
    PREPARED=$(contained "${relative}") || { printf 'Dataset must stay relative to repository\n' >&2; return 1; }
    expiry=$(jq -r .valid_until <<<"${row}") || return 1
    today=$(date -u +%F) || return 1
    checked_expiry=$(date -ud "${expiry}" +%F) || return 1
    [[ ${expiry} =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ && ${checked_expiry} == "${expiry}" && ! ${expiry} < ${today} ]] || { printf 'Dataset review expired/invalid\n' >&2; return 1; }
    observed=$(tree_identity "${PREPARED}") || return
    expected_sha=$(jq -r .sha256 <<<"${row}") || return 1
    [[ ${observed} == "${expected_sha}" ]] || { printf 'Dataset digest mismatch\n' >&2; return 1; }
    registry_sha=$(hash_file "${registry}") || return 1
    jq --arg hash "${registry_sha}" '.+{registry_sha256:$hash}' <<<"${row}" >"${output}/dataset.json" || return 1
    cp -a -- "${PREPARED}" "${output}/dataset" || return 1
    copied_sha=$(tree_identity "${output}/dataset") || return 1
    [[ ${copied_sha} == "${observed}" ]]
}
