# Contributing

Pull requests are welcome, each to the repository its change belongs to.

## crazy-taxi-mod-maker (this repository)

- **A fix:** to the file it fixes.
- **A layer:** `layers/<name>/`, with a `layer.patch` over the public decomp and a README saying what it does, what it needs
  and which reference explains it. It goes in the table in `layers/README.md`.
- **A tool:** `tools/<name>/`, with a README saying what it does and its input and output. Python standard library only. It
  goes in the table in `tools/README.md`.
- **A reference:** `references/<topic>.md`, starting with its problem table
  (`| Problem | Description | Status | Difficulty | Use | Section |`), one section per row.
- **After a rename in the decomp:** every layer is applied again over it and updated where it no longer applies.

After any change to a problem table, `python3 scripts/collect_problems.py references` rebuilds `references/index.md`.

## The Crazy Taxi decomp ([crazy-taxi-decomp](https://github.com/consolesplayingconsoles/crazy-taxi-decomp))

- **Names:** function, data and asset names found while making a mod. This is the biggest gain: every name makes more of the
  decomp readable for the next mod.
- **Optimisations:** Crazy Taxi's own.

## The decomp tooling ([dc-decomp-kickoff](https://github.com/consolesplayingconsoles/dc-decomp-kickoff))

The tools behind optimisations, high-level mod features, translation tools, and anything else that serves every decomp.
