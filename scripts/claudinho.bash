claudinho() {
    local resultado pasta status=0
    resultado=$(mktemp "${TMPDIR:-/tmp}/claudinho.XXXXXXXX") || return
    CLAUDINHO_RETURN_FILE="$resultado" command claudinho "$@" || status=$?
    if (( status == 0 )) && IFS= read -r -d '' pasta < "$resultado"; then
        builtin cd -- "$pasta" || status=$?
    fi
    command rm -f -- "$resultado"
    return "$status"
}
