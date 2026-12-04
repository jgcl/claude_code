claudinho() {
    local resultado pasta
    resultado=$(mktemp -t claudinho) || return
    {
        CLAUDINHO_RETURN_FILE="$resultado" command claudinho "$@" || return
        if IFS= read -r -d '' pasta < "$resultado"; then
            builtin cd -- "$pasta"
        fi
    } always {
        command rm -f -- "$resultado"
    }
}
