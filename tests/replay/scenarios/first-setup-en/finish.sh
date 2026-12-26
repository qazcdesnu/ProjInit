# How an answer ends: the first task is marked done and, unless UNCOMMITTED is set, committed.
# A variable, not an argument: dash, the sh of Ubuntu, does not pass the arguments of `.` to the file.
set -e
"$PROJINIT" task done M0-T1 --result "Wrote the product vision and the architecture, and the first milestone" --facts "Nothing to add" --canon "Wrote the vision and the architecture" --verify "Checks passed"
if [ -z "${UNCOMMITTED:-}" ]; then
    git add -A
    git commit -q -m "M0-T1: Write the product vision and the first roadmap"
fi
