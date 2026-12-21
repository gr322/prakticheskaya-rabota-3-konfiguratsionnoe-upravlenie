set -eu
mkdir -p out
sh run.sh assembler -i examples/spec.csv -o out/spec.bin --test

check_program() {
    name="$1"
    sh run.sh assembler -i "examples/$name.csv" -o "out/$name.bin"
    sh run.sh interpreter -i "out/$name.bin" -o "out/$name.csv" \
        --start "$2" --end "$3"
    cmp "results/$name.csv" "out/$name.csv"
    printf '%s\n' "$name"
    cat "out/$name.csv"
}

check_program copy 100 107
check_program invert 103 105
for program in vector1 vector2 vector3; do
    check_program "$program" 100 106
done
