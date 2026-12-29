# Finishing an experiment

## In the repository
- [ ] `experiments/NN-<make-model>-<approach>/README.md`: result first, then why, numbers against the last experiment, how it works, **what went wrong**, **what has not worked**, files, how to run it. Use 07's as a pattern.
- [ ] `input/`, `output/` (STEP per part, cages as `.blend` and `.json`), `scripts/`, `qa/` (raw numbers), `images/`.
- [ ] Run the scripts once from the repository into an empty folder and compare the result with `output/`. A forgotten input file shows up only here.
- [ ] No file over 100 MB (GitHub refuses it); over 50 MB belongs in the release.
- [ ] Root `README.md`: the row in the table, "What we know so far", the open problems. `assets/README.md`: the parts, and the release files.
- [ ] New lessons go into the skills, not only into the experiment. New tools that take any car go into `skills/*/scripts/`.
- [ ] No local paths, names of people, or messages from chats in any file.
- [ ] All links work.

## In the release
Print STLs, the full-car `.blend`, big STEP files. One zip per kind, named `<car>_expNN_<what>.zip`, each with a short README on axes, units, contents and known faults.
Open every zip again and compare it with the files that went in.
Credit: the source meshes belong to their owners. Link to [NOTICE.md](../../../NOTICE.md) in the release text.
