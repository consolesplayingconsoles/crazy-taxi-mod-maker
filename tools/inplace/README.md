# inplace

The in-place build: the original program is kept, the mod's own code goes in its filler, and the game reaches it through the
constant-pool words the layers change. The tool reads what the layers change in each game function and finds it in the original machine code:
a call swapped for a mod function, an address swapped for a mod global, a read of the car swapped for `carView`, a number swapped
for another. A change it cannot read (a removed call, a new `if`, new data) goes in a hand list of byte and word edits; a change
in neither stops the build. Each edit is checked against the original bytes before it is written. Explained in
[building.md](../../references/building.md).
