# Debugging

Finding where the game stopped.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Finding where the game stopped | The stop traced to its function | solved | medium | the decomp's step 9 tools | [Debuggers](#debuggers) |

## Debuggers

A mod is debugged as the decomp is, with the decomp's own tools:

- **Flycast's GDB server.** A Flycast release has none: it needs a build with `-DENABLE_GDB_SERVER=ON`. The decomp's
  `tools/9-runtime/flycast_gdb.py` waits for the game, samples it, reads and writes its memory, and shows what ran before a
  reset.
- **The fork** [flycast-debug](https://github.com/consolesplayingconsoles/flycast-debug), with debug features upstream lacks, such
  as a stop on a jump to address 0 (with registers and call stack, before the boot ROM runs) and
  `monitor limit <address> <value>`, which stops once the word at the address goes over the value.
- **The native port** (the decomp's `port/`): the game as a Linux program, debugged with gdb, which is in its build container.
